"""Prepare isolated Scheme C inputs from the accepted E1-1 archive."""

import argparse
import csv
import hashlib
import io
import json
import platform
import re
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np


REPO = Path(__file__).resolve().parents[2]
DATA_VERSION = "SCARA-E1-v0.2-A"
SPLIT_VERSION = "SCARA-E1-v0.3-C"
DECISION = "D-SCARA-E1-002"
RUN_E1_1 = "20261112T213634+0800"
GENERATION_COMMIT = "be82a44cd7e4fc3966f86931d3452ecce6b7c5fb"
GENERATION_CONFIG = "2a15701c44bb4e4ae492b62aa14e52de7ff2f5b25cefd75ce5dd5d30e95aac32"
ARCHIVE_FILES = {"source_manifest.csv", "window_manifest.csv", "SHA256SUMS.txt"}
MODALITIES = {
    "vib": (29, ["x_axis", "y_axis", "z_axis"]),
    "elec": (50, [f"{name}_channel_data" for name in ("SF", "CF", "UF", "VF", "WF", "dCF")]),
}
LOADS = (0, 3, 6, 9)
CLASSES = {"Stuck2": 0, "Stuck1": 1, "Norm": 2, "Ball": 3}
HISTORICAL_ROLES = {1: "source_train", 2: "development", 3: "target", 4: "target"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha_file(path):
    with path.open("rb") as stream:
        digest = hashlib.sha256()
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
        return digest.hexdigest()


def csv_rows(payload):
    return list(csv.DictReader(io.StringIO(payload.decode("utf-8-sig"), newline="")))


def archive_inputs(data_root, metadata_root, archive_hashes):
    require(set(archive_hashes) == ARCHIVE_FILES and all(
        re.fullmatch(r"[a-f0-9]{64}", value) for value in archive_hashes.values()
    ), "Expected the private archive SHA256 mapping for the three historical inputs.")
    files = {name: (metadata_root / name).read_bytes() for name in archive_hashes}
    for name, payload in files.items():
        require(sha_bytes(payload) == archive_hashes[name], f"E1-1 archive checksum mismatch: {name}")
    historical_hashes = {}
    for line in files["SHA256SUMS.txt"].decode("utf-8").splitlines():
        checksum, name = line.split("  ", 1)
        path = Path(name).resolve()
        if path.parent == data_root and path.suffix == ".npy":
            require(path.name not in historical_hashes and re.fullmatch(r"[a-f0-9]{64}", checksum),
                    "Invalid or repeated archived array checksum.")
            historical_hashes[path.name] = checksum
    require(set(historical_hashes) == {f"{role}_{mode}.npy" for role in set(HISTORICAL_ROLES.values()) for mode in MODALITIES},
            "The approved archive does not bind the requested data root to all six array identities.")
    return csv_rows(files["source_manifest.csv"]), csv_rows(files["window_manifest.csv"]), historical_hashes


def validate_metadata(records, windows, data_root):
    by_id = {row["record_id"]: row for row in records}
    require(len(by_id) == len(records) == 40 and len({row["source_file_sha256"] for row in records}) == 40,
            "Expected 40 unique archived source identities.")
    screws_by_batch = []
    for batch in range(1, 5):
        members = [row for row in records if int(row["batch_id"]) == batch]
        loads = (0,) if batch in (1, 2) else LOADS
        cells = Counter((int(row["load_kg"]), row["fault_code"]) for row in members)
        require(cells == Counter({(load, fault): 1 for load in loads for fault in CLASSES}),
                f"Invalid class/condition coverage in Batch {batch}.")
        screws_by_fault = {fault: {row["screw_id"] for row in members if row["fault_code"] == fault} for fault in CLASSES}
        screws = set.union(*screws_by_fault.values())
        require(len(screws) == 3 and all(len(values) == 1 for values in screws_by_fault.values())
                and screws_by_fault["Norm"] == screws_by_fault["Ball"] and "UNKNOWN" not in screws and "" not in screws,
                f"Invalid physical-object grouping in Batch {batch}.")
        require(all(screws.isdisjoint(previous) for previous in screws_by_batch), "Physical object crosses batches.")
        screws_by_batch.append(screws)
        for row in members:
            require(row["split_id"] == HISTORICAL_ROLES[batch] and int(row["speed_rpm"]) == 4000
                    and int(row["fault_class"]) == CLASSES[row["fault_code"]]
                    and row["source_id"] == f"sha256:{row['source_file_sha256']}" and row["split_version"] == DATA_VERSION,
                    "Archived source provenance does not match Scheme C inputs.")

    require(len(windows) == len({row["window_id"] for row in windows}) == 3160, "Expected 3160 unique archived windows.")
    record_windows, array_rows, groups = defaultdict(list), defaultdict(list), defaultdict(list)
    for row in windows:
        source = by_id[row["record_id"]]
        mode = row["modality"]
        _, channels = MODALITIES[mode]
        require(all(row[key] == source[key] for key in (
            "source_file_sha256", "screw_id", "batch_id", "load_kg", "fault_class", "speed_rpm", "split_id",
        )) and row["label"] == row["fault_class"], "Archived window/record identity mismatch.")
        require(row["data_version"] == row["split_version"] == DATA_VERSION
                and row["generation_code_commit"] == GENERATION_COMMIT and row["config_sha256"] == GENERATION_CONFIG
                and row["normalization_fit_source"] == "NONE" and row["sample_level_sync"] == "UNVERIFIED" and row["pairing_id"] == "",
                "Archived window provenance does not match accepted E1-1.")
        start = int(row["start_sample"])
        require(start >= 0 and int(row["end_sample_exclusive"]) - start == 1024
                and row["window_length"] == row["stride"] == "1024" and row["sampling_rate"] == "1600"
                and json.loads(row["channel_names"]) == channels, "Unexpected archived window geometry or channels.")
        filename = f"{row['split_id']}_{mode}.npy"
        require(Path(row["data_file"]).resolve() == data_root / filename, "Archived array identity differs from expected path.")
        array_rows[filename].append(int(row["array_row"]))
        record_windows[row["record_id"], mode].append(start)
        groups[int(row["batch_id"]), int(row["load_kg"]), mode].append(row)
    require(len(record_windows) == 80, "Incomplete per-record modality coverage.")
    for (_, mode), starts in record_windows.items():
        require(sorted(starts) == list(range(0, MODALITIES[mode][0] * 1024, 1024)), "Archived record has incomplete windows.")
    for filename, indexes in array_rows.items():
        require(sorted(indexes) == list(range(len(indexes))), f"Invalid archived array row coverage: {filename}")
    return {key: sorted(rows, key=lambda row: int(row["array_row"])) for key, rows in groups.items()}


def regular_file(data_root, name):
    path = data_root / name
    require(path.is_file() and not path.is_symlink() and path.resolve(strict=True) == path, f"Expected regular input: {name}")
    return path


def source_stats(data_root, hashes):
    result = {}
    for mode, (count, channels) in MODALITIES.items():
        sources, arrays = [], []
        for batch in (1, 2):
            name = f"{HISTORICAL_ROLES[batch]}_{mode}.npy"
            path = regular_file(data_root, name)
            payload = path.read_bytes()
            require(sha_bytes(payload) == hashes[name], f"Historical source array changed: {name}")
            values = np.load(io.BytesIO(payload), allow_pickle=False)
            require(values.shape == (4 * count, 1024, len(channels)) and values.dtype == np.float64
                    and np.isfinite(values).all(), f"Invalid historical source array: {name}")
            sources.append({"filename": name, "sha256": hashes[name], "batch_id": batch})
            arrays.append(values)
        combined = np.concatenate(arrays, axis=0)
        means = combined.mean(axis=(0, 1), dtype=np.float64)
        deviations = combined.std(axis=(0, 1), ddof=0, dtype=np.float64)
        require(np.isfinite(means).all() and np.isfinite(deviations).all() and np.all(deviations >= 1e-12),
                f"Invalid frozen source-only statistics for {mode}.")
        result[mode] = {"sources": sources, "points_per_channel": combined.shape[0] * 1024,
                        "channels": [{"name": name, "mean": float(mean), "std": float(std)}
                                     for name, mean, std in zip(channels, means, deviations)]}
    return {"schema": "SCARA-E1-C-normalization-v1", "data_version": DATA_VERSION, "split_version": SPLIT_VERSION,
            "source_batches": [1, 2], "fit_load_kg": 0, "ddof": 0, "dtype": "float64", "modalities": result}


def read_dev_blocks(data_root, hashes, groups):
    development, provenance = {}, {}
    for mode, (count, channels) in MODALITIES.items():
        name = f"target_{mode}.npy"
        path = regular_file(data_root, name)
        shape = (32 * count, 1024, len(channels))
        row_bytes = shape[1] * shape[2] * np.dtype("<f8").itemsize
        with path.open("rb", buffering=0) as stream:
            require(np.lib.format.read_magic(stream) == (1, 0), "Unsupported archived NPY header version.")
            observed_shape, fortran, dtype = np.lib.format.read_array_header_1_0(stream)
            require(observed_shape == shape and not fortran and dtype == np.dtype("<f8"), "Unexpected archived NPY header.")
            offset = stream.tell()
            require(path.stat().st_size == offset + shape[0] * row_bytes, "Unexpected archived NPY length.")
            reads = []
            for batch in (3, 4):
                permitted_rows = groups[batch, 0, mode]
                require(len(permitted_rows) == 4 * count, "Incomplete isolated development cohort.")
                rows = [int(row["array_row"]) for row in permitted_rows]
                require(rows == list(range(rows[0], rows[0] + len(rows))), "Development array rows are not consecutive.")
                byte_start = offset + rows[0] * row_bytes
                byte_length = len(rows) * row_bytes
                stream.seek(byte_start)
                selected = stream.read(byte_length)
                require(len(selected) == byte_length, "Truncated approved development block.")
                array = np.frombuffer(selected, dtype=dtype).reshape(len(rows), *shape[1:])
                require(np.isfinite(array).all(), "Nonfinite approved development values.")
                development[batch, mode] = array
                reads.append({"batch_id": batch, "load_kg": 0, "first_array_row": rows[0], "row_count": len(rows),
                              "byte_start": byte_start, "byte_length": byte_length, "payload_sha256": sha_bytes(selected)})
        provenance[mode] = {"file": str(path), "historical_file_sha256": hashes[name],
                            "historical_file_sha256_recomputed": False, "header_bytes_read": offset, "payload_reads": reads}
    return development, provenance


def manifest_row(row, array_row=None):
    return {"window_id": row["window_id"], "record_id": row["record_id"], "screw_id": row["screw_id"],
            "source_file_sha256": row["source_file_sha256"],
            "array_row": int(row["array_row"]) if array_row is None else array_row, "label": int(row["label"])}


def write_json(path, contents):
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(contents, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")


def write_fold(out, fold, development_batch, target_batch, data, groups, normalization, history):
    directory = out / f"fold_{fold}"
    directory.mkdir(exist_ok=False)
    training, target = {}, {}
    for mode in MODALITIES:
        filename = f"development_{mode}.npy"
        path = directory / filename
        with path.open("xb") as stream:
            np.save(stream, data[development_batch, mode], allow_pickle=False)
        source = [{**info, "rows": [manifest_row(row) for row in groups[info["batch_id"], 0, mode]]}
                  for info in normalization["modalities"][mode]["sources"]]
        development = {"batch_id": development_batch, "filename": filename, "sha256": sha_file(path),
                       "rows": [manifest_row(row, i) for i, row in enumerate(groups[development_batch, 0, mode])]}
        training[mode] = {"source": source, "development": development}
        target_name = f"target_{mode}.npy"
        target[mode] = {"filename": target_name, "historical_sha256": history[target_name],
                        "rows": [{**manifest_row(row), "batch_id": target_batch, "load_kg": load}
                                 for load in LOADS for row in groups[target_batch, load, mode]]}
    common = {"fold": fold, "data_version": DATA_VERSION, "split_version": SPLIT_VERSION}
    write_json(directory / "training_manifest.json", {"schema": "SCARA-E1-C-training-v1", **common,
               "source_batches": [1, 2], "development_batch": development_batch, "modalities": training})
    write_json(directory / "target_manifest.json", {"schema": "SCARA-E1-C-target-v1", **common,
               "target_batch": target_batch, "modalities": target})


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--e1-1-data", type=Path, required=True, help="Accepted E1-1 array directory")
    parser.add_argument("--e1-1-metadata", type=Path, required=True, help="Accepted E1-1 private metadata directory")
    parser.add_argument("--archive-hashes", type=Path, required=True,
                        help="Private JSON mapping of the three approved historical filenames to SHA256")
    parser.add_argument("--output", type=Path, required=True, help="New private Scheme C archive directory")
    args = parser.parse_args(argv)
    started = datetime.now(timezone.utc).isoformat()
    data_root, metadata_root = (p.resolve(strict=True) for p in (args.e1_1_data, args.e1_1_metadata))
    out = args.output.resolve()
    require(data_root.name == metadata_root.name == RUN_E1_1, "Expected the accepted E1-1 run.")
    require(not out.exists() and not out.is_relative_to(REPO) and not out.is_relative_to(data_root)
            and not data_root.is_relative_to(out), "Expected a new output directory outside the repository and E1-1 arrays.")
    archive_hashes = json.loads(args.archive_hashes.read_bytes())
    records, windows, history = archive_inputs(data_root, metadata_root, archive_hashes)
    groups = validate_metadata(records, windows, data_root)
    normalization = source_stats(data_root, history)
    development, dev_reads = read_dev_blocks(data_root, history, groups)
    out.mkdir(parents=True, exist_ok=False)
    write_json(out / "normalization.json", normalization)
    for fold, dev_batch, target_batch in ((1, 3, 4), (2, 4, 3)):
        write_fold(out, fold, dev_batch, target_batch, development, groups, normalization, history)
    commit = subprocess.check_output(["git", "--no-optional-locks", "rev-parse", "HEAD"], cwd=REPO, text=True).strip()
    write_json(out / "preparation_manifest.json", {
        "schema": "SCARA-E1-C-preparation-v1", "status": "PREPARED", "decision": DECISION,
        "run_id": out.name, "data_version": DATA_VERSION, "split_version": SPLIT_VERSION,
        "source_root": str(data_root), "e1_1_metadata_root": str(metadata_root), "e1_1_metadata_sha256": archive_hashes,
        "source_arrays_opened": [f"{HISTORICAL_ROLES[batch]}_{mode}.npy" for batch in (1, 2) for mode in MODALITIES],
        "development_reads_from_historical_target_arrays": dev_reads,
        "historical_target_labels_access": "FULL_E1_1_WINDOW_METADATA_READ_FOR_PRIVATE_MANIFEST_PREPARATION_ONLY",
        "folds": {"1": {"source": [1, 2], "development": [3], "target": [4]},
                  "2": {"source": [1, 2], "development": [4], "target": [3]}},
        "started_at": started, "finished_at": datetime.now(timezone.utc).isoformat(),
        "argv": sys.orig_argv, "git_baseline_commit": commit,
        "preparation_code_sha256": sha_file(Path(__file__).resolve()),
        "runtime": {"python": platform.python_version(), "numpy": np.__version__, "platform": platform.platform()},
    })
    outputs = sorted(path for path in out.rglob("*") if path.is_file())
    with (out / "SHA256SUMS.txt").open("x", encoding="utf-8", newline="\n") as stream:
        for path in outputs:
            stream.write(f"{sha_file(path)}  {path.relative_to(out).as_posix()}\n")
    print(f"Prepared {len(outputs)} Scheme C artifacts and checksum list under {out}")


if __name__ == "__main__":
    main()
