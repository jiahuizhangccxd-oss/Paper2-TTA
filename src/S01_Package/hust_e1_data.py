"""Role-isolated HUST E1 inputs and trusted, label-separated preparation.

Preparation functions consume already selected windows in memory. They never
open an original source NPY or cut windows. Real-data preparation requires its
own authorization. Prepare an anonymous view once and reuse that frozen view
across models, folds and seeds so its opaque identities remain paired.
"""

import hashlib
import io
import json
import os
import re
import secrets
import stat
import uuid
from collections import Counter
from pathlib import Path, PureWindowsPath

import numpy as np
import torch
from torch.utils.data import Dataset


WINDOW_LENGTH = 2048
BLOCK_LENGTH = 32768
WINDOWS_PER_BLOCK = 16
WINDOWS_PER_RECORD = 80
CHANNEL_ORDER = ["X", "Y", "Z", "Sound"]
CLASS_NAMES = ("BF", "BOW", "BROKEN", "H", "MISAL", "UNBAL")
FREQUENCIES = (5, 10, 20, 30)
FOLDS = {
    1: {"train": (2, 3, 4), "development": (1,), "source_holdout": (0,)},
    2: {"train": (0, 3, 4), "development": (2,), "source_holdout": (1,)},
    3: {"train": (0, 1, 4), "development": (3,), "source_holdout": (2,)},
    4: {"train": (0, 1, 2), "development": (4,), "source_holdout": (3,)},
    5: {"train": (1, 2, 3), "development": (0,), "source_holdout": (4,)},
}
WINDOW_FIELDS = {
    "record_id", "class_id", "set_frequency_hz", "block_id", "window_id",
    "window_start", "window_end", "raw_file_sha256", "array_file_sha256",
}
TRAINING_SCHEMA = "HUST-E1-training-bundle-v1"
NORMALIZATION_SCHEMA = "HUST-E1-normalization-v1"
ANONYMOUS_SCHEMA = "HUST-E1-anonymous-view-v1"
SCORE_SCHEMA = "HUST-E1-score-labels-v1"
ANONYMOUS_FIELDS = {"anonymous_record_id", "block_id", "window_id", "set_frequency_hz"}
NORMALIZATION_FIELDS = {
    "schema", "source_frequency_hz", "fold", "channel_order", "fit_role",
    "fit_window_count", "points_per_channel", "dtype", "ddof", "mean", "std",
    "fit_values_sha256", "fit_membership_sha256", "source_array_sha256", "source_raw_sha256",
}


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _keys(value, expected, name):
    _require(isinstance(value, dict) and set(value) == set(expected), name + " schema mismatch")


def _integer(value, choices, name):
    _require(type(value) is int and value in choices, "Invalid " + name)


def _digest(value):
    _require(isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None,
             "Invalid SHA256")


def canonical_bytes(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"),
                      allow_nan=False).encode("utf-8")


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _unique_object(pairs):
    value = {}
    for key, item in pairs:
        _require(key not in value, "Duplicate JSON key")
        value[key] = item
    return value


def _invalid_constant(value):
    raise ValueError("Non-finite JSON number: " + value)


def read_json(path):
    with Path(path).open("r", encoding="utf-8") as stream:
        return json.load(stream, object_pairs_hook=_unique_object, parse_constant=_invalid_constant)


def write_json(path, value):
    """Create a JSON file exclusively, preserving an existing artifact."""
    with Path(path).open("xb") as stream:
        stream.write(canonical_bytes(value) + b"\n")


def membership_sha256(rows):
    return hashlib.sha256(canonical_bytes(rows)).hexdigest()


def _values(values, count):
    _require(isinstance(values, np.ndarray) and values.shape == (count, WINDOW_LENGTH, 4),
             "Expected aligned [N,2048,4] windows in X,Y,Z,Sound order")
    _require(values.dtype.kind == "f" and values.dtype.itemsize == 8,
             "Signals must retain their original float64 precision")
    result = np.asarray(values, dtype=np.float64)
    bad = [CHANNEL_ORDER[index] for index in range(4)
           if not np.isfinite(result[:, :, index]).all()]
    _require(not bad, "Signals contain non-finite values in channels: " + ",".join(bad))
    return result


def values_sha256(values):
    """Hash canonical little-endian float64 window values, independent of strides."""
    return hashlib.sha256(np.ascontiguousarray(values, dtype="<f8").tobytes()).hexdigest()


