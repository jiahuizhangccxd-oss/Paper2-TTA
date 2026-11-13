"""Train one independent SCARA Scheme C fold, modality and seed."""

import argparse
import subprocess
from pathlib import Path

from src.S01_Package import scara_e1_c_data as inputs
from src.S01_Package import scara_e1_training as training
from src.S01_Package.scara_e1_training_data import require, sha256


CONFIG_VERSION = "SCARA-E1-C-main-v1"
CONFIG_FILENAME = "training_config_v1.json"
TRAIN_RULE = {
    "train_batch_size": 16, "development_batch_size": 16, "drop_last": False,
    "max_epochs": 50, "early_stopping_patience_epochs": 10, "validation_every_epochs": 1,
    "seeds": [0, 1, 2, 3, 4],
    "optimizer": {"name": "AdamW", "lr": 0.001, "weight_decay": 0.001, "betas": [0.9, 0.999], "eps": 1e-8},
    "loss": {"name": "CrossEntropyLoss", "class_weights": None, "label_smoothing": 0},
    "model_selection": {"metric": "development_macro_recall", "comparison": "strictly_greater", "ties": "earliest_epoch"},
}


def load_config(path, digest):
    path = Path(path)
    require(path.name == CONFIG_FILENAME, f"Expected {CONFIG_FILENAME}")
    config = inputs.read_pinned_json(path, digest)
    require(config["config_version"] == CONFIG_VERSION and config["data_version"] == inputs.DATA_VERSION
            and config["split_version"] == inputs.SPLIT_VERSION and config["decision_id"] == "D-SCARA-E1-002"
            and set(config["folds"]) == {"1", "2"}, "Incorrect Scheme C configuration identity")
    require(config["cnn"]["training"] == TRAIN_RULE
            and config["cnn"]["parameter_counts"] == training.PARAMETERS
            and config["cnn"]["input_channels"] == training.CHANNELS
            and config["cnn"]["class_order"] == list(range(4))
            and config["cnn"]["samples"] == inputs.WINDOW_LENGTH,
            "CNN or training policy differs from the approved Scheme C settings")
    for fold, roles in inputs.FOLDS.items():
        spec = config["folds"][str(fold)]
        require((spec["development_batch"], spec["target_batch"]) == roles, "Fold roles differ from Scheme C")
    return config, digest


def _code_identity():
    paths = (Path(__file__), Path(inputs.__file__), Path(training.__file__),
             training.REPO / "src/S01_Package/scara_e1_training_data.py")
    return {
        "git_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=training.REPO, text=True).strip(),
        "code_sha256": {path.relative_to(training.REPO).as_posix(): sha256(path) for path in paths},
    }


def train_fold(*, fold, modality, seed, config_path, config_sha256, data_root, bundle_root, run_output, device="cpu"):
    """Use a fresh model, optimizer, sampler and output directory for each task."""
    config, digest = load_config(config_path, config_sha256)
    require(fold in inputs.FOLDS and modality in training.CHANNELS and seed in config["cnn"]["training"]["seeds"],
            "Invalid fold, modality or seed")
    output_root = Path(run_output).resolve()
    require(not any(output_root.is_relative_to(Path(root).resolve()) for root in (data_root, bundle_root, training.REPO)),
            "Run output must be outside the repository and immutable data/preparation directories")
    output = output_root / "checkpoints" / "main" / f"fold_{fold}" / modality / f"seed-{seed}"
    require(output.resolve() == output, "Unexpected checkpoint path redirect")
    if output.exists():
        raise FileExistsError(f"Run output already exists: {output}")
    source, dev, lineage = inputs.load_training_inputs(modality, fold, config, data_root, bundle_root)
    lineage["input_access"].insert(0, {"role": "config", "path": str(Path(config_path).resolve()), "sha256": digest})
    return training._train_loaded(modality, seed, device, config, digest, source, dev,
                                  lineage, output, _code_identity())


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fold", type=int, choices=inputs.FOLDS, required=True)
    parser.add_argument("--modality", choices=training.CHANNELS, required=True)
    parser.add_argument("--seed", type=int, choices=TRAIN_RULE["seeds"], required=True)
    parser.add_argument("--config", dest="config_path", type=Path, required=True)
    parser.add_argument("--config-sha256", required=True)
    parser.add_argument("--data-root", type=Path, required=True)
    parser.add_argument("--bundle-root", type=Path, required=True)
    parser.add_argument("--run-output", type=Path, required=True)
    parser.add_argument("--device", default="cpu")
    result = train_fold(**vars(parser.parse_args(argv)))
    print(f"Fold {result['fold']}: completed {result['completed_epochs']} epochs. Outputs: {result['output_directory']}")


if __name__ == "__main__":
    main()
