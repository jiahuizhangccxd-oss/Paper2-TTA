"""Frozen, label-free HUST prediction after the complete training registry is sealed."""

import hashlib
import io
import json
import math
import os
from collections import Counter, defaultdict
from contextlib import contextmanager
from fractions import Fraction
from pathlib import Path


FREQUENCIES = (5, 10, 20, 30)
MODEL_TYPES = ("VIB", "ACOUSTIC", "VA")
PREDICTION_FIELDS = frozenset((
    "training_id", "evaluation_id", "anonymous_record_id", "block_id", "window_id",
    "predicted_label", "logits", "checkpoint_sha256", "normalization_sha256",
))
# An acceleration only: final freezing always rescans and hashes the whole file.
# A changed file-stat token invalidates the cache, including another process's append.
_APPEND_STATE = {}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def file_sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for part in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(part)
    return digest.hexdigest()


def training_id(source_frequency, fold, model_type, seed):
    require(type(source_frequency) is int and source_frequency in FREQUENCIES
            and type(fold) is int and fold in range(1, 6)
            and model_type in MODEL_TYPES and type(seed) is int and seed in range(5),
            "Invalid training identity")
    return f"HUST-E1-S{source_frequency:02d}-F{fold:02d}-{model_type}-SEED{seed:02d}"


def expected_training_tasks():
    return [dict(training_id=training_id(source, fold, model, seed), source_frequency=source,
                 fold=fold, model_type=model, seed=seed)
            for source in FREQUENCIES for fold in range(1, 6)
            for seed in range(5) for model in MODEL_TYPES]


def expected_evaluation_tasks():
    """List 1,200 identities, unique by (training_id, evaluation_id).

    Each training task has its source holdout followed by the other frequencies
    in ascending order. Local evaluation IDs retain their prediction-file format.
    This function performs no filesystem or signal access.
    """
    evaluations = []
    for task in expected_training_tasks():
        evaluations.append({**task, "evaluation_id": "SOURCE-HOLDOUT"})
        evaluations.extend({**task, "evaluation_id": f"TARGET-T{frequency:02d}",
                            "target_frequency": frequency}
                           for frequency in FREQUENCIES if frequency != task["source_frequency"])
    return evaluations


def evaluation_frequency(task, evaluation_id):
    if evaluation_id == "SOURCE-HOLDOUT":
        return task["source_frequency"]
    options = {f"TARGET-T{frequency:02d}": frequency for frequency in FREQUENCIES
               if frequency != task["source_frequency"]}
    require(evaluation_id in options, "Evaluation identity differs from the frozen task")
    return options[evaluation_id]


def _relative_file(root, entry):
    require(isinstance(entry, dict) and set(entry) == {"path", "sha256"}, "Invalid registry file entry")
    relative = Path(entry["path"])
    require(not relative.is_absolute() and ".." not in relative.parts, "Registry paths must stay inside the run")
    path = root / relative
    require(path.is_file() and not path.is_symlink() and path.resolve() == path,
            "Registry artifact is missing or redirected")
    require(isinstance(entry["sha256"], str) and len(entry["sha256"]) == 64
            and all(c in "0123456789abcdef" for c in entry["sha256"]), "Invalid artifact SHA256")
    return path


def _registry_tasks(registry, root):
    require(registry.get("schema") == "HUST-E1-training-registry-v1" and registry.get("status") == "FROZEN",
            "The full training registry must be frozen before prediction")
    tasks = registry.get("tasks")
    require(isinstance(tasks, list), "Training registry has no task list")
    expected = {task["training_id"]: task for task in expected_training_tasks()}
    actual = {task.get("training_id"): task for task in tasks}
    require(len(tasks) == len(actual) == len(expected) and set(actual) == set(expected),
            "The training registry must contain every task exactly once")
    normalizations, configurations = {}, set()
    for name, task in actual.items():
        require(all(task.get(key) == value for key, value in expected[name].items()),
                "Registry task identity is inconsistent")
        for kind in ("best", "last", "normalization"):
            _relative_file(root, task[kind])
        require(isinstance(task.get("config_sha256"), str) and len(task["config_sha256"]) == 64
                and all(c in "0123456789abcdef" for c in task["config_sha256"]),
                "Registry configuration identity is missing")
        configurations.add(task["config_sha256"])
        key = task["source_frequency"], task["fold"]
        digest = task["normalization"]["sha256"]
        require(normalizations.setdefault(key, digest) == digest,
                "Models and seeds must reuse the same source/fold normalization")
    require(len(configurations) == 1, "All training tasks must use the same frozen configuration")
    return actual


