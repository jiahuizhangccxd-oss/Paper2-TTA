"""Validate and load the isolated source and development inputs of one C fold."""

import hashlib
import json
import re
from pathlib import Path

import numpy as np
from torch.utils.data import ConcatDataset

from .scara_e1_training_data import CHANNELS, WINDOW_LENGTH, WINDOWS_PER_RECORD, _array, _dataset, require


DATA_VERSION = "SCARA-E1-v0.2-A"
SPLIT_VERSION = "SCARA-E1-v0.3-C"
TRAINING_SCHEMA = "SCARA-E1-C-training-v1"
NORMALIZATION_SCHEMA = "SCARA-E1-C-normalization-v1"
FOLDS = {1: (3, 4), 2: (4, 3)}
SOURCE_FILENAMES = {1: "source_train", 2: "development"}
ROW_FIELDS = {"window_id", "record_id", "screw_id", "source_file_sha256", "array_row", "label"}


def read_pinned_json(path, digest):
    require(isinstance(digest, str) and re.fullmatch(r"[0-9a-f]{64}", digest), "Expected a pinned SHA256")
    require(path.is_file() and not path.is_symlink(), f"Expected a regular JSON file: {path.name}")
    payload = path.read_bytes()
    require(hashlib.sha256(payload).hexdigest() == digest, f"SHA256 mismatch: {path.name}")
    return json.loads(payload)


def _validate_rows(rows, modality):
    per_record = WINDOWS_PER_RECORD[modality]
    require(len(rows) == 4 * per_record, "Unexpected number of rows in a batch/modality")
    records = {}
    for index, row in enumerate(rows):
        require(set(row) == ROW_FIELDS and type(row["array_row"]) is int and row["array_row"] == index,
                "Unexpected manifest row fields or array index")
        require(type(row["label"]) is int and row["label"] in range(4), "Invalid fault label")
        for field in ("record_id", "window_id", "screw_id"):
            require(isinstance(row[field], str) and row[field] not in {"", "UNKNOWN"}, f"Invalid {field}")
        require(re.fullmatch(r"[0-9a-f]{64}", row["source_file_sha256"]) is not None, "Invalid raw record SHA256")
        identity = (row["label"], row["screw_id"], row["source_file_sha256"])
        members = records.setdefault(row["record_id"], (identity, []))
        require(members[0] == identity, "Conflicting identity within a record")
        members[1].append(row["window_id"])
    require(len(records) == 4 and sorted(identity[0] for identity, _ in records.values()) == list(range(4)),
            "Expected one record per fault class and batch")
    screws = {identity[0]: identity[1] for identity, _ in records.values()}
    require(len(set(screws.values())) == 3 and screws[2] == screws[3], "Normal and missing-ball grouping changed")
    require(len({identity[2] for identity, _ in records.values()}) == 4, "Repeated raw record in batch")
    for record, (_, windows) in records.items():
        expected = {f"{record}:{modality}:{start * WINDOW_LENGTH}" for start in range(per_record)}
        require(len(windows) == per_record and set(windows) == expected, "Missing, duplicated or displaced window")
    return {record: identity for record, (identity, _) in records.items()}


def _validate_manifest(manifest, fold):
    keys = {"schema", "fold", "data_version", "split_version", "source_batches", "development_batch", "modalities"}
    require(set(manifest) == keys and manifest["schema"] == TRAINING_SCHEMA and manifest["fold"] == fold
            and manifest["data_version"] == DATA_VERSION and manifest["split_version"] == SPLIT_VERSION
            and manifest["source_batches"] == [1, 2] and manifest["development_batch"] == FOLDS[fold][0]
            and set(manifest["modalities"]) == set(CHANNELS), "Expected a training-only manifest for this fold")
    modality_records = {}
    for mode, part in manifest["modalities"].items():
        require(set(part) == {"source", "development"} and len(part["source"]) == 2,
                "Training manifest must contain only two source blocks and development")
        blocks = [*part["source"], part["development"]]
        batch_records = {}
        for batch, block in zip((1, 2, FOLDS[fold][0]), blocks):
            name = f"{SOURCE_FILENAMES.get(batch, 'development')}_{mode}.npy"
            require(set(block) == {"batch_id", "filename", "sha256", "rows"}
                    and block["batch_id"] == batch and block["filename"] == name
                    and re.fullmatch(r"[0-9a-f]{64}", block["sha256"]) is not None,
                    "Unexpected role, batch, filename or SHA256 in training manifest")
            batch_records[batch] = _validate_rows(block["rows"], mode)
        all_records = [record for batch in batch_records.values() for record in batch]
        identities = [identity for batch in batch_records.values() for identity in batch.values()]
        require(len(set(all_records)) == 12 and len({row[1] for row in identities}) == 9
                and len({row[2] for row in identities}) == 12, "Record or physical screw crosses batch/role")
        modality_records[mode] = batch_records
    require(modality_records["vib"] == modality_records["elec"], "Record identities differ by modality")


