"""Separate source training, anonymous prediction, and frozen offline scoring."""

import argparse
import hashlib
import json
from pathlib import Path, PureWindowsPath
import re
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))


def load_inputs_index(index_path, expected_sha256, run_output):
    """Return a source/fold resolver from one explicitly fingerprinted private index.

    Loading the index checks paths and coverage, without reading any group file.
    Only the selected task's prepared bundle and normalization are hashed and
    checked against that task when the executor calls the resolver. This helper
    never opens signal arrays.
    """
    def require(condition, message):
        if not condition:
            raise ValueError(message)

    def valid_digest(value):
        return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None

    def unique_object(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, "Duplicate input-index JSON key")
            result[key] = value
        return result

    def invalid_constant(value):
        raise ValueError("Nonfinite input-index JSON number: " + value)

    require(valid_digest(expected_sha256), "An exact input-index SHA256 is required")
    index_path = Path(index_path).absolute()
    require(index_path.suffix.lower() == ".json" and index_path.is_file() and not index_path.is_symlink()
            and index_path.resolve(strict=True) == index_path and index_path.stat().st_nlink == 1,
            "Input index must be a canonical, unaliased JSON file")
    payload = index_path.read_bytes()
    require(hashlib.sha256(payload).hexdigest() == expected_sha256, "Input-index SHA256 mismatch")
    index = json.loads(payload, object_pairs_hook=unique_object, parse_constant=invalid_constant)
    require(isinstance(index, dict) and set(index) == {"schema", "groups"}
            and index["schema"] == "HUST-E1-input-index-v1", "Invalid input-index schema")
    require(isinstance(index["groups"], list) and len(index["groups"]) == 20,
            "Input index must contain exactly 20 source/fold groups")
    root = Path(run_output).resolve(strict=True)
    require(root.is_dir(), "Run output must contain the prepared source inputs")

    def checked_path(entry, role):
        require(isinstance(entry, dict) and set(entry) == {"path", "sha256"}
                and valid_digest(entry["sha256"]), "Invalid input-index artifact entry")
        name = entry["path"]
        require(isinstance(name, str) and bool(name), "Invalid input-index relative path")
        windows = PureWindowsPath(name)
        parts = re.split(r"[/\\]", name)
        require(not windows.drive and not windows.root and not Path(name).is_absolute()
                and all(part not in ("", ".", "..") and ":" not in part for part in parts),
                "Input-index paths must remain inside the run")
        path = root.joinpath(*parts)
        expected_name = "training_bundle.json" if role == "training_bundle" else "normalization.json"
        require(path.name == expected_name, "Index entries must name prepared bundle/normalization JSON files")
        require(path.is_file() and not path.is_symlink() and path.resolve(strict=True) == path
                and path.is_relative_to(root), "Input-index artifact is missing or redirected")
        return path

    expected_groups = {(frequency, fold) for frequency in (5, 10, 20, 30) for fold in range(1, 6)}
    groups = {}
    for group in index["groups"]:
        require(isinstance(group, dict) and set(group) == {
            "source_frequency", "fold", "training_bundle", "normalization"}, "Invalid source/fold group schema")
        frequency, fold = group["source_frequency"], group["fold"]
        require(type(frequency) is int and type(fold) is int
                and (frequency, fold) in expected_groups, "Invalid input-index source/fold identity")
        key = frequency, fold
        require(key not in groups, "Duplicate input-index source/fold identity")
        groups[key] = {role: (checked_path(group[role], role), group[role]["sha256"])
                       for role in ("training_bundle", "normalization")}
    require(set(groups) == expected_groups, "Input-index source/fold coverage is incomplete")

    def resolve(identity):
        require(isinstance(identity, dict) and type(identity.get("source_frequency")) is int
                and type(identity.get("fold")) is int, "Invalid task source/fold identity")
        key = identity["source_frequency"], identity["fold"]
        require(key in groups, "Task does not belong to the input index")
        task_fields = ("training_id", "model_type", "seed")
        expected_task = {}
        if any(field in identity for field in task_fields):
            require(all(field in identity and identity[field] is not None for field in task_fields),
                    "Complete training_id/model_type/seed identity is required")
            expected_task = {"expected_" + field: identity[field] for field in task_fields}
        selected = {}
        for role, (path, digest) in groups[key].items():
            # Revalidate redirects before opening only the selected metadata pair.
            require(path.is_file() and not path.is_symlink() and path.resolve(strict=True) == path,
                    "Prepared task metadata became redirected")
            selected["training_bundle" if role == "training_bundle" else "normalization_path"] = path
        from src.S01_Package import hust_e1_data as data
        data.preflight_training_bundle(
            selected["training_bundle"], selected["normalization_path"],
            expected_source_frequency=key[0], expected_fold=key[1], **expected_task,
            expected_bundle_sha256=groups[key]["training_bundle"][1],
            expected_normalization_sha256=groups[key]["normalization"][1])
        selected["expected_bundle_sha256"] = groups[key]["training_bundle"][1]
        selected["expected_normalization_sha256"] = groups[key]["normalization"][1]
        return selected

    resolve.index_sha256 = expected_sha256
    resolve.index_path = str(index_path)
    return resolve


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    prepare = commands.add_parser("prepare-training", help="Read only authorized train/dev rows from the existing source NPY")
    for name in ("signals", "metadata", "output"):
        prepare.add_argument("--" + name, required=True)
    prepare.add_argument("--source-frequency", type=int, choices=(5,10,20,30), required=True)
    prepare.add_argument("--fold", type=int, choices=range(1,6), required=True)
    train = commands.add_parser("train")
    for name in ("config", "training-bundle", "normalization", "run-output", "mbgm-root"):
        train.add_argument("--" + name, required=True)
    train.add_argument("--model-type", choices=("VIB", "ACOUSTIC", "VA"), required=True)
    for name in ("source-frequency", "fold", "seed"):
        train.add_argument("--" + name, type=int, required=True)
    train.add_argument("--device", default="cpu")
    train.add_argument("--resume", action="store_true",
                       help="Resume only this task's last complete-epoch last.pt; best.pt is never resumed")
    run_all = commands.add_parser("run-all", help="Run 300 tasks serially; verify/skip completed tasks and resume only last.pt")
    for name in ("config", "inputs-index", "inputs-index-sha256", "run-output", "mbgm-root"):
        run_all.add_argument("--" + name, required=True)
    run_all.add_argument("--device", default="cuda")
    freeze = commands.add_parser("freeze-training")
    freeze.add_argument("--run-output", required=True)
    freeze.add_argument("--mbgm-root", required=True)
    predict = commands.add_parser("predict")
    for name in ("registry", "registry-sha256", "training-id", "evaluation-id", "anonymous-view",
                 "predictions", "freeze", "mbgm-root"):
        predict.add_argument("--" + name, required=True)
    predict.add_argument("--device", default="cpu")
    seal = commands.add_parser("freeze-predictions")
    for name in ("registry", "registry-sha256", "predictions", "freeze"):
        seal.add_argument("--" + name, required=True)
    score = commands.add_parser("evaluate")
    for name in ("registry", "registry-sha256", "predictions", "freeze", "label-mapping", "output"):
        score.add_argument("--" + name, required=True)
    args = parser.parse_args(argv)
    from src.S01_Package import hust_e1_data as data
    from src.S01_Package import hust_e1_inference as inference
    if args.command == "prepare-training":
        output = Path(args.output).resolve()
        repo = Path(__file__).resolve().parents[2]
        if output == repo or repo in output.parents:
            raise ValueError("Prepared signal views must stay outside the Git repository")
        rows = data.read_json(args.metadata)
        # Reject metadata outside train/dev before opening signal bytes.
        data.validate_window_metadata(rows, args.source_frequency)
        blocks = data.FOLDS[args.fold]["train"] + data.FOLDS[args.fold]["development"]
        if len(rows) != 384 or any(row["block_id"] not in blocks for row in rows):
            raise ValueError("Only 384 preselected source training/development windows are accepted")
        result = data.prepare_from_source_npy(args.output, args.signals, rows, args.source_frequency, args.fold)
    elif args.command == "train":
        from src.S01_Package.hust_e1_training import train_task
        result = train_task(model_type=args.model_type, source_frequency=args.source_frequency,
                            fold=args.fold, seed=args.seed, config_path=args.config,
                            training_bundle=args.training_bundle, normalization_path=args.normalization,
                            run_root=args.run_output, mbgm_root=args.mbgm_root, device=args.device,
                            resume=args.resume)
    elif args.command == "run-all":
        from src.S01_Package.hust_e1_training import run_serial_tasks
        resolver = load_inputs_index(args.inputs_index, args.inputs_index_sha256, args.run_output)
        result = run_serial_tasks(config_path=args.config, run_root=args.run_output,
                                  mbgm_root=args.mbgm_root, bundle_resolver=resolver, device=args.device)
    elif args.command == "freeze-training":
        import torch
        from src.S01_Package.hust_e1_models import build_model
        from src.S01_Package.hust_e1_training import load_config, make_optimizer, restore_checkpoint
        root = Path(args.run_output).resolve()
        config, _ = load_config(root / "protocol.json")
        models = {name: build_model(name, args.mbgm_root) for name in ("VIB", "ACOUSTIC", "VA")}
        tasks = []
        for identity in inference.expected_training_tasks():
            task = dict(identity)
            for kind in ("best", "last"):
                path = root / "checkpoints" / task["training_id"] / (kind + ".pt")
                digest = data.sha256(path)
                model = models[task["model_type"]]
                checkpoint = restore_checkpoint(path, model, make_optimizer(model, config), digest)
                task[kind] = {"path": path.relative_to(root).as_posix(), "sha256": digest}
            norm = next(item for item in checkpoint["lineage"]["input_access"] if item["role"] == "normalization")
            norm_path = Path(norm["path"]).resolve()
            task["normalization"] = {"path": norm_path.relative_to(root).as_posix(), "sha256": data.sha256(norm_path)}
            task["config_sha256"] = checkpoint["config_sha256"]
            tasks.append(task)
        result = inference.freeze_training_registry(root / "training_registry.json", tasks)
    elif args.command == "predict":
        result = inference.predict_evaluation(registry_path=args.registry, registry_sha256=args.registry_sha256,
                   training_id=args.training_id, evaluation_id=args.evaluation_id, anonymous_view=args.anonymous_view,
                   output_jsonl=args.predictions, freeze_path=args.freeze, mbgm_root=args.mbgm_root, device=args.device)
    elif args.command == "freeze-predictions":
        result = inference.freeze_predictions(registry_path=args.registry, registry_sha256=args.registry_sha256,
                   prediction_path=args.predictions, freeze_path=args.freeze)
    else:
        from src.S01_Package.hust_e1_evaluation import evaluate_frozen_predictions
        result = evaluate_frozen_predictions(prediction_path=args.predictions, freeze_path=args.freeze,
                   label_mapping_path=args.label_mapping, registry_path=args.registry, registry_sha256=args.registry_sha256)
        data.write_json(args.output, result)
    print(json.dumps(result, ensure_ascii=False, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