def _resume_metadata(checkpoint, task):
    """Check a complete epoch boundary without requiring task termination."""
    import torch

    required = {"completed_epoch", "total_update_count", "random_seed", "best_metric", "best_metric_fraction",
                "best_development", "rng_state", "epoch_order_sha256", "source_data_manifest_sha256",
                "mbgm_commit", "mbgm_execution_sha256"}
    require(required <= set(checkpoint), "Checkpoint resume metadata is incomplete")
    require(type(checkpoint["completed_epoch"]) is int and checkpoint["completed_epoch"] == checkpoint["epoch"]
            and type(checkpoint["total_update_count"]) is int
            and checkpoint["total_update_count"] == checkpoint["optimizer_updates"]
            and type(checkpoint["random_seed"]) is int and checkpoint["random_seed"] == task["seed"],
            "Checkpoint resume progress or seed differs")
    require(checkpoint["stale_epochs"] == checkpoint["epoch"] - checkpoint["best_epoch"],
            "Checkpoint stale count differs from the last improving epoch")
    fraction = checkpoint["best_metric_fraction"]
    require(isinstance(fraction, list) and len(fraction) == 2
            and all(type(value) is int for value in fraction) and fraction[1] > 0
            and 0 <= fraction[0] <= fraction[1], "Invalid best metric fraction")
    best_metric = Fraction(*fraction)
    require(type(checkpoint["best_metric"]) is float and math.isfinite(checkpoint["best_metric"])
            and checkpoint["best_metric"] == float(best_metric), "Best metric and exact fraction differ")
    best = checkpoint["best_development"]
    require(isinstance(best, dict) and best.get("totals") == [16] * 6
            and isinstance(best.get("correct"), list) and len(best["correct"]) == 6
            and all(type(value) is int and 0 <= value <= 16 for value in best["correct"])
            and best_metric == Fraction(sum(best["correct"]), 96), "Invalid best development metric")
    current_metric = Fraction(sum(checkpoint["development"]["correct"]), 96)
    require(current_metric <= best_metric
            and (checkpoint["stale_epochs"] != 0 or current_metric == best_metric),
            "Current development result differs from selection state")
    lineage, provenance = checkpoint["lineage"], checkpoint["model_provenance"]
    digest = checkpoint["source_data_manifest_sha256"]
    require(isinstance(digest, str) and len(digest) == 64 and all(c in "0123456789abcdef" for c in digest)
            and digest == lineage.get("bundle_sha256"), "Checkpoint source data manifest differs")
    require(checkpoint["mbgm_commit"] == provenance.get("mbgm_commit")
            and isinstance(checkpoint["mbgm_commit"], str) and bool(checkpoint["mbgm_commit"])
            and checkpoint["mbgm_execution_sha256"] == provenance.get("mbgm_dependency_sha256")
            and isinstance(checkpoint["mbgm_execution_sha256"], dict) and checkpoint["mbgm_execution_sha256"],
            "Checkpoint MBGM execution aliases differ")
    order_digest = checkpoint["epoch_order_sha256"]
    require(isinstance(order_digest, str) and len(order_digest) == 64
            and all(c in "0123456789abcdef" for c in order_digest), "Missing deterministic epoch order identity")
    rng = checkpoint["rng_state"]
    require(isinstance(rng, dict) and set(rng) == {"python", "numpy", "torch_cpu", "torch_cuda"},
            "Incomplete checkpoint RNG state")
    python = rng["python"]
    require(isinstance(python, tuple) and len(python) == 3 and python[0] == 3
            and isinstance(python[1], tuple) and len(python[1]) == 625
            and all(type(value) is int for value in python[1])
            and 0 <= python[1][-1] <= 624
            and (python[2] is None or isinstance(python[2], float) and math.isfinite(python[2])),
            "Invalid Python RNG state")
    numpy = rng["numpy"]
    require(isinstance(numpy, list) and len(numpy) == 5 and numpy[0] == "MT19937"
            and isinstance(numpy[1], list) and len(numpy[1]) == 624
            and all(type(value) is int and 0 <= value < 2 ** 32 for value in numpy[1])
            and type(numpy[2]) is int and 0 <= numpy[2] <= 624
            and type(numpy[3]) is int and numpy[3] in (0, 1)
            and isinstance(numpy[4], (int, float)) and math.isfinite(numpy[4]), "Invalid NumPy RNG state")
    cpu = rng["torch_cpu"]
    require(isinstance(cpu, torch.Tensor) and cpu.device.type == "cpu" and cpu.dtype == torch.uint8
            and cpu.ndim == 1 and cpu.numel() == torch.get_rng_state().numel(), "Invalid CPU Torch RNG state")
    require(isinstance(rng["torch_cuda"], list)
            and all(isinstance(value, torch.Tensor) and value.device.type == "cpu"
                    and value.dtype == torch.uint8 and value.ndim == 1 and value.numel() > 0
                    for value in rng["torch_cuda"]), "Invalid CUDA Torch RNG states")