def _normalization_parameters(stats, modality, sources, shape):
    require(stats["schema"] == NORMALIZATION_SCHEMA and stats["data_version"] == DATA_VERSION
            and stats["split_version"] == SPLIT_VERSION and stats["source_batches"] == [1, 2]
            and stats["fit_load_kg"] == 0 and stats["ddof"] == 0 and stats["dtype"] == "float64",
            "Expected frozen Batch 1+2, 0 kg normalization")
    entry = stats["modalities"][modality]
    expected = [{key: block[key] for key in ("filename", "sha256", "batch_id")} for block in sources]
    require(entry["sources"] == expected and entry["points_per_channel"] == 2 * shape[0] * shape[1],
            "Frozen statistics refer to different source inputs")
    require([channel["name"] for channel in entry["channels"]] == CHANNELS[modality],
            "Frozen statistics channel order differs")
    means = np.array([channel["mean"] for channel in entry["channels"]], dtype=np.float64)
    deviations = np.array([channel["std"] for channel in entry["channels"]], dtype=np.float64)
    require(np.isfinite(means).all() and np.isfinite(deviations).all() and (deviations >= 1e-12).all(),
            "Nonfinite or unsafe frozen channel statistics")
    return means, deviations


def load_training_inputs(modality, fold, config, data_root, bundle_root):
    """Load only one fold's source and development arrays; validate metadata first."""
    require(type(fold) is int and fold in FOLDS and modality in CHANNELS, "Unknown fold or modality")
    require(config["data_version"] == DATA_VERSION and config["split_version"] == SPLIT_VERSION,
            "Wrong source data or split version")
    spec = config["folds"][str(fold)]
    require((spec["development_batch"], spec["target_batch"]) == FOLDS[fold], "Incorrect fold role configuration")
    root, bundle = Path(data_root).resolve(strict=True), Path(bundle_root).resolve(strict=True)
    fold_root = bundle / f"fold_{fold}"
    require(fold_root.resolve(strict=True) == fold_root, "Unexpected fold directory redirect")
    manifest_path = fold_root / "training_manifest.json"
    stats_path = bundle / "normalization.json"
    manifest = read_pinned_json(manifest_path, spec["training_manifest_sha256"])
    _validate_manifest(manifest, fold)
    stats = read_pinned_json(stats_path, config["normalization_sha256"])
    part = manifest["modalities"][modality]
    shape = (4 * WINDOWS_PER_RECORD[modality], WINDOW_LENGTH, len(CHANNELS[modality]))
    means, deviations = _normalization_parameters(stats, modality, part["source"], shape)
    access = [
        {"role": "training_manifest", "path": str(manifest_path), "sha256": spec["training_manifest_sha256"]},
        {"role": "normalization", "path": str(stats_path), "sha256": config["normalization_sha256"]},
    ]
    datasets = []
    for role, directory, block in [("source", root, b) for b in part["source"]] + [
        ("development", fold_root, part["development"])
    ]:
        values, digest = _array(directory, block["filename"], shape, block["sha256"])
        datasets.append(_dataset(values, block["rows"], means, deviations))
        access.append({"role": role, "path": str(directory / block["filename"]), "sha256": digest,
                       "batch_id": block["batch_id"], "load_kg": 0})
    return ConcatDataset(datasets[:2]), datasets[2], {
        "fold": fold, "source_batches": [1, 2], "development_batch": spec["development_batch"],
        "target_batch": spec["target_batch"], "input_access": access,
        "data_version": DATA_VERSION, "split_version": SPLIT_VERSION, "split_decision": "D-SCARA-E1-002",
        "training_manifest_sha256": spec["training_manifest_sha256"],
        "normalization_sha256": config["normalization_sha256"],
        "source_raw_sha256": sorted({row["source_file_sha256"] for block in part["source"] for row in block["rows"]}),
        "development_raw_sha256": sorted({row["source_file_sha256"] for row in part["development"]["rows"]}),
    }