def validate_window_metadata(rows, expected_frequency=None):
    _require(isinstance(rows, list) and bool(rows), "Window metadata must be a nonempty list")
    identities, positions, records = set(), set(), {}
    for row in rows:
        _keys(row, WINDOW_FIELDS, "Window")
        for key in ("record_id", "window_id"):
            _require(isinstance(row[key], str) and bool(row[key]), "Invalid " + key)
        _integer(row["class_id"], range(6), "class_id")
        _integer(row["set_frequency_hz"], FREQUENCIES, "set_frequency_hz")
        _integer(row["block_id"], range(5), "block_id")
        start, end = row["window_start"], row["window_end"]
        _require(type(start) is int and type(end) is int and start >= 0
                 and start % WINDOW_LENGTH == 0 and end == start + WINDOW_LENGTH
                 and end <= 5 * BLOCK_LENGTH and start // BLOCK_LENGTH == row["block_id"]
                 and (end - 1) // BLOCK_LENGTH == row["block_id"], "Invalid window boundaries")
        if expected_frequency is not None:
            _require(row["set_frequency_hz"] == expected_frequency, "Mixed source frequencies")
        _digest(row["raw_file_sha256"])
        _digest(row["array_file_sha256"])
        position = (row["record_id"], start)
        _require(row["window_id"] not in identities and position not in positions,
                 "Duplicate window identity or record offset")
        identities.add(row["window_id"])
        positions.add(position)
        identity = (row["class_id"], row["set_frequency_hz"], row["raw_file_sha256"],
                    row["array_file_sha256"])
        _require(records.setdefault(row["record_id"], identity) == identity,
                 "Inconsistent acquisition identity")
    return rows


def build_window_metadata(records):
    """Describe the existing 80 windows per acquisition, without reading signals."""
    _require(isinstance(records, list) and bool(records), "Expected acquisition metadata")
    fields = WINDOW_FIELDS - {"block_id", "window_id", "window_start", "window_end"}
    rows = []
    for record in records:
        _keys(record, fields, "Record")
        for index in range(WINDOWS_PER_RECORD):
            start = index * WINDOW_LENGTH
            rows.append({**record, "block_id": start // BLOCK_LENGTH,
                         "window_id": f"{record['record_id']}:{start}",
                         "window_start": start, "window_end": start + WINDOW_LENGTH})
    return validate_window_metadata(rows)


def _role_rows(rows, source_frequency_hz, fold, role):
    _integer(source_frequency_hz, FREQUENCIES, "source_frequency_hz")
    _integer(fold, FOLDS, "fold")
    validate_window_metadata(rows, source_frequency_hz)
    blocks = FOLDS[fold][role]
    expected_starts = {block * BLOCK_LENGTH + index * WINDOW_LENGTH
                       for block in blocks for index in range(WINDOWS_PER_BLOCK)}
    expected_count = len(expected_starts)
    _require(Counter(row["class_id"] for row in rows) == {label: expected_count for label in range(6)},
             "Incorrect " + role + " class/window coverage")
    for label in range(6):
        members = [row for row in rows if row["class_id"] == label]
        _require(len({row["record_id"] for row in members}) == 1
                 and {row["window_start"] for row in members} == expected_starts,
                 "Incorrect " + role + " acquisition/block membership")


def split_windows(rows, source_frequency_hz, fold):
    """Split one source frequency's metadata into the locked five-fold roles."""
    _integer(fold, FOLDS, "fold")
    validate_window_metadata(rows, source_frequency_hz)
    _require(len(rows) == 480, "A source frequency requires 480 existing windows")
    result = {role: [dict(row) for row in rows if row["block_id"] in blocks]
              for role, blocks in FOLDS[fold].items()}
    for role, selected in result.items():
        _role_rows(selected, source_frequency_hz, fold, role)
    return result


def _validate_normalization(stats):
    _keys(stats, NORMALIZATION_FIELDS, "Normalization")
    _require(stats["schema"] == NORMALIZATION_SCHEMA and stats["channel_order"] == CHANNEL_ORDER
             and stats["fit_role"] == "train" and stats["fit_window_count"] == 288
             and stats["points_per_channel"] == 589824 and stats["dtype"] == "float64"
             and type(stats["ddof"]) is int and stats["ddof"] == 0, "Invalid normalization protocol")
    _require(type(stats["fit_window_count"]) is int and type(stats["points_per_channel"]) is int,
             "Normalization counts must be integers")
    _integer(stats["source_frequency_hz"], FREQUENCIES, "source_frequency_hz")
    _integer(stats["fold"], FOLDS, "fold")
    for key in ("fit_values_sha256", "fit_membership_sha256"):
        _digest(stats[key])
    for key in ("source_array_sha256", "source_raw_sha256"):
        hashes = stats[key]
        _require(isinstance(hashes, list) and bool(hashes) and all(isinstance(item, str) for item in hashes)
                 and hashes == sorted(set(hashes)),
                 "Invalid normalization source hashes")
        for value in hashes:
            _digest(value)
    for key in ("mean", "std"):
        _require(isinstance(stats[key], list) and len(stats[key]) == 4
                 and all(type(value) in (int, float) for value in stats[key]),
                 "Expected four numeric normalization channels")
    mean, std = np.asarray(stats["mean"], dtype=np.float64), np.asarray(stats["std"], dtype=np.float64)
    bad_mean = [CHANNEL_ORDER[index] for index in range(4) if not np.isfinite(mean[index])]
    _require(not bad_mean, "Non-finite channel mean: " + ",".join(bad_mean))
    bad = [CHANNEL_ORDER[index] for index in range(4)
           if not np.isfinite(std[index]) or std[index] <= 0]
    _require(not bad, "Non-finite or non-positive channel standard deviation: " + ",".join(bad))
    return mean, std


def fit_normalization(values, train_rows, source_frequency_hz, fold):
    """Fit the exact float64, ddof=0 source-training formula without epsilon."""
    _role_rows(train_rows, source_frequency_hz, fold, "train")
    values = _values(values, 288)
    mean = values.mean(axis=(0, 1), dtype=np.float64)
    std = np.sqrt(np.mean((values - mean) ** 2, axis=(0, 1), dtype=np.float64))
    stats = {
        "schema": NORMALIZATION_SCHEMA, "source_frequency_hz": source_frequency_hz, "fold": fold,
        "channel_order": list(CHANNEL_ORDER), "fit_role": "train", "fit_window_count": 288,
        "points_per_channel": 589824, "dtype": "float64", "ddof": 0,
        "mean": mean.tolist(), "std": std.tolist(), "fit_values_sha256": values_sha256(values),
        "fit_membership_sha256": membership_sha256(train_rows),
        "source_array_sha256": sorted({row["array_file_sha256"] for row in train_rows}),
        "source_raw_sha256": sorted({row["raw_file_sha256"] for row in train_rows}),
    }
    _validate_normalization(stats)
    return stats


def apply_normalization(values, stats):
    mean, std = _validate_normalization(stats)
    values = _values(values, len(values))
    with np.errstate(over="ignore", invalid="ignore"):
        normalized = ((values - mean) / std).astype(np.float32)
    bad = [CHANNEL_ORDER[index] for index in range(4)
           if not np.isfinite(normalized[:, :, index]).all()]
    _require(not bad, "Normalization produced non-finite float32 inputs in channels: " + ",".join(bad))
    return normalized


def _relative_file(root, filename):
    _require(isinstance(filename, str) and bool(filename), "Invalid role-specific filename")
    windows = PureWindowsPath(filename)
    parts = re.split(r"[/\\]", filename)
    _require(not windows.drive and not windows.root and not Path(filename).is_absolute()
             and all(part not in ("", ".", "..") and ":" not in part for part in parts),
             "Input path must stay within the bundle directory")
    path = (root / Path(*parts)).resolve()
    _require(path.is_relative_to(root.resolve()) and path.suffix == ".npy", "Input path escapes bundle")
    return path


def _array_file_signature(information):
    _require(stat.S_ISREG(information.st_mode) and information.st_nlink == 1,
             "Array snapshot requires a regular file with a unique hard-link identity")
    reparse_point = (getattr(information, "st_file_attributes", 0)
                     & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400))
    _require(not reparse_point and information.st_dev >= 0 and information.st_ino > 0,
             "Array snapshot file identity is unavailable or redirected")
    return (information.st_dev, information.st_ino, information.st_size,
            information.st_mtime_ns, information.st_ctime_ns)


