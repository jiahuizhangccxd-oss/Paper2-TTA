"""Generate untransformed, fixed-length SCARA E1 windows from audited TDMS files."""

import argparse
import csv
import hashlib
import io
import itertools
import json
import platform
import re
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import nptdms
import numpy as np

from src.S01_Package import scara_e1_quality


REPO = Path(__file__).resolve().parents[2]
EXPERIMENT = REPO / "paper/experiments/S02_SCARA_E1"
PROTOCOL = EXPERIMENT / "E1_protocol_v0.2.md"
PROTOCOL_COMMIT = "e5b5a5c38ec31222ff59c936d9efa3ef5e3afa96"
ROLES = {
    "source_train": {"batch_ids": [1], "loads_kg": [0]},
    "development": {"batch_ids": [2], "loads_kg": [0]},
    "target": {"batch_ids": [3, 4], "loads_kg": [0, 3, 6, 9]},
}
LABELS = {"Stuck2": 0, "Stuck1": 1, "Norm": 2, "Ball": 3}
MODALITIES = {
    "vib": {"group": "1600Hz_vib", "channels": ["x_axis", "y_axis", "z_axis"], "expected_samples": 30541},
    "elec": {"group": "1600Hz_elc", "channels": [f"{c}_channel_data" for c in ("SF", "CF", "UF", "VF", "WF", "dCF")],
             "expected_samples": 51200},
}
AUDIT_FILES = ("01_source_inventory.csv", "02_recording_manifest.csv", "03_channel_manifest.csv", "SHA256SUMS.txt")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def file_sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def git(*arguments):
    return subprocess.run(["git", "--no-optional-locks", "-C", str(REPO), *arguments],
                          check=True, capture_output=True).stdout


def load_config(path):
    contents = path.read_bytes()
    config = json.loads(contents)
    approved = {
        "protocol_version": "v0.2", "protocol_commit": PROTOCOL_COMMIT, "author_decision": "D-SCARA-E1-001",
        "audit_run_id": "20261110T123312+0800", "split_version": "SCARA-E1-v0.2-A",
        "speed_rpm": 4000, "splits": ROLES, "sampling_rate_hz": 1600,
        "window_length": 1024, "stride": 1024, "modalities": MODALITIES,
        "label_mapping": LABELS, "normalization_fit_source": "NONE", "seeds": [0, 1, 2, 3, 4],
    }
    for field, expected in approved.items():
        require(config.get(field) == expected, f"Configuration differs from approved E1 for {field}.")
    for field in ("data_version", "preprocessing_version"):
        require(isinstance(config.get(field), str) and bool(config[field]), f"Missing {field}.")
    require(config.get("normalization_plan", {}).get("status") == "PLAN_ONLY", "Expected a plan-only normalization configuration.")
    quality = config["quality"]
    require(quality["extreme_iqr_multiplier"] > 0 and isinstance(quality["repeat_min_samples"], int)
            and 1 <= quality["repeat_min_samples"] <= config["window_length"], "Invalid quality settings.")
    return config, sha256_bytes(contents)


def code_provenance(config_path, config_hash, check_only):
    head = git("rev-parse", "HEAD").decode("ascii").strip()
    git("merge-base", "--is-ancestor", PROTOCOL_COMMIT, head)
    protocol_rel = PROTOCOL.relative_to(REPO).as_posix()
    protocol_blob = git("show", f"{PROTOCOL_COMMIT}:{protocol_rel}")
    require(PROTOCOL.read_bytes() == protocol_blob, "The working protocol differs from its approved commit.")
    paths = (Path(__file__).resolve(), Path(scara_e1_quality.__file__).resolve(), config_path)
    hashes = {}
    for path in paths:
        relative = path.relative_to(REPO).as_posix()
        contents = path.read_bytes()
        if not check_only:
            require(contents == git("show", f"{head}:{relative}"), f"Working bytes differ from HEAD: {relative}")
        hashes[relative] = sha256_bytes(contents)
    require(hashes[config_path.relative_to(REPO).as_posix()] == config_hash, "Configuration changed during the run.")
    return head, hashes, sha256_bytes(protocol_blob)