def _checkpoint(path, task, kind, *, require_completed=False):
    import torch

    require(kind in ("best", "last"), "Unknown checkpoint role")
    contents = path.read_bytes()
    require(hashlib.sha256(contents).hexdigest() == task[kind]["sha256"], "Checkpoint SHA256 differs")
    checkpoint = torch.load(io.BytesIO(contents), map_location="cpu", weights_only=True)
    require(isinstance(checkpoint, dict) and checkpoint.get("schema") == "HUST-E1-checkpoint-v1",
            "Checkpoint must be a HUST state dictionary bundle")
    for key in ("training_id", "source_frequency", "fold", "model_type", "seed", "config_sha256"):
        require(checkpoint.get(key) == task[key], "Checkpoint metadata differs from its frozen registry")
    require(checkpoint.get("normalization_sha256") == task["normalization"]["sha256"],
            "Checkpoint uses another normalization")
    require(type(checkpoint.get("epoch")) is int and 1 <= checkpoint["epoch"] <= 100
            and type(checkpoint.get("optimizer_updates")) is int
            and checkpoint["optimizer_updates"] == checkpoint["epoch"] * 18,
            "Checkpoint training progress is incomplete")
    require(all(key in checkpoint for key in ("model_state_dict", "optimizer_state_dict", "lineage",
                                              "model_provenance", "git_commit", "code_sha256", "environment",
                                              "best_epoch", "stale_epochs", "development")),
            "Checkpoint provenance or state is incomplete")
    require(isinstance(checkpoint["model_state_dict"], dict) and checkpoint["model_state_dict"], "Empty model state")
    def finite_tensors(value):
        if isinstance(value, torch.Tensor):
            return bool(torch.isfinite(value).all().item())
        if isinstance(value, dict):
            return all(finite_tensors(item) for item in value.values())
        if isinstance(value, (list, tuple)):
            return all(finite_tensors(item) for item in value)
        return not isinstance(value, float) or math.isfinite(value)
    require(finite_tensors(checkpoint["model_state_dict"])
            and finite_tensors(checkpoint["optimizer_state_dict"]), "Nonfinite checkpoint state")
    optimizer = checkpoint["optimizer_state_dict"]
    require(isinstance(optimizer, dict) and set(optimizer) == {"state", "param_groups"}
            and isinstance(optimizer["state"], dict) and optimizer["state"]
            and isinstance(optimizer["param_groups"], list) and optimizer["param_groups"], "Incomplete SGD state")
    for group in optimizer["param_groups"]:
        expected = {"lr": .001, "momentum": .9, "weight_decay": .0001, "dampening": 0,
                    "nesterov": False, "maximize": False, "foreach": None, "differentiable": False, "fused": None}
        require(all(group.get(key) == value for key, value in expected.items()), "Checkpoint SGD settings differ")
    require(isinstance(checkpoint["model_provenance"], dict)
            and checkpoint["model_provenance"].get("model_type") == task["model_type"], "Wrong model provenance")
    lineage = checkpoint["lineage"]
    require(isinstance(lineage, dict) and lineage.get("source_frequency_hz") == task["source_frequency"]
            and lineage.get("fold") == task["fold"]
            and lineage.get("normalization_sha256") == task["normalization"]["sha256"], "Wrong training lineage")
    dev = checkpoint["development"]
    require(isinstance(dev, dict) and dev.get("totals") == [16] * 6
            and isinstance(dev.get("correct"), list) and len(dev["correct"]) == 6
            and all(type(n) is int and 0 <= n <= 16 for n in dev["correct"]), "Invalid development counts")
    require(type(checkpoint["best_epoch"]) is int and 1 <= checkpoint["best_epoch"] <= checkpoint["epoch"]
            and type(checkpoint["stale_epochs"]) is int and checkpoint["stale_epochs"] >= 0,
            "Invalid selection progress")
    _resume_metadata(checkpoint, task)
    if kind == "best":
        require(checkpoint["best_epoch"] == checkpoint["epoch"] and checkpoint["stale_epochs"] == 0,
                "Best checkpoint does not represent an improving epoch")
    elif require_completed:
        require(checkpoint["epoch"] >= 20 and (checkpoint["epoch"] == 100 or checkpoint["stale_epochs"] >= 20),
                "Last checkpoint does not represent a completed training task")
    return checkpoint


