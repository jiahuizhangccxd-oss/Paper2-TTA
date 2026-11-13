"""Train one locked SCARA E1-3 model using only source and development inputs."""

import csv
import hashlib
import json
import os
import platform
import random
import subprocess
from fractions import Fraction
from pathlib import Path

import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader

from . import scara_e1_training_data as inputs


CHANNELS = {"vib": 3, "elec": 6}
PARAMETERS = {"vib": 1732, "elec": 1948}
CLASS_COUNT = 4
APPROVED_CONFIG_BYTES = 11713
REPO = Path(__file__).resolve().parents[2]


def build_model(modality):
    channels = CHANNELS[modality]
    model = nn.Sequential(
        nn.Conv1d(channels, 8, 9, padding=4), nn.ReLU(), nn.AvgPool1d(4),
        nn.Conv1d(8, 16, 5, padding=2), nn.ReLU(), nn.AvgPool1d(4),
        nn.Conv1d(16, 16, 3, padding=1), nn.ReLU(),
        nn.AdaptiveAvgPool1d(1), nn.Flatten(start_dim=1), nn.Linear(16, CLASS_COUNT),
    )
    with torch.inference_mode():
        output_shape = model(torch.zeros(1, channels, 1024)).shape
    if output_shape != (1, CLASS_COUNT) or sum(p.numel() for p in model.parameters()) != PARAMETERS[modality]:
        raise RuntimeError(f"Locked model shape or parameter count mismatch: {modality}")
    return model


def seed_everything(seed):
    # Set this before any CUDA context or cuBLAS handle is created.
    os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    torch.use_deterministic_algorithms(True)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False
    return torch.Generator().manual_seed(seed)


class EarlyStopping:
    def __init__(self, patience):
        self.patience = patience
        self.best_score = None
        self.best_epoch = None
        self.stale_epochs = 0

    def observe(self, epoch, score):
        improved = self.best_score is None or score > self.best_score
        if improved:
            self.best_score = score
            self.best_epoch = epoch
            self.stale_epochs = 0
        else:
            self.stale_epochs += 1
        return improved

    @property
    def should_stop(self):
        return self.stale_epochs >= self.patience


def run_epoch(model, loader, device, optimizer=None):
    training = optimizer is not None
    model.train(training)
    criterion = nn.CrossEntropyLoss()
    correct = torch.zeros(CLASS_COUNT, dtype=torch.int64)
    totals = torch.zeros_like(correct)
    loss_sum = 0.0
    updates = 0
    context = torch.enable_grad if training else torch.inference_mode
    with context():
        for values, labels in loader:
            values = values.to(device)
            targets = labels.to(device)
            if training:
                optimizer.zero_grad(set_to_none=True)
            logits = model(values)
            loss = criterion(logits, targets)
            if not torch.isfinite(loss).item():
                raise ValueError("Nonfinite cross-entropy loss")
            if training:
                loss.backward()
                optimizer.step()
                updates += 1
            matches = logits.detach().argmax(dim=1).cpu() == labels
            totals += torch.bincount(labels, minlength=CLASS_COUNT)
            correct += torch.bincount(labels[matches], minlength=CLASS_COUNT)
            loss_sum += loss.item() * len(labels)
    if (totals == 0).any():
        raise ValueError("Each complete epoch must include all four classes")
    recalls = (correct / totals.to(torch.float64)).tolist()
    return {
        "loss": loss_sum / totals.sum().item(),
        "class_recalls": recalls,
        "macro_recall": sum(recalls) / CLASS_COUNT,
        "correct": correct.tolist(),
        "totals": totals.tolist(),
        "updates": updates,
    }


def _environment(device):
    return {
        "python": platform.python_version(),
        "platform": platform.platform(),
        "numpy": np.__version__,
        "pytorch": str(torch.__version__),
        "cuda_version": torch.version.cuda,
        "device": str(device),
        "cuda_device": torch.cuda.get_device_name(device) if device.type == "cuda" else None,
        "cudnn_version": torch.backends.cudnn.version(),
        "cudnn_benchmark": torch.backends.cudnn.benchmark,
        "cudnn_deterministic": torch.backends.cudnn.deterministic,
        "deterministic_algorithms": torch.are_deterministic_algorithms_enabled(),
        "deterministic_warn_only": torch.is_deterministic_algorithms_warn_only_enabled(),
        "cublas_workspace_config": os.environ.get("CUBLAS_WORKSPACE_CONFIG"),
        "determinism_limit": "Exact reproducibility across hardware, PyTorch or CUDA versions is not guaranteed.",
    }


def _code_identity():
    code = (Path(__file__), Path(inputs.__file__), REPO / "src/S03_Scripts/train_scara_e1.py")
    return {
        "git_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip(),
        "code_sha256": {path.relative_to(REPO).as_posix(): inputs.sha256(path) for path in code},
    }