def _read_array_snapshot(path, count):
    """Read one bounded, immutable snapshot; ordinary open is not an exclusive lock."""
    _integer(count, range(1, len(FREQUENCIES) * 6 * WINDOWS_PER_RECORD + 1), "array window count")
    path = _canonical_regular_file(path)
    before = _array_file_signature(path.lstat())
    payload_bytes = count * WINDOW_LENGTH * 4 * 8
    _require(payload_bytes + 10 <= before[2] <= payload_bytes + 10000,
             "Array snapshot file size is outside the expected payload/header bounds")
    with path.open("rb", buffering=0) as stream:
        opened = _array_file_signature(os.fstat(stream.fileno()))
        _require(opened == before, "Array identity changed before snapshot read")
        snapshot = stream.read(before[2])
        _require(isinstance(snapshot, bytes) and len(snapshot) == before[2],
                 "Array snapshot read is truncated")
        after = _array_file_signature(os.fstat(stream.fileno()))
        current_path = _canonical_regular_file(path)
        current = _array_file_signature(current_path.lstat())
        _require(after == before and current == before,
                 "Array identity or file state changed during snapshot read")
    return snapshot


def _validate_array_snapshot(snapshot, count):
    """Validate a bounded NPY header and exact payload before NumPy decoding."""
    with io.BytesIO(snapshot) as stream:
        try:
            version = np.lib.format.read_magic(stream)
        except (ValueError, EOFError) as error:
            raise ValueError("Invalid NPY magic in array snapshot") from error
        _require(version in ((1, 0), (2, 0), (3, 0)), "Unsupported array snapshot NPY version")
        length_size = 2 if version == (1, 0) else 4
        length_field = stream.read(length_size)
        _require(len(length_field) == length_size, "Truncated NPY header length")
        header_length = int.from_bytes(length_field, "little")
        _require(0 < header_length and 8 + length_size + header_length <= 10000,
                 "Array snapshot NPY header exceeds the 10000-byte bound")
        stream.seek(8)
        try:
            if version == (1, 0):
                shape, fortran_order, dtype = np.lib.format.read_array_header_1_0(stream, max_header_size=10000)
            elif version == (2, 0):
                shape, fortran_order, dtype = np.lib.format.read_array_header_2_0(stream, max_header_size=10000)
            else:
                shape, fortran_order, dtype = np.lib.format._read_array_header(stream, version, max_header_size=10000)
        except (ValueError, EOFError, UnicodeError, TypeError) as error:
            raise ValueError("Invalid or truncated NPY header in array snapshot") from error
        _require(shape == (count, WINDOW_LENGTH, 4) and all(type(value) is int for value in shape),
                 "Array snapshot shape differs from the authorized window count")
        _require(dtype.kind == "f" and dtype.itemsize == 8 and not dtype.hasobject,
                 "Prepared signals must retain float64 values")
        _require(type(fortran_order) is bool, "Invalid NPY array order")
        _require(stream.tell() + count * WINDOW_LENGTH * 4 * 8 == len(snapshot),
                 "Array snapshot has a truncated payload or trailing bytes")


