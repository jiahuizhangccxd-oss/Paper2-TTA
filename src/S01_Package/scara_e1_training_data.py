"""Load the approved SCARA E1 source and development inputs."""

import csv
import hashlib
import io
import json
import os
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import torch
from torch.utils.data import TensorDataset


APPROVED_CONFIG_SHA256 = "9767d96fcc85222d8f3c7b8397eb314aca11bcb4823b3f731a078a9dfc52b566"
TRAINING_MANIFEST_BYTES = 384894
TRAINING_MANIFEST_SHA256 = "0bf1a672989fc19bd4c9aa78d83a907622700d041e062ce4d745d1f5feb25235"
NORMALIZATION_STATS_BYTES = 2463
DEVELOPMENT_SHA256 = {
    "vib": "6e2f60174d6a734e530e7b29e34b9b3a809cbcd6ab7cc99269040ceebc5e53b7",
    "elec": "c8834efc38da3825ce016cd5049ca976d814751b237c8c7ba9a7022292a19f91",
}
ROLES = {"source_train": 1, "development": 2}
CHANNELS = {
    "vib": ["x_axis", "y_axis", "z_axis"],
    "elec": [f"{name}_channel_data" for name in ("SF", "CF", "UF", "VF", "WF", "dCF")],
}
WINDOWS_PER_RECORD = {"vib": 29, "elec": 50}
WINDOW_LENGTH = 1024
CLASS_LABELS = (0, 1, 2, 3)


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def prepare_split_manifest(full_manifest, output):
    """Copy the pinned training/development prefix without reading beyond it."""
    with Path(full_manifest).open("rb", buffering=0) as source:
        prefix = source.read(TRAINING_MANIFEST_BYTES)
    digest = hashlib.sha256(prefix).hexdigest()
    require(len(prefix) == TRAINING_MANIFEST_BYTES and digest == TRAINING_MANIFEST_SHA256,
            "Full manifest does not begin with the approved training/development bytes.")
    with Path(output).open("xb") as destination:
        destination.write(prefix)
    return digest


def _load_manifest(path, config):
    path = Path(path)
    require(path.is_file() and path.stat().st_size == TRAINING_MANIFEST_BYTES,
            "Expected the approved training/development-only manifest size.")
    # Recheck the opened handle and bound the read even if the path changed.
    with path.open("rb", buffering=0) as stream:
        require(os.fstat(stream.fileno()).st_size == TRAINING_MANIFEST_BYTES,
                "Training/development manifest changed size before reading.")
        payload = stream.read(TRAINING_MANIFEST_BYTES)
    digest = hashlib.sha256(payload).hexdigest()
    require(len(payload) == TRAINING_MANIFEST_BYTES and digest == TRAINING_MANIFEST_SHA256,
            "Training/development manifest SHA256 differs from the approved prefix.")
    rows = list(csv.DictReader(io.StringIO(payload.decode("utf-8-sig"), newline="")))
    require(len(rows) == len({row["window_id"] for row in rows}) == 632,
            "Expected 632 distinct approved training/development windows.")
    grouped = defaultdict(list)
    identities = {}
    for row in rows:
        role, modality = row["split_id"], row["modality"]
        require(role in ROLES and modality in CHANNELS, "Unexpected split or modality in training manifest.")
        label = int(row["label"])
        require(label in CLASS_LABELS and int(row["fault_class"]) == label,
                "Window label and fault class differ or are invalid.")
        require(int(row["batch_id"]) == ROLES[role] and int(row["load_kg"]) == 0 and int(row["speed_rpm"]) == 4000,
                "Window does not belong to the approved batch and operating condition.")
        require(json.loads(row["channel_names"]) == CHANNELS[modality] and int(row["sampling_rate"]) == 1600,
                "Window channel order or nominal sample rate differs from the approved input.")
        start, stop = int(row["start_sample"]), int(row["end_sample_exclusive"])
        require(start >= 0 and start % WINDOW_LENGTH == 0 and stop - start == WINDOW_LENGTH
                and int(row["window_length"]) == int(row["stride"]) == WINDOW_LENGTH,
                "Window offsets or length do not match the frozen generation rule.")
        require(row["data_version"] == row["split_version"] == config["experiment_version"]
                and row["generation_code_commit"] == config["baseline_git_commit"]
                and row["normalization_fit_source"] == "NONE" and row["pairing_id"] == "",
                "Window provenance differs from the approved E1-1 input.")
        record_id, screw_id, source_hash = row["record_id"], row["screw_id"], row["source_file_sha256"]
        require(bool(record_id) and screw_id not in ("", "UNKNOWN") and re.fullmatch(r"[0-9a-f]{64}", source_hash),
                "Invalid record, screw, or raw source hash.")
        identity = (role, label, screw_id, source_hash)
        require(identities.setdefault(record_id, identity) == identity, "A record has inconsistent window identities.")
        grouped[role, modality].append(row)

    require(len(identities) == len({value[3] for value in identities.values()}) == 8,
            "Expected eight distinct training/development sources.")
    role_screws = []
    for role in ROLES:
        members = {record: value for record, value in identities.items() if value[0] == role}
        require(Counter(value[1] for value in members.values()) == Counter(CLASS_LABELS),
                "Expected one source record per class and role.")
        screw_by_label = {value[1]: value[2] for value in members.values()}
        screws = set(screw_by_label.values())
        require(len(screws) == 3 and screw_by_label[2] == screw_by_label[3],
                "Normal and missing-ball states must share a physical screw in each role.")
        role_screws.append(screws)
        for modality, n_windows in WINDOWS_PER_RECORD.items():
            role_windows = grouped[role, modality]
            role_windows.sort(key=lambda row: int(row["array_row"]))
            require([int(row["array_row"]) for row in role_windows] == list(range(4 * n_windows)),
                    "Array rows are missing, repeated, or outside the approved role/modality size.")
            offsets = defaultdict(list)
            for row in role_windows:
                offsets[row["record_id"]].append(int(row["start_sample"]))
            require(set(offsets) == set(members) and all(
                values == list(range(0, n_windows * WINDOW_LENGTH, WINDOW_LENGTH)) for values in offsets.values()
            ), "Expected every frozen, nonoverlapping window for each source record.")
    require(role_screws[0].isdisjoint(role_screws[1]), "A physical screw crosses source training and development.")
    return grouped, digest