def _save_checkpoint(path, checkpoint):
    temporary = path.with_suffix(".tmp")
    try:
        torch.save(checkpoint, temporary)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def train_single_modality(*, modality, config_path, data_root, split_manifest,
                          normalization_stats, run_output, seed, device="cpu"):
    """Run one independent modality and seed from the approved main configuration."""
    config_path = Path(config_path)
    if config_path.is_symlink() or not config_path.is_file() or config_path.stat().st_size != APPROVED_CONFIG_BYTES:
        raise ValueError("Expected the approved SCARA E1-3 configuration file")
    with config_path.open("rb") as stream:
        payload = stream.read(APPROVED_CONFIG_BYTES + 1)
    config_hash = hashlib.sha256(payload).hexdigest()
    if config_hash != inputs.APPROVED_CONFIG_SHA256:
        raise ValueError("Training configuration SHA256 is not the approved SCARA E1-3 digest")
    config = json.loads(payload)
    rule = config["cnn"]["training"]
    if modality not in CHANNELS or seed not in rule["seeds"]:
        raise ValueError("Modality or seed is outside the locked configuration")
    data_root = Path(data_root).resolve()
    run_output = Path(run_output).resolve()
    if run_output.is_relative_to(data_root):
        raise ValueError("Run output must be separate from the E1-1 array directory")
    output = run_output / "checkpoints" / "main" / modality / f"seed-{seed}"
    if output.exists():
        raise FileExistsError(f"Run output already exists: {output}")
    source, development, lineage = inputs.load_training_inputs(
        modality, config, config_hash, data_root, Path(split_manifest), Path(normalization_stats),
    )
    return _train_loaded(modality, seed, device, config, config_hash, source, development,
                         lineage, output, _code_identity())


def _train_loaded(modality, seed, device, config, config_hash, source, development,
                  lineage, output, code_identity):
    """Run the common loop on data already validated and isolated by the caller."""
    rule = config["cnn"]["training"]
    device = torch.device(device)
    if device.type not in {"cpu", "cuda"}:
        raise ValueError("Device must be CPU or CUDA")
    generator = seed_everything(seed)
    if device.type == "cuda":
        if not torch.cuda.is_available():
            raise RuntimeError("CUDA requested but unavailable")
        if os.environ["CUBLAS_WORKSPACE_CONFIG"] not in {":4096:8", ":16:8"}:
            raise RuntimeError("CUDA determinism requires a supported CUBLAS_WORKSPACE_CONFIG")
    source_batches = DataLoader(source, batch_size=rule["train_batch_size"], shuffle=True,
                                drop_last=False, num_workers=0, generator=generator)
    dev_batches = DataLoader(development, batch_size=rule["development_batch_size"], shuffle=False,
                             drop_last=False, num_workers=0)
    model = build_model(modality).to(device)
    settings = rule["optimizer"]
    optimizer = torch.optim.AdamW(model.parameters(), lr=settings["lr"], weight_decay=settings["weight_decay"],
                                 betas=tuple(settings["betas"]), eps=settings["eps"])
    selection = EarlyStopping(rule["early_stopping_patience_epochs"])
    provenance = {
        **lineage, **code_identity, "environment": _environment(device),
        "config_sha256": config_hash, "config_version": config["config_version"],
        "modality": modality, "seed": seed, "variant": "main",
        "model_architecture": {"input_channels": CHANNELS[modality], "input_samples": 1024,
                               "parameter_count": PARAMETERS[modality], "layers": config["cnn"]["layers"]},
    }
    output.mkdir(parents=True, exist_ok=False)
    fields = ["epoch", "train_loss", "train_macro_recall", "development_macro_recall",
              "optimizer_updates", "cumulative_optimizer_updates", "learning_rate", "best_epoch",
              "early_stopping_counter"]
    fields += [f"{split}_recall_{label}" for split in ("train", "development") for label in range(CLASS_COUNT)]
    cumulative_updates = 0
    with (output / "epoch_metrics.csv").open("x", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for epoch in range(1, rule["max_epochs"] + 1):
            train = run_epoch(model, source_batches, device, optimizer)
            dev = run_epoch(model, dev_batches, device)
            if train["updates"] != len(source_batches):
                raise RuntimeError("Source optimizer updates did not cover a complete epoch")
            cumulative_updates += train["updates"]
            # Compare recalls as exact fractions so mathematically equal scores keep the earlier checkpoint.
            score = sum(Fraction(hit, total) for hit, total in zip(dev["correct"], dev["totals"])) / CLASS_COUNT
            improved = selection.observe(epoch, score)
            checkpoint = {
                **provenance, "model_state_dict": model.state_dict(), "optimizer_state_dict": optimizer.state_dict(),
                "epoch": epoch, "update_count": cumulative_updates,
                "development_macro_recall": float(score), "development_class_recalls": dev["class_recalls"],
            }
            if improved:
                _save_checkpoint(output / "best.pt", checkpoint)
            _save_checkpoint(output / "last.pt", checkpoint)
            row = {
                "epoch": epoch, "train_loss": train["loss"], "train_macro_recall": train["macro_recall"],
                "development_macro_recall": float(score), "optimizer_updates": train["updates"],
                "cumulative_optimizer_updates": cumulative_updates, "learning_rate": optimizer.param_groups[0]["lr"],
                "best_epoch": selection.best_epoch, "early_stopping_counter": selection.stale_epochs,
            }
            for split, metrics in (("train", train), ("development", dev)):
                row.update({f"{split}_recall_{label}": value for label, value in enumerate(metrics["class_recalls"])})
            writer.writerow(row)
            stream.flush()
            if selection.should_stop:
                break
    summary = {
        **provenance, "completed_epochs": epoch, "best_epoch": selection.best_epoch,
        "best_development_macro_recall": float(selection.best_score), "optimizer_updates": cumulative_updates,
        "stop_reason": "early_stopping" if selection.should_stop else "max_epochs",
        "source_windows": len(source), "development_windows": len(development),
        "output_directory": str(output),
    }
    with (output / "training_summary.json").open("x", encoding="utf-8") as stream:
        json.dump(summary, stream, indent=2, allow_nan=False)
        stream.write("\n")
    return summary