def _load_array(path, digest, count):
    snapshot = _read_array_snapshot(path, count)
    _require(hashlib.sha256(snapshot).hexdigest() == digest, "Role-specific array SHA256 mismatch")
    _validate_array_snapshot(snapshot, count)
    values = np.load(io.BytesIO(snapshot), allow_pickle=False)
    _require(values.dtype.kind == "f" and values.dtype.itemsize == 8,
             "Prepared signals must retain float64 values")
    return _values(values, count)


class HUSTTrainingDataset(Dataset):
    def __init__(self, values, rows):
        self.values = values
        self.rows = [dict(row) for row in rows]

    def __len__(self):
        return len(self.rows)

    def __getitem__(self, index):
        value, row = self.values[index], self.rows[index]
        return {"vibration": torch.from_numpy(value[:, :3].T.copy()),
                "acoustic": torch.from_numpy(value[:, 3:].T.copy()),
                "label": torch.tensor(row["class_id"], dtype=torch.long), "window_id": row["window_id"]}


def _validate_input_provenance(provenance, source_frequency_hz, fold, rows):
    _keys(provenance, {"source_access"}, "Input provenance")
    access = provenance["source_access"]
    _keys(access, {"path", "source_frequency_hz", "fold", "array_sha256_expected", "array_sha256_status",
                   "header", "authorized_row_indices", "read_intervals", "signal_bytes_read"}, "Source access")
    _integer(access["source_frequency_hz"], FREQUENCIES, "source_frequency_hz")
    _integer(access["fold"], FOLDS, "fold")
    _require(access["source_frequency_hz"] == source_frequency_hz and access["fold"] == fold
             and access["array_sha256_status"] == "E0_EXPECTED_NOT_REHASHED",
             "Invalid bounded-source provenance context")
    expected_name = f"HUST_{source_frequency_hz:02d}Hz_6_data.npy"
    _require(isinstance(access["path"], str) and Path(access["path"]).name == expected_name,
             "Bounded-source provenance filename mismatch")
    _digest(access["array_sha256_expected"])
    _require({row["array_file_sha256"] for row in rows} == {access["array_sha256_expected"]},
             "Bounded-source provenance differs from E0 expected array SHA256")
    header = access["header"]
    _keys(header, {"npy_version", "shape", "dtype", "fortran_order", "data_offset", "bytes_read"}, "Source header")
    _require(header["npy_version"] in ([1, 0], [2, 0], [3, 0]) and header["shape"] == [480, 2048, 4]
             and header["dtype"] == "<f8" and header["fortran_order"] is False
             and type(header["data_offset"]) is int and header["data_offset"] >= 10
             and type(header["bytes_read"]) is int and header["bytes_read"] == header["data_offset"],
             "Invalid bounded-source header")
    indices, intervals = access["authorized_row_indices"], access["read_intervals"]
    expected_indices = {80 * row["class_id"] + row["window_start"] // WINDOW_LENGTH for row in rows}
    _require(isinstance(indices, list) and len(indices) == 384
             and all(type(index) is int for index in indices)
             and len(set(indices)) == 384 and set(indices) == expected_indices,
             "Bounded-source provenance contains an unauthorized row")
    row_bytes = WINDOW_LENGTH * 4 * 8
    _require(isinstance(intervals, list) and len(intervals) == 384
             and type(access["signal_bytes_read"]) is int and access["signal_bytes_read"] == 384 * row_bytes,
             "Invalid bounded-source read count")
    for index, interval in zip(indices, intervals):
        _keys(interval, {"array_row", "byte_offset", "byte_count"}, "Source interval")
        _require(all(type(value) is int for value in interval.values())
                 and interval == {"array_row": index, "byte_offset": header["data_offset"] + index * row_bytes,
                                  "byte_count": row_bytes}, "Invalid bounded-source read interval")


def _canonical_regular_file(path, *, expected_name=None):
    """Reject redirected paths and files whose hard-link identity is ambiguous."""
    candidate = Path(path).absolute()
    if expected_name is not None:
        _require(candidate.name == expected_name, "Unexpected prepared role filename")
    try:
        _require(candidate.resolve(strict=True) == candidate, "Input path is not canonical or is redirected")
        information = candidate.lstat()
        _require(stat.S_ISREG(information.st_mode) and information.st_nlink == 1,
                 "Input must be a regular file with a unique hard-link identity")
        for component in (candidate, *candidate.parents):
            information = component.lstat()
            reparse_point = (getattr(information, "st_file_attributes", 0)
                             & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400))
            _require(not stat.S_ISLNK(information.st_mode)
                     and not reparse_point,
                     "Symlink, junction or reparse-point input paths are prohibited")
    except (OSError, RuntimeError) as error:
        raise ValueError("Cannot establish canonical, unredirected input identity") from error
    return candidate