def _execution_provenance(provenance):
    return {key: value for key, value in provenance.items() if key != "mbgm_root"}


def _verify_registry_artifacts(tasks, root):
    verified_norms, model_identities = set(), {}
    code_identity = None
    for task in tasks.values():
        best = _checkpoint(_relative_file(root, task["best"]), task, "best")
        last = _checkpoint(_relative_file(root, task["last"]), task, "last", require_completed=True)
        require(best["epoch"] <= last["epoch"] and best["epoch"] == last["best_epoch"],
                "Best and last checkpoint selection metadata differ")
        require(best["best_metric_fraction"] == last["best_metric_fraction"]
                and best["best_development"] == last["best_development"],
                "Best and last checkpoint best-selection state differs")
        for key in ("lineage", "git_commit", "code_sha256", "environment"):
            require(best[key] == last[key], "Best and last training provenance differ")
        provenance = _execution_provenance(best["model_provenance"])
        require(provenance == _execution_provenance(last["model_provenance"]), "Best and last model sources differ")
        model = task["model_type"]
        require(model_identities.setdefault(model, provenance) == provenance, "Model dependency provenance changed across tasks")
        identity = {"git_commit": best["git_commit"], "code_sha256": best["code_sha256"],
                    "mbgm_commit": provenance.get("mbgm_commit"),
                    "mbgm_dependency_sha256": provenance.get("mbgm_dependency_sha256")}
        require(isinstance(identity["git_commit"], str) and identity["git_commit"]
                and isinstance(identity["code_sha256"], dict) and identity["code_sha256"]
                and isinstance(identity["mbgm_commit"], str) and identity["mbgm_commit"]
                and isinstance(identity["mbgm_dependency_sha256"], dict) and identity["mbgm_dependency_sha256"],
                "Execution code provenance is incomplete")
        if code_identity is None:
            code_identity = identity
        require(identity == code_identity, "Execution source SHA256 or commit changed across the training registry")
        norm = _relative_file(root, task["normalization"])
        if norm not in verified_norms:
            require(file_sha256(norm) == task["normalization"]["sha256"], "Frozen normalization SHA256 differs")
            verified_norms.add(norm)


def validate_training_registry(registry_path, expected_sha256, *, verify_artifacts=False):
    path = Path(registry_path).resolve(strict=True)
    contents = path.read_bytes()
    require(hashlib.sha256(contents).hexdigest() == expected_sha256, "Frozen training registry SHA256 differs")
    registry = json.loads(contents)
    tasks = _registry_tasks(registry, path.parent)
    if verify_artifacts:
        _verify_registry_artifacts(tasks, path.parent)
    return registry