def csv_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def select_records(audit_dir, raw_root, config):
    source_rows = csv_rows(audit_dir / AUDIT_FILES[0])
    sources = {row["source_id"]: row for row in source_rows}
    require(len(sources) == len(source_rows) == 256, "The audited source inventory is incomplete or has duplicate IDs.")
    history = {}
    for line in (audit_dir / AUDIT_FILES[3]).read_text(encoding="utf-8-sig").splitlines():
        checksum, path = line.split("  ", 1)
        require(path not in history, "Duplicate path in historical SHA256 list.")
        history[path] = checksum
    records = {}
    for row in csv_rows(audit_dir / AUDIT_FILES[1]):
        if int(row["speed_rpm"]) != config["speed_rpm"]:
            continue
        batch, load = int(row["batch_id"]), int(row["load_kg"])
        split = next((role for role, rule in ROLES.items() if batch in rule["batch_ids"] and load in rule["loads_kg"]), None)
        if split is None:
            continue
        record_id = row["record_id"]
        require(record_id not in records, f"Repeated audited record: {record_id}")
        source = sources[row["source_id"]]
        checksum = source["SHA256"]
        require(re.fullmatch(r"[0-9a-f]{64}", checksum) and row["source_id"] == f"sha256:{checksum}"
                and history.get(source["absolute_path"]) == checksum and source["read_status"] == "OK",
                f"Source checksum or read status disagrees with the audit: {record_id}")
        path = (raw_root / source["relative_path"]).resolve(strict=True)
        require(path.is_file() and path.is_relative_to(raw_root) and path.suffix.lower() == ".tdms"
                and path.name == source["filename"], f"Invalid audited TDMS location: {record_id}")
        require(row["sample_level_sync"] == "UNVERIFIED", f"Unexpected sync status: {record_id}")
        records[record_id] = {
            "record_id": record_id, "source_id": row["source_id"], "source_file": str(path),
            "source_relative_path": source["relative_path"], "source_file_sha256": checksum,
            "source_file_size": int(source["file_size"]), "split_id": split, "batch_id": batch,
            "load_kg": load, "speed_rpm": int(row["speed_rpm"]), "screw_id": row["screw_id"],
            "fault_code": row["fault_code"], "fault_class": LABELS[row["fault_code"]],
            "acquisition_id": row["acquisition_id"], "session_id": row["session_id"],
            "sample_level_sync": row["sample_level_sync"], "split_version": config["split_version"],
        }
    validate_splits(records)
    return dict(sorted(records.items(), key=lambda item: (
        tuple(ROLES).index(item[1]["split_id"]), item[1]["batch_id"], item[1]["load_kg"],
        item[1]["fault_class"], item[0],
    )))


def validate_splits(records):
    rows = list(records.values())
    require(len(rows) == 40, f"Expected 40 approved records, got {len(rows)}.")
    for field in ("source_file", "source_file_sha256"):
        require(len({row[field] for row in rows}) == 40, f"Repeated source {field}.")
    groups = []
    all_batch_screws = []
    for role, expected_size in zip(ROLES, ((4, 3), (4, 3), (32, 6))):
        members = [row for row in rows if row["split_id"] == role]
        rule = ROLES[role]
        expected_cells = set(itertools.product(rule["batch_ids"], rule["loads_kg"], LABELS.values()))
        cells = Counter((row["batch_id"], row["load_kg"], row["fault_class"]) for row in members)
        require(set(cells) == expected_cells and set(cells.values()) == {1}, f"Incomplete or duplicate condition coverage: {role}")
        screws = {row["screw_id"] for row in members}
        require((len(members), len(screws)) == expected_size and "UNKNOWN" not in screws and "" not in screws,
                f"Incorrect record or screw count: {role}")
        groups.append(screws)
        for batch in rule["batch_ids"]:
            batch_rows = [row for row in members if row["batch_id"] == batch]
            screw_for_class = {label: {row["screw_id"] for row in batch_rows if row["fault_class"] == label}
                               for label in LABELS.values()}
            require(all(len(value) == 1 for value in screw_for_class.values())
                    and screw_for_class[LABELS["Norm"]] == screw_for_class[LABELS["Ball"]]
                    and len(set.union(*screw_for_class.values())) == 3,
                    f"Class coverage or normal/Ball screw grouping is invalid in batch {batch}.")
            all_batch_screws.append(set.union(*screw_for_class.values()))
    require(all(left.isdisjoint(right) for left, right in itertools.combinations(groups, 2)), "Screw identity crosses roles.")
    require(all(left.isdisjoint(right) for left, right in itertools.combinations(all_batch_screws, 2)), "Screw identity crosses batches.")