def _normalization(path, config, modality, source):
    path = Path(path)
    require(path.is_file() and path.stat().st_size == NORMALIZATION_STATS_BYTES,
            "Expected the approved normalization statistics file size.")
    with path.open("rb", buffering=0) as stream:
        require(os.fstat(stream.fileno()).st_size == NORMALIZATION_STATS_BYTES,
                "Normalization statistics changed size before reading.")
        contents = stream.read(NORMALIZATION_STATS_BYTES)
    digest = hashlib.sha256(contents).hexdigest()
    e1_2 = config["provenance"]["e1_2"]
    require(len(contents) == NORMALIZATION_STATS_BYTES and digest == e1_2["normalization_stats_sha256"],
            "Normalization statistics SHA256 differs from the locked config.")
    stats = json.loads(contents)
    expected = {
        "experiment_version": config["experiment_version"], "run_id": e1_2["run_id"],
        "e1_1_run_id": config["e1_1_run_id"], "split_decision": config["split_decision"],
        "baseline_git_commit": config["baseline_git_commit"], "config_sha256": e1_2["config_sha256"],
        "calculation_code_sha256": e1_2["normalization_code_sha256"],
        "fit_split": "source_train", "fit_batch_id": 1, "fit_load_kg": 0,
        "compute_dtype": "float64", "reduction_axes": [0, 1], "ddof": 0, "minimum_std": 1e-12,
    }
    normalization = config["normalization"]
    for key, value in expected.items():
        require(stats.get(key) == value, f"Normalization provenance differs for {key}.")
        if key in ("fit_split", "fit_batch_id", "fit_load_kg", "compute_dtype", "reduction_axes", "ddof", "minimum_std"):
            require(normalization.get(key) == value, f"Locked normalization differs for {key}.")
    require(normalization["transform_dtype"] == "float64" and normalization["model_input_dtype"] == "float32",
            "Unexpected transform or model input dtype.")
    entry = stats["modalities"][modality]
    require(entry["input_file"] == source["file"] and entry["input_sha256"] == source["sha256"]
            and entry["input_shape"] == source["shape"]
            and entry["points_per_channel"] == source["shape"][0] * WINDOW_LENGTH,
            "Normalization statistics refer to a different source array.")
    channels = entry["channels"]
    require([row["channel"] for row in channels] == CHANNELS[modality], "Normalization channel order differs.")
    means = np.array([row["mean"] for row in channels], dtype=np.float64)
    standard_deviations = np.array([row["std"] for row in channels], dtype=np.float64)
    require(np.isfinite(means).all() and np.isfinite(standard_deviations).all()
            and np.all(standard_deviations >= expected["minimum_std"]),
            "Normalization contains nonfinite statistics or an insufficient standard deviation.")
    return means, standard_deviations, digest