def preflight_training_bundle(bundle_path, normalization_path, *, expected_source_frequency, expected_fold,
                              expected_training_id=None, expected_model_type=None, expected_seed=None,
                              expected_bundle_sha256=None, expected_normalization_sha256=None):
    """Bind task identity using JSON and filesystem metadata before any NPY open.

    The schema has no independent dataset ID or data-release version. Provenance
    is established by the existing schema, source artifact hashes, source/fold
    membership and the actual bundle digest. Array content hashes and fit-value
    hashes are checked later, during authorized role-array loading.
    """
    _integer(expected_source_frequency, FREQUENCIES, "expected_source_frequency")
    _integer(expected_fold, FOLDS, "expected_fold")
    task_fields = (expected_training_id, expected_model_type, expected_seed)
    if any(value is not None for value in task_fields):
        _require(all(value is not None for value in task_fields), "All three expected task identity fields are required")
        from .hust_e1_inference import training_id
        _require(training_id(expected_source_frequency, expected_fold, expected_model_type, expected_seed)
                 == expected_training_id, "Expected training identity is inconsistent")
    for digest in (expected_bundle_sha256, expected_normalization_sha256):
        if digest is not None:
            _digest(digest)
    bundle_path, normalization_path = Path(bundle_path), Path(normalization_path)
    _require(bundle_path.suffix.lower() == ".json" and normalization_path.suffix.lower() == ".json",
             "Bundle and normalization inputs must both be JSON metadata files")
    bundle_path = _canonical_regular_file(bundle_path)
    normalization_path = _canonical_regular_file(normalization_path)
    payload = bundle_path.read_bytes()
    bundle_hash = hashlib.sha256(payload).hexdigest()
    if expected_bundle_sha256 is not None:
        _require(bundle_hash == expected_bundle_sha256, "Expected training bundle SHA256 mismatch")
    bundle = json.loads(payload, object_pairs_hook=_unique_object, parse_constant=_invalid_constant)
    fields = {"schema", "source_frequency_hz", "fold", "normalization_sha256", "roles"}
    _require(isinstance(bundle, dict) and (set(bundle) == fields or set(bundle) == fields | {"input_provenance"}),
             "Training bundle schema mismatch")
    _require(bundle["schema"] == TRAINING_SCHEMA, "Invalid training schema")
    source, fold = bundle["source_frequency_hz"], bundle["fold"]
    _integer(source, FREQUENCIES, "source_frequency_hz")
    _integer(fold, FOLDS, "fold")
    _require(source == expected_source_frequency and fold == expected_fold,
             "Training bundle source/fold differs from the requested task")
    _digest(bundle["normalization_sha256"])
    _keys(bundle["roles"], {"train", "development"}, "Training roles")
    paths = {}
    all_rows = []
    for role in ("train", "development"):
        entry = bundle["roles"][role]
        _keys(entry, {"filename", "sha256", "windows"}, role)
        _digest(entry["sha256"])
        _role_rows(entry["windows"], source, fold, role)
        expected_name = "source_train.npy" if role == "train" else "source_development.npy"
        _require(entry["filename"] == expected_name, "Training requires the exact bare role-specific filename")
        paths[role] = _canonical_regular_file(bundle_path.parent / expected_name, expected_name=expected_name)
        all_rows.extend(entry["windows"])
    _require(paths["train"] != paths["development"], "Roles must use separate prepared arrays")
    validate_window_metadata(all_rows, source)
    for label in range(6):
        _require(len({row["record_id"] for row in all_rows if row["class_id"] == label}) == 1,
                 "Train/development acquisition mismatch")
    if "input_provenance" in bundle:
        _validate_input_provenance(bundle["input_provenance"], source, fold, all_rows)
    payload = normalization_path.read_bytes()
    normalization_hash = hashlib.sha256(payload).hexdigest()
    _require(normalization_hash == bundle["normalization_sha256"], "Normalization file SHA256 mismatch")
    if expected_normalization_sha256 is not None:
        _require(normalization_hash == expected_normalization_sha256, "Expected normalization SHA256 mismatch")
    stats = json.loads(payload, object_pairs_hook=_unique_object, parse_constant=_invalid_constant)
    _validate_normalization(stats)
    train_rows = bundle["roles"]["train"]["windows"]
    _require(stats["source_frequency_hz"] == source and stats["fold"] == fold
             and stats["fit_membership_sha256"] == membership_sha256(train_rows)
             and stats["source_array_sha256"] == sorted({row["array_file_sha256"] for row in train_rows})
             and stats["source_raw_sha256"] == sorted({row["raw_file_sha256"] for row in train_rows}),
             "Normalization belongs to another source training membership")
    return {"bundle": bundle, "stats": stats, "paths": paths, "bundle_sha256": bundle_hash,
            "normalization_sha256": normalization_hash, "bundle_path": bundle_path,
            "normalization_path": normalization_path,
            "identity_verification": {"basis": "schema+artifact_sha256+source_membership",
                                      "declared_dataset_id": None, "declared_data_version": None}}