def read_signals(records, audit_dir):
    channel_rows = csv_rows(audit_dir / AUDIT_FILES[2])
    channel_manifest = {(row["record_id"], row["group_name"], row["channel_name"]): row for row in channel_rows}
    require(len(channel_manifest) == len(channel_rows), "Duplicate channel identity in the historical audit.")
    signals = {}
    for record_id, record in records.items():
        blob = Path(record["source_file"]).read_bytes()
        require(len(blob) == record["source_file_size"] and sha256_bytes(blob) == record["source_file_sha256"],
                f"Raw TDMS size or checksum changed: {record_id}")
        with nptdms.TdmsFile.open(io.BytesIO(blob)) as tdms:
            for modality, specification in MODALITIES.items():
                group = specification["group"]
                columns = []
                for name in specification["channels"]:
                    audited = channel_manifest[(record_id, group, name)]
                    require(audited["sampling_rate"] == "1600" and audited["sampling_rate_basis"] == "GROUP_NAME_AND_ACQUISITION_DOC"
                            and audited["main_e1_candidate"] == "YES", f"Unverified E1 channel: {record_id}/{group}/{name}")
                    raw = tdms[group][name].read_data(scaled=False)
                    require(isinstance(raw, np.ndarray) and raw.dtype == np.dtype("float64")
                            and raw.shape == (specification["expected_samples"],) and len(raw) == int(audited["n_samples"]),
                            f"Unexpected raw channel shape or dtype: {record_id}/{group}/{name}")
                    columns.append(raw)
                signals[record_id, modality] = np.column_stack(columns)
    return signals


def plan_windows(records, signals, config, config_hash, head, data_out):
    rows, coverage = [], []
    array_rows = Counter()
    window_length, stride = config["window_length"], config["stride"]
    for record_id, record in records.items():
        for modality, specification in MODALITIES.items():
            signal = signals[record_id, modality]
            actual = len(signal)
            starts = range(0, actual - window_length + 1, stride)
            count = len(starts)
            tail = actual - (starts[-1] + window_length) if count else actual
            nonfinite_tail = int(np.count_nonzero(~np.isfinite(signal[actual - tail:])))
            coverage.append({"record_id": record_id, "split_id": record["split_id"], "batch_id": record["batch_id"],
                             "load_kg": record["load_kg"], "fault_class": record["fault_class"], "modality": modality,
                             "samples": actual, "complete_windows": count, "unused_tail_samples": tail,
                             "nonfinite_unused_tail_values": nonfinite_tail})
            key = record["split_id"], modality
            data_file = data_out / f"{key[0]}_{modality}.npy"
            for start in starts:
                rows.append({
                    "window_id": f"{record_id}:{modality}:{start}", "record_id": record_id,
                    "source_file_sha256": record["source_file_sha256"], "modality": modality,
                    "channel_names": specification["channels"], "start_sample": start,
                    "end_sample_exclusive": start + window_length, "sampling_rate": config["sampling_rate_hz"],
                    "window_length": window_length, "stride": stride, "preprocessing_version": config["preprocessing_version"],
                    "normalization_fit_source": config["normalization_fit_source"], "label": record["fault_class"],
                    "fault_class": record["fault_class"],
                    "screw_id": record["screw_id"], "batch_id": record["batch_id"], "load_kg": record["load_kg"],
                    "speed_rpm": record["speed_rpm"], "split_id": record["split_id"], "pairing_id": "",
                    "generation_code_commit": head, "config_sha256": config_hash,
                    "data_version": config["data_version"], "split_version": config["split_version"],
                    "data_file": str(data_file), "array_row": array_rows[key],
                    "sampling_rate_basis": "GROUP_NAME_AND_ACQUISITION_DOC", "sample_level_sync": "UNVERIFIED",
                })
                array_rows[key] += 1
    return rows, coverage