def freeze_training_registry(registry_path, tasks):
    """Check all expected best/last files and write the single immutable training registry."""
    path = Path(registry_path).resolve()
    require(path.parent.is_dir() and not path.exists(), "Registry output directory is missing or file exists")
    registry = {"schema": "HUST-E1-training-registry-v1", "status": "FROZEN", "tasks": tasks}
    indexed = _registry_tasks(registry, path.parent)
    _verify_registry_artifacts(indexed, path.parent)
    payload = (json.dumps(registry, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8")
    with path.open("xb") as handle:
        handle.write(payload)
    return hashlib.sha256(payload).hexdigest()


def _scan_prediction_rows(rows, tasks, coverage=None, windows=None, count=0):
    coverage = defaultdict(set) if coverage is None else coverage
    windows = {} if windows is None else windows
    for row in rows:
            require(set(row) == PREDICTION_FIELDS, "Prediction rows must contain only the approved fields")
            task = tasks.get(row["training_id"])
            require(task is not None, "Prediction refers to an unregistered model")
            frequency = evaluation_frequency(task, row["evaluation_id"])
            require(type(row["block_id"]) is int and row["block_id"] in range(5), "Invalid anonymous block")
            require(isinstance(row["anonymous_record_id"], str) and row["anonymous_record_id"]
                    and isinstance(row["window_id"], str) and row["window_id"], "Missing anonymous identity")
            require(isinstance(row["logits"], list) and len(row["logits"]) == 6
                    and all(type(value) in (float, int) and math.isfinite(value) for value in row["logits"]),
                    "Prediction logits must contain six finite values")
            require(type(row["predicted_label"]) is int
                    and row["predicted_label"] == max(range(6), key=lambda c: row["logits"][c]),
                    "Predicted label differs from the logits")
            require(row["checkpoint_sha256"] == task["best"]["sha256"]
                    and row["normalization_sha256"] == task["normalization"]["sha256"],
                    "Prediction checkpoint or normalization differs from the registry")
            if row["evaluation_id"] == "SOURCE-HOLDOUT":
                require(row["block_id"] == task["fold"] - 1, "Source holdout includes another block")
            identity = row["anonymous_record_id"], row["block_id"], frequency
            require(windows.setdefault(row["window_id"], identity) == identity,
                    "An anonymous window changed record, block or frequency")
            key = row["training_id"], row["evaluation_id"]
            require(row["window_id"] not in coverage[key], "Duplicate prediction window in one evaluation")
            coverage[key].add(row["window_id"])
            count += 1
    return coverage, windows, count


def _scan_predictions(prediction_path, tasks):
    with Path(prediction_path).open(encoding="utf-8") as handle:
        return _scan_prediction_rows((json.loads(line) for line in handle), tasks)


def _file_token(path):
    if not path.exists():
        return None
    stat = path.stat()
    return stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns


def _validate_input_manifest(prediction_path, registry_sha256):
    path = Path(prediction_path).parent / "prediction_inputs.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    require(set(manifest) == {"schema", "view_sha256", "array_sha256", "registry_sha256", "windows", "frequencies"}
            and manifest["schema"] == "HUST-E1-prediction-inputs-v1"
            and manifest["registry_sha256"] == registry_sha256
            and manifest["windows"] == 1920 and manifest["frequencies"] == list(FREQUENCIES),
            "Prediction input binding is missing or inconsistent")
    require(all(isinstance(manifest[key], str) and len(manifest[key]) == 64
                and all(c in "0123456789abcdef" for c in manifest[key])
                for key in ("view_sha256", "array_sha256", "registry_sha256")), "Invalid prediction input SHA256")
    return manifest, file_sha256(path)


def bind_prediction_inputs(prediction_path, lineage, anonymous_rows, registry_sha256):
    """Bind the one anonymous four-frequency signal view without accessing labels."""
    rows = list(anonymous_rows)
    require(len(rows) == 1920 and len({r["window_id"] for r in rows}) == 1920,
            "Prediction requires the single full 1920-window anonymous view")
    require(Counter(r["set_frequency_hz"] for r in rows) == Counter({f: 480 for f in FREQUENCIES}),
            "Prediction view must cover all four frequencies")
    blocks = Counter((r["anonymous_record_id"], r["block_id"], r["set_frequency_hz"]) for r in rows)
    records = defaultdict(set)
    for record, block, frequency in blocks:
        require(type(block) is int and block in range(5), "Invalid anonymous input block")
        records[record].add(frequency)
    require(len(blocks) == 120 and set(blocks.values()) == {16} and len(records) == 24
            and all(len(v) == 1 for v in records.values()), "Anonymous record/block coverage differs")
    manifest = {"schema": "HUST-E1-prediction-inputs-v1", "view_sha256": lineage["view_sha256"],
                "array_sha256": lineage["array_sha256"], "registry_sha256": registry_sha256,
                "windows": 1920, "frequencies": list(FREQUENCIES)}
    path = Path(prediction_path).parent / "prediction_inputs.json"
    require(path.parent.is_dir(), "Prediction directory must already exist")
    try:
        with path.open("x", encoding="utf-8") as handle:
            json.dump(manifest, handle, ensure_ascii=False, indent=2, allow_nan=False)
            handle.write("\n")
    except FileExistsError:
        pass
    existing, digest = _validate_input_manifest(prediction_path, registry_sha256)
    require(existing == manifest, "Anonymous input view or signal bytes changed across predictions")
    return digest


def _check_evaluation_windows(task, evaluation_id, window_ids, identities):
    expected = 96 if evaluation_id == "SOURCE-HOLDOUT" else 480
    require(len(window_ids) == expected, "An evaluation has missing or extra windows")
    counts = Counter((identities[w][0], identities[w][1]) for w in window_ids)
    records = {record for record, _ in counts}
    require(len(records) == 6 and set(counts.values()) == {16}, "Invalid anonymous record/block coverage")
    if evaluation_id == "SOURCE-HOLDOUT":
        require({block for _, block in counts} == {task["fold"] - 1}, "Wrong holdout block")
    else:
        require(len(counts) == 30, "A target evaluation must include all five blocks of six records")


def _complete_coverage(coverage, identities, tasks):
    expected = {(name, evaluation) for name, task in tasks.items()
                for evaluation in ("SOURCE-HOLDOUT", *[f"TARGET-T{f:02d}" for f in FREQUENCIES
                                                       if f != task["source_frequency"]])}
    require(set(coverage) == expected, "All source holdout and target evaluations must be complete before scoring")
    by_frequency = defaultdict(set)
    for window_id, (_, _, frequency) in identities.items():
        by_frequency[frequency].add(window_id)
    require(set(by_frequency) == set(FREQUENCIES) and all(len(v) == 480 for v in by_frequency.values()),
            "All physical-frequency window identities must be shared across models and folds")
    record_frequencies = defaultdict(set)
    for record, _, frequency in identities.values():
        record_frequencies[record].add(frequency)
    require(len(record_frequencies) == 24 and all(len(v) == 1 for v in record_frequencies.values()),
            "Anonymous records must identify twenty-four distinct record/frequency containers")
    for (name, evaluation), window_ids in coverage.items():
        task = tasks[name]
        _check_evaluation_windows(task, evaluation, window_ids, identities)
        frequency = evaluation_frequency(task, evaluation)
        expected_windows = by_frequency[frequency]
        if evaluation == "SOURCE-HOLDOUT":
            expected_windows = {w for w in expected_windows if identities[w][1] == task["fold"] - 1}
        require(window_ids == expected_windows, "Model evaluations do not use identical frozen windows")


@contextmanager
def _prediction_lock(path):
    lock = Path(path).with_suffix(Path(path).suffix + ".lock")
    handle = lock.open("xb")
    try:
        yield
    finally:
        handle.close()
        lock.unlink()


def append_predictions(prediction_path, rows, *, registry_path, registry_sha256, freeze_path):
    """Append exactly one complete evaluation; reject duplicate tasks and frozen outputs."""
    path = Path(prediction_path).resolve()
    require(path.parent.is_dir(), "Prediction output directory must already exist")
    registry = validate_training_registry(registry_path, registry_sha256)
    tasks = {task["training_id"]: task for task in registry["tasks"]}
    rows = list(rows)
    require(rows, "Cannot append an empty evaluation")
    payload = "".join(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n" for row in rows).encode("utf-8")
    with _prediction_lock(path):
        require(not Path(freeze_path).exists(), "Predictions are already frozen")
        token = _file_token(path)
        cached = _APPEND_STATE.get((str(path), registry_sha256))
        if cached is not None and cached[0] == token:
            _, coverage, identities, count = cached
        elif path.exists():
            require(path.is_file() and not path.is_symlink(), "Prediction output must be a regular file")
            coverage, identities, _ = _scan_predictions(path, tasks)
            for (name, evaluation), ids in coverage.items():
                _check_evaluation_windows(tasks[name], evaluation, ids, identities)
            count = sum(len(ids) for ids in coverage.values())
        else:
            coverage, identities, count = defaultdict(set), {}, 0
        keys = {(r["training_id"], r["evaluation_id"]) for r in rows}
        require(len(keys) == 1 and not keys.intersection(coverage), "Evaluation already exists or append mixes tasks")
        before = path.stat().st_size if path.exists() else 0
        created = not path.exists()
        try:
            new_coverage, identities, count = _scan_prediction_rows(rows, tasks, coverage, identities, count)
            name, evaluation = next(iter(keys))
            _check_evaluation_windows(tasks[name], evaluation, new_coverage[name, evaluation], identities)
            with path.open("ab") as handle:
                handle.write(payload)
                handle.flush()
                os.fsync(handle.fileno())
            _APPEND_STATE[str(path), registry_sha256] = (_file_token(path), new_coverage, identities, count)
        except BaseException:
            _APPEND_STATE.pop((str(path), registry_sha256), None)
            if created and path.exists():
                path.unlink(missing_ok=True)
            elif path.exists():
                with path.open("r+b") as handle:
                    handle.truncate(before)
            raise


def freeze_predictions(*, registry_path, registry_sha256, prediction_path, freeze_path):
    path, freeze = Path(prediction_path).resolve(), Path(freeze_path).resolve()
    # Stage A sealed both best/last. Stage B may read only selected best weights;
    # every prediction already verified its checkpoint and normalization digest.
    # Do not reopen last.pt while sealing predictions or scoring them offline.
    registry = validate_training_registry(registry_path, registry_sha256)
    tasks = {t["training_id"]: t for t in registry["tasks"]}
    with _prediction_lock(path):
        require(not freeze.exists() and freeze.parent == path.parent, "Invalid or already frozen prediction output")
        _, inputs_sha256 = _validate_input_manifest(path, registry_sha256)
        coverage, identities, count = _scan_predictions(path, tasks)
        _complete_coverage(coverage, identities, tasks)
        result = {"schema": "HUST-E1-frozen-predictions-v1", "status": "FROZEN",
                  "prediction_file": path.name, "prediction_sha256": file_sha256(path),
                  "prediction_inputs_sha256": inputs_sha256,
                  "registry_sha256": registry_sha256, "evaluation_count": len(coverage), "row_count": count}
        with freeze.open("x", encoding="utf-8") as handle:
            json.dump(result, handle, ensure_ascii=False, indent=2, allow_nan=False)
            handle.write("\n")
    return result


def validate_frozen_predictions(prediction_path, freeze_path, registry_path, registry_sha256):
    """Validate all prediction identities before an independent evaluator opens labels."""
    path = Path(prediction_path).resolve(strict=True)
    freeze = json.loads(Path(freeze_path).read_text(encoding="utf-8"))
    require(freeze.get("schema") == "HUST-E1-frozen-predictions-v1" and freeze.get("status") == "FROZEN"
            and freeze.get("prediction_file") == path.name and freeze.get("registry_sha256") == registry_sha256,
            "Predictions must be frozen against the complete training registry")
    require(file_sha256(path) == freeze.get("prediction_sha256"), "Frozen prediction SHA256 differs")
    _, inputs_sha256 = _validate_input_manifest(path, registry_sha256)
    require(inputs_sha256 == freeze.get("prediction_inputs_sha256"), "Frozen prediction input binding SHA256 differs")
    registry = validate_training_registry(registry_path, registry_sha256)
    tasks = {t["training_id"]: t for t in registry["tasks"]}
    coverage, identities, count = _scan_predictions(path, tasks)
    _complete_coverage(coverage, identities, tasks)
    require(count == freeze.get("row_count") and len(coverage) == freeze.get("evaluation_count"),
            "Frozen prediction counts differ")
    return registry, identities, freeze


def predict_evaluation(*, registry_path, registry_sha256, training_id, evaluation_id, anonymous_view,
                       output_jsonl, freeze_path, mbgm_root, device="cpu", batch_size=16):
    import torch
    from torch.utils.data import DataLoader, Subset
    from .hust_e1_data import load_anonymous_view
    from .hust_e1_models import build_model

    require(type(batch_size) is int and batch_size > 0, "Invalid inference batch size")
    require(not Path(freeze_path).exists(), "Predictions are already frozen")
    registry = validate_training_registry(registry_path, registry_sha256)
    tasks = {t["training_id"]: t for t in registry["tasks"]}
    require(training_id in tasks, "Prediction model is absent from the frozen registry")
    task = tasks[training_id]
    root = Path(registry_path).resolve().parent
    checkpoint = _checkpoint(_relative_file(root, task["best"]), task, "best")
    norm = _relative_file(root, task["normalization"])
    require(file_sha256(norm) == task["normalization"]["sha256"], "Normalization SHA256 differs")
    dataset, lineage = load_anonymous_view(anonymous_view, norm)
    require(lineage["normalization_sha256"] == task["normalization"]["sha256"], "Input normalization differs")
    bind_prediction_inputs(output_jsonl, lineage, dataset.rows, registry_sha256)
    frequency = evaluation_frequency(task, evaluation_id)
    indices = [i for i, row in enumerate(dataset.rows) if row["set_frequency_hz"] == frequency
               and (evaluation_id != "SOURCE-HOLDOUT" or row["block_id"] == task["fold"] - 1)]
    require(len(indices) == (96 if evaluation_id == "SOURCE-HOLDOUT" else 480), "Anonymous input coverage differs")
    model = build_model(task["model_type"], mbgm_root)
    require(_execution_provenance(model.provenance) == _execution_provenance(checkpoint["model_provenance"]),
            "Model source differs from the frozen checkpoint")
    model.load_state_dict(checkpoint["model_state_dict"], strict=True)
    model.to(device).eval()
    predictions = []
    with torch.inference_mode():
        for batch in DataLoader(Subset(dataset, indices), batch_size=batch_size, shuffle=False, drop_last=False):
            logits = model(batch["vibration"].to(device), batch["acoustic"].to(device)).detach().cpu()
            require(tuple(logits.shape) == (len(batch["window_id"]), 6) and torch.isfinite(logits).all().item(),
                    "Invalid frozen model output")
            for i, values in enumerate(logits.tolist()):
                predictions.append({"training_id": training_id, "evaluation_id": evaluation_id,
                                    "anonymous_record_id": batch["anonymous_record_id"][i],
                                    "block_id": int(batch["block_id"][i]), "window_id": batch["window_id"][i],
                                    "predicted_label": max(range(6), key=lambda c: values[c]), "logits": values,
                                    "checkpoint_sha256": task["best"]["sha256"],
                                    "normalization_sha256": task["normalization"]["sha256"]})
    append_predictions(output_jsonl, predictions, registry_path=registry_path, registry_sha256=registry_sha256,
                       freeze_path=freeze_path)
    return {"training_id": training_id, "evaluation_id": evaluation_id, "windows": len(predictions),
            "checkpoint_sha256": task["best"]["sha256"], "normalization_sha256": lineage["normalization_sha256"],
            "view_sha256": lineage["view_sha256"], "array_sha256": lineage["array_sha256"]}