def _array(root, filename, shape, expected_hash):
    path = root / filename
    require(path.is_file() and not path.is_symlink() and path.resolve(strict=True) == path,
            "Expected a regular array file at the approved filename.")
    # The approved np.save float64 arrays use a 128-byte NPY header.
    expected_bytes = int(np.prod(shape)) * np.dtype(np.float64).itemsize + 128
    require(path.stat().st_size == expected_bytes, f"Unexpected byte size for {filename}.")
    with path.open("rb", buffering=0) as stream:
        require(os.fstat(stream.fileno()).st_size == expected_bytes, f"Array size changed for {filename}.")
        payload = stream.read(expected_bytes)
    digest = hashlib.sha256(payload).hexdigest()
    require(len(payload) == expected_bytes and digest == expected_hash, f"Unexpected SHA256 for {filename}.")
    values = np.load(io.BytesIO(payload), allow_pickle=False)
    require(values.shape == tuple(shape) and values.dtype == np.dtype(np.float64) and np.isfinite(values).all(),
            f"Unexpected shape, dtype, or nonfinite value in {filename}.")
    return values, digest


def _dataset(raw, rows, means, deviations):
    values = np.ascontiguousarray(((raw - means) / deviations).transpose(0, 2, 1), dtype=np.float32)
    require(np.isfinite(values).all(), "Normalized model input contains nonfinite values.")
    labels = np.array([int(row["label"]) for row in rows], dtype=np.int64)
    return TensorDataset(torch.from_numpy(values), torch.from_numpy(labels))


def load_training_inputs(modality, config, config_sha256, data_root, split_manifest, normalization_stats):
    """Return source/development tensors and the immutable input provenance."""
    require(config_sha256 == APPROVED_CONFIG_SHA256, "Training config SHA256 is not approved.")
    require(modality in CHANNELS, "Unknown training modality.")
    grouped, manifest_hash = _load_manifest(split_manifest, config)
    root = Path(data_root).resolve(strict=True)
    source = config["normalization"]["sources"][modality]
    shape = [4 * WINDOWS_PER_RECORD[modality], WINDOW_LENGTH, len(CHANNELS[modality])]
    source_name = f"source_train_{modality}.npy"
    require(source["file"] == source_name and source["shape"] == shape and source["channels"] == CHANNELS[modality],
            "Locked source array specification differs from approved modality dimensions.")
    means, deviations, normalization_hash = _normalization(normalization_stats, config, modality, source)
    train, source_hash = _array(root, source_name, shape, source["sha256"])
    dev, dev_hash = _array(root, f"development_{modality}.npy", shape, DEVELOPMENT_SHA256[modality])
    train_rows, dev_rows = grouped["source_train", modality], grouped["development", modality]
    provenance = {
        "config_sha256": config_sha256,
        "source_train_array_sha256": source_hash,
        "development_array_sha256": dev_hash,
        "source_raw_sha256": sorted({row["source_file_sha256"] for row in train_rows}),
        "development_raw_sha256": sorted({row["source_file_sha256"] for row in dev_rows}),
        "window_manifest_sha256": config["provenance"]["e1_1"]["window_manifest_sha256"],
        "training_manifest_sha256": manifest_hash,
        "normalization_sha256": normalization_hash,
        "data_version": config["experiment_version"],
        "split_version": config["experiment_version"],
        "split_decision": config["split_decision"],
    }
    return _dataset(train, train_rows, means, deviations), _dataset(dev, dev_rows, means, deviations), provenance