def batch_coverage(records, coverage):
    result = []
    for batch in (1, 2, 3, 4):
        rows = [row for row in records.values() if row["batch_id"] == batch]
        points = [row for row in coverage if row["batch_id"] == batch]
        result.append({"batch_id": batch, "split_id": rows[0]["split_id"], "records": len(rows),
                       "physical_screws": len({row["screw_id"] for row in rows}),
                       "loads_kg": sorted({row["load_kg"] for row in rows}),
                       "windows_by_modality": {mode: sum(row["complete_windows"] for row in points if row["modality"] == mode)
                                               for mode in MODALITIES}})
    return result


def write_csv(path, rows):
    with path.open("x", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def write_json(path, contents):
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(contents, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")


def validate_paths(args, config):
    require(args.config.is_relative_to(REPO), "Use the repository configuration file.")
    require(args.audit_dir.name == config["audit_run_id"], "Audit directory and configured input version differ.")
    require(not args.data_out.is_relative_to(REPO) and not args.data_out.is_relative_to(args.raw_root)
            and not args.raw_root.is_relative_to(args.data_out), "Data output must be outside the repository and raw-data tree.")
    private = (EXPERIMENT / "provenance_private").resolve()
    require(args.metadata_out != private and args.metadata_out.is_relative_to(private),
            "Metadata output must be a new run directory under the repository's provenance_private directory.")
    require(not args.metadata_out.is_relative_to(args.raw_root), "Metadata cannot overlap the raw-data tree.")
    require(not args.data_out.exists() and not args.metadata_out.exists(), "Output directories already exist. Choose fresh run directories.")


def write_outputs(args, records, signals, windows, quality, execution):
    args.metadata_out.mkdir(parents=True, exist_ok=False)
    output_paths = []
    if execution["status"] == "GENERATED_PENDING_ACCEPTANCE":
        args.data_out.mkdir(parents=True, exist_ok=False)
        by_array = defaultdict(list)
        for window in windows:
            by_array[window["data_file"]].append(window)
        require(len(by_array) == 6, "Expected one array per role and modality.")
        for file, rows in by_array.items():
            array = np.stack([signals[row["record_id"], row["modality"]][row["start_sample"]:row["end_sample_exclusive"]]
                              for row in rows])
            path = Path(file)
            with path.open("xb") as stream:
                np.save(stream, array, allow_pickle=False)
            output_paths.append(path)
        window_manifest = args.metadata_out / "window_manifest.csv"
        write_csv(window_manifest, [{**row, "channel_names": json.dumps(row["channel_names"])} for row in windows])
        output_paths.append(window_manifest)
    source_manifest = args.metadata_out / "source_manifest.csv"
    quality_report = args.metadata_out / "quality_report.json"
    execution_log = args.metadata_out / "execution_log.json"
    write_csv(source_manifest, list(records.values()))
    write_json(quality_report, quality)
    output_paths.extend((source_manifest, quality_report, execution_log))
    execution["outputs"] = [str(path) for path in output_paths]
    execution["finished_at"] = datetime.now(timezone.utc).isoformat()
    write_json(execution_log, execution)
    entries = [(file_sha256(path), path) for path in output_paths]
    with (args.metadata_out / "SHA256SUMS.txt").open("x", encoding="utf-8", newline="\n") as stream:
        for checksum, path in entries:
            stream.write(f"{checksum}  {path.as_posix()}\n")


def generate(args):
    started = datetime.now(timezone.utc).isoformat()
    config, config_hash = load_config(args.config)
    validate_paths(args, config)
    head, code_hashes, protocol_hash = code_provenance(args.config, config_hash, args.check_only)
    audit_hashes = {name: file_sha256(args.audit_dir / name) for name in AUDIT_FILES}
    records = select_records(args.audit_dir, args.raw_root, config)
    signals = read_signals(records, args.audit_dir)
    windows, coverage = plan_windows(records, signals, config, config_hash, head, args.data_out)
    qc = scara_e1_quality.audit_windows(
        records, signals, windows,
        extreme_iqr_multiplier=config["quality"]["extreme_iqr_multiplier"],
        repeat_min_samples=config["quality"]["repeat_min_samples"],
    )
    for row in coverage:
        if row["nonfinite_unused_tail_values"]:
            qc["hard_errors"].append({"kind": "nonfinite_unused_tail", **row,
                                      "source_file": records[row["record_id"]]["source_file"]})
            qc["status"] = "FAIL"
    quality = {**qc, "record_and_modality_coverage": coverage, "batch_coverage": batch_coverage(records, coverage),
               "sampling_rate_hz": config["sampling_rate_hz"], "sample_level_sync": "UNVERIFIED"}
    failed = qc["status"] == "FAIL" or bool(qc["hard_errors"])
    summary = {"status": qc["status"], "records": len(records), "windows_planned": len(windows),
               "batch_coverage": quality["batch_coverage"], "review_flags": len(qc["review_flags"]),
               "hard_error_count": len(qc["hard_errors"]), "check_only": args.check_only}
    if args.check_only:
        print(json.dumps(summary, ensure_ascii=False, indent=2, allow_nan=False))
        return int(failed)
    require(code_provenance(args.config, config_hash, False) == (head, code_hashes, protocol_hash),
            "Code, configuration, or HEAD changed during validation.")
    require(all(file_sha256(args.audit_dir / name) == value for name, value in audit_hashes.items()),
            "Audit inputs changed during validation.")
    execution = {
        "status": "QC_FAILED_NO_DATA_WRITTEN" if failed else "GENERATED_PENDING_ACCEPTANCE",
        "run_id": args.metadata_out.name,
        "started_at": started, "argv": sys.orig_argv, "working_directory": str(Path.cwd()),
        "runtime": {"platform": platform.platform(), "python": sys.version, "executable": sys.executable,
                    "numpy": np.__version__, "nptdms": nptdms.__version__},
        "generation_code_commit": head, "code_and_config_sha256": code_hashes, "config_sha256": config_hash,
        "protocol_commit": PROTOCOL_COMMIT, "protocol_sha256": protocol_hash,
        "data_version": config["data_version"], "split_version": config["split_version"],
        "audit_run_id": config["audit_run_id"], "audit_dir": str(args.audit_dir), "audit_sha256": audit_hashes,
        "seeds_frozen": config["seeds"], "seeds_used": [], "normalization_plan": config["normalization_plan"],
        "normalization_fit_source": "NONE", "quality_status": qc["status"],
        "source_records": len(records), "windows_planned": len(windows), "windows_written": 0 if failed else len(windows),
    }
    write_outputs(args, records, signals, windows, quality, execution)
    print(json.dumps({**summary, "data_out": None if failed else str(args.data_out), "metadata_out": str(args.metadata_out)},
                     ensure_ascii=False, indent=2, allow_nan=False))
    return int(failed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--raw-root", type=Path, required=True)
    parser.add_argument("--audit-dir", type=Path, required=True)
    parser.add_argument("--data-out", type=Path, required=True)
    parser.add_argument("--metadata-out", type=Path, required=True)
    parser.add_argument("--check-only", action="store_true", help="Validate raw inputs and windows in memory.")
    args = parser.parse_args()
    try:
        for field in ("config", "raw_root", "audit_dir", "data_out", "metadata_out"):
            setattr(args, field, getattr(args, field).resolve(strict=field in ("config", "raw_root", "audit_dir")))
        return generate(args)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        print(f"SCARA E1 generation failed: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