def load_training_bundle(bundle_path, normalization_path, *, expected_source_frequency, expected_fold,
                         expected_training_id, expected_model_type, expected_seed,
                         expected_bundle_sha256=None, expected_normalization_sha256=None):
    """Preflight the requested task before opening its two authorized role arrays."""
    _require(all(value is not None for value in (expected_training_id, expected_model_type, expected_seed)),
             "Complete expected training identity is required")
    checked = preflight_training_bundle(bundle_path, normalization_path,
        expected_source_frequency=expected_source_frequency, expected_fold=expected_fold,
        expected_training_id=expected_training_id, expected_model_type=expected_model_type, expected_seed=expected_seed,
        expected_bundle_sha256=expected_bundle_sha256, expected_normalization_sha256=expected_normalization_sha256)
    bundle, stats, paths = checked["bundle"], checked["stats"], checked["paths"]
    source, fold = bundle["source_frequency_hz"], bundle["fold"]
    bundle_path, normalization_path = checked["bundle_path"], checked["normalization_path"]
    arrays = {}
    for role, count in (("train", 288), ("development", 96)):
        _canonical_regular_file(paths[role])
        arrays[role] = _load_array(paths[role], bundle["roles"][role]["sha256"], count)
    _require(values_sha256(arrays["train"]) == stats["fit_values_sha256"],
             "Normalization fit values do not match source train")
    datasets = [HUSTTrainingDataset(apply_normalization(arrays[role], stats), bundle["roles"][role]["windows"])
                for role in ("train", "development")]
    lineage = {"source_frequency_hz": source, "fold": fold, "bundle_sha256": checked["bundle_sha256"],
               "normalization_sha256": checked["normalization_sha256"],
               "training_membership_sha256": stats["fit_membership_sha256"],
               "input_access": [{"role": "training_bundle", "path": str(bundle_path), "sha256": checked["bundle_sha256"]},
                                {"role": "normalization", "path": str(normalization_path), "sha256": checked["normalization_sha256"]}]
               + [{"role": role, "path": str(paths[role]), "sha256": bundle["roles"][role]["sha256"]}
                  for role in ("train", "development")]}
    if "input_provenance" in bundle:
        lineage["input_provenance"] = bundle["input_provenance"]
    return datasets[0], datasets[1], lineage


def prepare_training_bundle(output_dir, values, rows, source_frequency_hz, fold, *, input_provenance=None):
    """Trusted preparation of only the 384 already selected train/dev windows."""
    _integer(fold, FOLDS, "fold")
    validate_window_metadata(rows, source_frequency_hz)
    values = _values(values, 384)
    _require(len(rows) == 384 and all(row["block_id"] not in FOLDS[fold]["source_holdout"] for row in rows),
             "Preparation must receive only source train/development windows")
    selections = {role: [index for index, row in enumerate(rows) if row["block_id"] in FOLDS[fold][role]]
                  for role in ("train", "development")}
    role_rows = {role: [dict(rows[index]) for index in selected] for role, selected in selections.items()}
    for role, selected_rows in role_rows.items():
        _role_rows(selected_rows, source_frequency_hz, fold, role)
    for label in range(6):
        _require(len({row["record_id"] for row in rows if row["class_id"] == label}) == 1,
                 "Train/development acquisition mismatch")
    if input_provenance is not None:
        _validate_input_provenance(input_provenance, source_frequency_hz, fold, rows)
    stats = fit_normalization(values[selections["train"]], role_rows["train"], source_frequency_hz, fold)
    output = Path(output_dir)
    paths = {"train": output / "source_train.npy", "development": output / "source_development.npy",
             "normalization": output / "normalization.json", "bundle": output / "training_bundle.json"}
    _require(not any(path.exists() for path in paths.values()), "Prepared output already exists")
    output.mkdir(parents=True, exist_ok=True)
    created = []
    try:
        for role in ("train", "development"):
            with paths[role].open("xb") as stream:
                created.append(paths[role])
                np.save(stream, values[selections[role]], allow_pickle=False)
        with paths["normalization"].open("xb") as stream:
            created.append(paths["normalization"])
            stream.write(canonical_bytes(stats) + b"\n")
        bundle = {"schema": TRAINING_SCHEMA, "source_frequency_hz": source_frequency_hz, "fold": fold,
                  "normalization_sha256": sha256(paths["normalization"]),
                  "roles": {role: {"filename": paths[role].name, "sha256": sha256(paths[role]),
                                    "windows": role_rows[role]} for role in ("train", "development")}}
        if input_provenance is not None:
            bundle["input_provenance"] = input_provenance
        with paths["bundle"].open("xb") as stream:
            created.append(paths["bundle"])
            stream.write(canonical_bytes(bundle) + b"\n")
    except Exception:
        for path in created:
            path.unlink(missing_ok=True)
        raise
    return {"bundle_path": paths["bundle"], "normalization_path": paths["normalization"]}


def prepare_from_source_npy(output_dir, array_path, role_rows, source_frequency_hz, fold):
    """Read only authorized train/dev row intervals from the E0 source array.

    The full-array digest is inherited from E0 metadata, not recomputed here.
    Unbuffered reads prevent header parsing from prefetching holdout values.
    Real-data invocation requires the separately authorized source preflight.
    """
    _integer(source_frequency_hz, FREQUENCIES, "source_frequency_hz")
    _integer(fold, FOLDS, "fold")
    validate_window_metadata(role_rows, source_frequency_hz)
    _require(len(role_rows) == 384
             and all(row["block_id"] not in FOLDS[fold]["source_holdout"] for row in role_rows),
             "Source preparation requires only the 384 train/development windows")
    for role in ("train", "development"):
        selected = [row for row in role_rows if row["block_id"] in FOLDS[fold][role]]
        _role_rows(selected, source_frequency_hz, fold, role)
    for label in range(6):
        _require(len({row["record_id"] for row in role_rows if row["class_id"] == label}) == 1,
                 "Train/development acquisition mismatch")
    expected_hashes = {row["array_file_sha256"] for row in role_rows}
    _require(len(expected_hashes) == 1, "Expected one E0 source-array identity")
    expected_name = f"HUST_{source_frequency_hz:02d}Hz_6_data.npy"
    array_path = Path(array_path)
    _require(array_path.name == expected_name, "Source-array filename does not match source frequency")
    array_path = array_path.resolve(strict=True)
    _require(array_path.name == expected_name, "Resolved source-array identity differs")
    indices = [80 * row["class_id"] + row["window_start"] // WINDOW_LENGTH for row in role_rows]
    _require(len(set(indices)) == 384, "Duplicate authorized source-array row")
    row_bytes = WINDOW_LENGTH * 4 * np.dtype("<f8").itemsize
    values = np.empty((384, WINDOW_LENGTH, 4), dtype=np.float64)
    with array_path.open("rb", buffering=0) as stream:
        version = np.lib.format.read_magic(stream)
        _require(version in ((1, 0), (2, 0), (3, 0)), "Unsupported NPY format version")
        if version == (1, 0):
            shape, fortran_order, dtype = np.lib.format.read_array_header_1_0(stream)
        elif version == (2, 0):
            shape, fortran_order, dtype = np.lib.format.read_array_header_2_0(stream)
        else:
            # NumPy's public v1/v2 helpers do not expose v3 UTF-8 decoding.
            shape, fortran_order, dtype = np.lib.format._read_array_header(stream, version)
        _require(shape == (480, WINDOW_LENGTH, 4) and not fortran_order and dtype.str == "<f8",
                 "E0 source array must be C-order little-endian float64 [480,2048,4]")
        data_offset = stream.tell()
        intervals = []
        for output_index, row_index in enumerate(indices):
            offset = data_offset + row_index * row_bytes
            stream.seek(offset)
            payload = stream.read(row_bytes)
            _require(len(payload) == row_bytes, "Truncated authorized source-array row")
            values[output_index] = np.frombuffer(payload, dtype="<f8").reshape(WINDOW_LENGTH, 4)
            intervals.append({"array_row": row_index, "byte_offset": offset, "byte_count": row_bytes})
    source_access = {
        "path": str(array_path), "source_frequency_hz": source_frequency_hz, "fold": fold,
        "array_sha256_expected": next(iter(expected_hashes)),
        "array_sha256_status": "E0_EXPECTED_NOT_REHASHED",
        "header": {"npy_version": list(version), "shape": list(shape), "dtype": dtype.str,
                   "fortran_order": bool(fortran_order), "data_offset": data_offset,
                   "bytes_read": data_offset},
        "authorized_row_indices": indices, "read_intervals": intervals,
        "signal_bytes_read": 384 * row_bytes,
    }
    result = prepare_training_bundle(output_dir, values, role_rows, source_frequency_hz, fold,
                                    input_provenance={"source_access": source_access})
    result["source_access"] = source_access
    return result


class HUSTAnonymousDataset(Dataset):
    def __init__(self, values, rows):
        self.values = values
        self.rows = [dict(row) for row in rows]

    def __len__(self):
        return len(self.rows)

    def __getitem__(self, index):
        value = self.values[index]
        return {"vibration": torch.from_numpy(value[:, :3].T.copy()),
                "acoustic": torch.from_numpy(value[:, 3:].T.copy()), **self.rows[index]}


def _anonymous_rows(rows):
    _require(isinstance(rows, list) and bool(rows), "Anonymous view requires windows")
    seen, record_frequencies = set(), {}
    for row in rows:
        _keys(row, ANONYMOUS_FIELDS, "Anonymous window")
        for key in ("anonymous_record_id", "window_id"):
            _require(isinstance(row[key], str) and re.fullmatch(r"[0-9a-f]{32}", row[key]) is not None,
                     "Anonymous IDs must be opaque UUID hex strings")
        _integer(row["block_id"], range(5), "block_id")
        _integer(row["set_frequency_hz"], FREQUENCIES, "set_frequency_hz")
        _require(row["window_id"] not in seen, "Duplicate anonymous window")
        seen.add(row["window_id"])
        record = row["anonymous_record_id"]
        _require(record_frequencies.setdefault(record, row["set_frequency_hz"]) == row["set_frequency_hz"],
                 "Anonymous acquisition spans frequencies")


def prepare_anonymous_view(output_dir, values, rows):
    """Trusted one-time randomization. Reuse this frozen view for all evaluations."""
    validate_window_metadata(rows)
    values = _values(values, len(rows))
    records = {record_id: uuid.uuid4().hex for record_id in dict.fromkeys(row["record_id"] for row in rows)}
    order = list(range(len(rows)))
    secrets.SystemRandom().shuffle(order)
    anonymous, labels, source_windows = [], [], {}
    for index in order:
        row = rows[index]
        entry = {"anonymous_record_id": records[row["record_id"]], "window_id": uuid.uuid4().hex,
                 "block_id": row["block_id"], "set_frequency_hz": row["set_frequency_hz"]}
        anonymous.append(entry)
        labels.append({**entry, "class_id": row["class_id"]})
        source_windows[entry["window_id"]] = dict(row)
    output = Path(output_dir)
    paths = {key: output / (uuid.uuid4().hex + suffix)
             for key, suffix in (("signals", ".npy"), ("view", ".json"), ("labels", ".json"))}
    output.mkdir(parents=True, exist_ok=True)
    created = []
    try:
        with paths["signals"].open("xb") as stream:
            created.append(paths["signals"])
            np.save(stream, values[order], allow_pickle=False)
        view = {"schema": ANONYMOUS_SCHEMA, "filename": paths["signals"].name,
                "sha256": sha256(paths["signals"]), "windows": anonymous}
        with paths["view"].open("xb") as stream:
            created.append(paths["view"])
            stream.write(canonical_bytes(view) + b"\n")
        with paths["labels"].open("xb") as stream:
            created.append(paths["labels"])
            stream.write(canonical_bytes({"schema": SCORE_SCHEMA, "windows": labels,
                                          "source_windows": source_windows}) + b"\n")
    except Exception:
        for path in created:
            path.unlink(missing_ok=True)
        raise
    return {"view_path": paths["view"], "label_mapping_path": paths["labels"]}


def load_anonymous_view(view_path, normalization_path):
    """Read only opaque signal metadata, signals and frozen source statistics."""
    view_path, normalization_path = Path(view_path), Path(normalization_path)
    view = read_json(view_path)
    _keys(view, {"schema", "filename", "sha256", "windows"}, "Anonymous view")
    _require(view["schema"] == ANONYMOUS_SCHEMA, "Invalid anonymous view schema")
    _anonymous_rows(view["windows"])
    _digest(view["sha256"])
    _require(isinstance(view["filename"], str)
             and re.fullmatch(r"[0-9a-f]{32}\.npy", view["filename"]) is not None,
             "Anonymous signal filename must be opaque")
    path = _relative_file(view_path.parent, view["filename"])
    stats = read_json(normalization_path)
    _validate_normalization(stats)
    values = _load_array(path, view["sha256"], len(view["windows"]))
    dataset = HUSTAnonymousDataset(apply_normalization(values, stats), view["windows"])
    lineage = {"view_sha256": sha256(view_path), "array_sha256": view["sha256"],
               "normalization_sha256": sha256(normalization_path),
               "input_access": [{"role": "anonymous_view", "path": str(view_path.resolve()), "sha256": sha256(view_path)},
                                {"role": "anonymous_signals", "path": str(path), "sha256": view["sha256"]},
                                {"role": "normalization", "path": str(normalization_path.resolve()), "sha256": sha256(normalization_path)}]}
    return dataset, lineage
