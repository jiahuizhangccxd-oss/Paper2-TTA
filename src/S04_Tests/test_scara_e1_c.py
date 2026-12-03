"""Synthetic checks for SCARA E1-C's fold and normalization boundaries."""

import hashlib
import importlib.util
import json
import os
import random
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

HAS_DEPS = all(importlib.util.find_spec(name) for name in ("numpy", "torch"))
if HAS_DEPS:
    import numpy as np
    import torch

    from src.S01_Package import scara_e1_c_data as fold_data
    from src.S03_Scripts import train_scara_e1_c as fold_training


DATA_VERSION = "SCARA-E1-v0.2-A"
SPLIT_VERSION = "SCARA-E1-v0.3-C"
CHANNELS = {
    "vib": ["x_axis", "y_axis", "z_axis"],
    "elec": [f"{name}_channel_data" for name in ("SF", "CF", "UF", "VF", "WF", "dCF")],
}
WINDOWS_PER_RECORD = {"vib": 29, "elec": 50}


def _sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _json(path, payload):
    path.write_text(json.dumps(payload), encoding="utf-8")
    return _sha256(path)


def _read_json(path):
    return json.loads(path.read_bytes())


def _waveform(batch, modality):
    n_windows = 4 * WINDOWS_PER_RECORD[modality]
    return (
        np.arange(n_windows, dtype=np.float64)[:, None, None]
        + np.arange(1024, dtype=np.float64)[None, :, None] / 1024
        + np.arange(len(CHANNELS[modality]), dtype=np.float64)[None, None, :]
        + (batch - 1) * 200
    )


def _rows(batch, modality):
    count = WINDOWS_PER_RECORD[modality]
    return [
        {
            "window_id": f"synthetic-{batch}-{label}:{modality}:{1024 * j}",
            "record_id": f"synthetic-{batch}-{label}",
            "screw_id": f"synthetic-screw-{batch}-{min(label, 2)}",
            "source_file_sha256": hashlib.sha256(f"synthetic-{batch}-{label}".encode()).hexdigest(),
            "array_row": label * count + j,
            "label": label,
        }
        for label in range(4)
        for j in range(count)
    ]


@unittest.skipUnless(HAS_DEPS, "SCARA E1-C tests require NumPy and PyTorch")
class ScaraE1CTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        old_threads = torch.get_num_threads()
        torch.set_num_threads(1)
        cls.addClassCleanup(torch.set_num_threads, old_threads)

    def setUp(self):
        self.addCleanup(random.setstate, random.getstate())
        self.addCleanup(np.random.set_state, np.random.get_state())
        self.addCleanup(torch.random.set_rng_state, torch.random.get_rng_state())
        self.addCleanup(torch.use_deterministic_algorithms, torch.are_deterministic_algorithms_enabled(),
                        warn_only=torch.is_deterministic_algorithms_warn_only_enabled())
        self.addCleanup(setattr, torch.backends.cudnn, "deterministic", torch.backends.cudnn.deterministic)
        self.addCleanup(setattr, torch.backends.cudnn, "benchmark", torch.backends.cudnn.benchmark)
        for context in (patch.dict(os.environ), patch.object(torch.cuda, "is_available", return_value=False)):
            context.start()
            self.addCleanup(context.stop)
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        self.data = self.root / "arrays"
        self.bundle = self.root / "bundle"
        self.data.mkdir()
        self.bundle.mkdir()
        self.config = self._make_bundle()

    def _make_bundle(self):
        config = {
            "config_version": "synthetic-c",
            "data_version": DATA_VERSION,
            "split_version": SPLIT_VERSION,
            "folds": {},
            "cnn": {
                "layers": [],
                "training": {
                    "seeds": list(range(5)),
                    "train_batch_size": 16,
                    "development_batch_size": 16,
                    "optimizer": {"lr": 0.001, "weight_decay": 0.001, "betas": [0.9, 0.999], "eps": 1e-8},
                    "max_epochs": 1,
                    "early_stopping_patience_epochs": 10,
                },
            },
        }
        normalization = {
            "schema": "SCARA-E1-C-normalization-v1",
            "data_version": DATA_VERSION,
            "split_version": SPLIT_VERSION,
            "source_batches": [1, 2],
            "fit_load_kg": 0,
            "ddof": 0,
            "dtype": "float64",
            "modalities": {},
        }
        sources = {}
        for modality, names in CHANNELS.items():
            sources[modality] = []
            for batch, prefix in ((1, "source_train"), (2, "development")):
                path = self.data / f"{prefix}_{modality}.npy"
                np.save(path, _waveform(batch, modality), allow_pickle=False)
                sources[modality].append({
                    "batch_id": batch, "filename": path.name, "sha256": _sha256(path), "rows": _rows(batch, modality),
                })
            values = np.concatenate([_waveform(batch, modality) for batch in (1, 2)])
            normalization["modalities"][modality] = {
                "sources": [
                    {key: value for key, value in entry.items() if key != "rows"} for entry in sources[modality]
                ],
                "channels": [
                    {"name": name, "mean": float(mean), "std": float(std)}
                    for name, mean, std in zip(names, values.mean(axis=(0, 1)), values.std(axis=(0, 1)))
                ],
                "points_per_channel": values.shape[0] * 1024,
            }
        config["normalization_sha256"] = _json(self.bundle / "normalization.json", normalization)
        for fold, development, target in ((1, 3, 4), (2, 4, 3)):
            folder = self.bundle / f"fold_{fold}"
            folder.mkdir()
            manifest = {
                "schema": "SCARA-E1-C-training-v1",
                "fold": fold,
                "data_version": DATA_VERSION,
                "split_version": SPLIT_VERSION,
                "source_batches": [1, 2],
                "development_batch": development,
                "modalities": {},
            }
            for modality in CHANNELS:
                path = folder / f"development_{modality}.npy"
                np.save(path, _waveform(development, modality), allow_pickle=False)
                manifest["modalities"][modality] = {
                    "source": sources[modality],
                    "development": {
                        "batch_id": development, "filename": path.name, "sha256": _sha256(path),
                        "rows": _rows(development, modality),
                    },
                }
            # Use a synthetic target sentinel. There are no target waveforms in this fixture.
            target_path = folder / "target_manifest.json"
            config["folds"][str(fold)] = {
                "development_batch": development,
                "target_batch": target,
                "training_manifest_sha256": _json(folder / "training_manifest.json", manifest),
                "target_manifest_sha256": _json(target_path, {"synthetic_sealed_batch": target}),
            }
        return config

    def _load(self, modality="vib", fold=1):
        return fold_data.load_training_inputs(modality, fold, self.config, self.data, self.bundle)

    def test_training_config_requires_exact_digest_and_locked_rules(self):
        self.config.update(config_version=fold_training.CONFIG_VERSION, decision_id="D-SCARA-E1-002")
        self.config["cnn"].update(parameter_counts={"vib": 1732, "elec": 1948},
                                  input_channels={"vib": 3, "elec": 6}, class_order=list(range(4)),
                                  samples=1024, training=fold_training.TRAIN_RULE)
        path = self.root / fold_training.CONFIG_FILENAME
        digest = _json(path, self.config)
        self.assertEqual(fold_training.load_config(path, digest), (self.config, digest))
        with self.assertRaisesRegex(ValueError, "SHA256 mismatch"):
            fold_training.load_config(path, "0" * 64)
        self.config["cnn"]["training"] = {**fold_training.TRAIN_RULE, "max_epochs": 1}
        with self.assertRaisesRegex(ValueError, "training policy differs"):
            fold_training.load_config(path, _json(path, self.config))

    def _guard_opens(self, allowed, opened):
        original = Path.open

        def checked(path, *args, **kwargs):
            self.assertIn(path, allowed, f"Unexpected input access: {path.name}")
            opened.append(path)
            return original(path, *args, **kwargs)

        return patch.object(Path, "open", checked)

    def test_each_fold_uses_only_its_three_arrays_and_common_source_statistics(self):
        for fold in (1, 2):
            for modality, channels in CHANNELS.items():
                with self.subTest(fold=fold, modality=modality):
                    folder = self.bundle / f"fold_{fold}"
                    arrays = [self.data / f"source_train_{modality}.npy",
                              self.data / f"development_{modality}.npy",
                              folder / f"development_{modality}.npy"]
                    allowed = [folder / "training_manifest.json", self.bundle / "normalization.json", *arrays]
                    opened = []
                    with self._guard_opens(allowed, opened):
                        source, development, lineage = self._load(modality, fold)
                    self.assertCountEqual(opened, allowed)
                    self.assertCountEqual([Path(row["path"]) for row in lineage["input_access"]], allowed)
                    for row in lineage["input_access"]:
                        self.assertEqual(row["sha256"], _sha256(Path(row["path"])))

                    count = WINDOWS_PER_RECORD[modality]
                    self.assertEqual(len(source), 8 * count)
                    self.assertEqual(len(development), 4 * count)
                    raw_source = np.concatenate([_waveform(batch, modality) for batch in (1, 2)])
                    mean, std = raw_source.mean(axis=(0, 1)), raw_source.std(axis=(0, 1))
                    for dataset, raw in ((source, raw_source), (development, _waveform(fold + 2, modality))):
                        x = torch.stack([value for value, _ in dataset])
                        self.assertEqual(x.shape, (len(raw), len(channels), 1024))
                        self.assertEqual(x.dtype, torch.float32)
                        self.assertTrue(x.is_contiguous())
                        expected = ((raw - mean) / std).transpose(0, 2, 1).astype(np.float32)
                        np.testing.assert_array_equal(x.numpy(), expected)
                        repetitions = 2 if dataset is source else 1
                        self.assertEqual([int(label) for _, label in dataset],
                                         np.tile(np.repeat(np.arange(4), count), repetitions).tolist())

    def test_pinned_but_unapproved_fold_metadata_is_rejected_before_waveforms(self):
        folder = self.bundle / "fold_1"
        manifest = folder / "training_manifest.json"
        baseline = _read_json(manifest)
        other_fold = _read_json(self.bundle / "fold_2" / "training_manifest.json")
        transformations = {
            "whole other fold": lambda payload: payload.update(other_fold),
            "target batch as development": lambda payload: payload["modalities"]["vib"]["development"].update(batch_id=4),
            "target rows in selected fold": lambda payload: payload["modalities"]["vib"]["development"]["rows"][0].update(
                split_id="target", load_kg=9),
            "target file in unselected modality": lambda payload: payload["modalities"]["elec"]["development"].update(
                filename="target_elec.npy"),
            "shared physical object": lambda payload: payload["modalities"]["vib"]["development"]["rows"][0].update(
                screw_id=payload["modalities"]["vib"]["source"][0]["rows"][0]["screw_id"]),
        }
        for name, change in transformations.items():
            with self.subTest(case=name):
                payload = json.loads(json.dumps(baseline))
                change(payload)
                self.config["folds"]["1"]["training_manifest_sha256"] = _json(manifest, payload)
                opened = []
                with self._guard_opens([manifest, self.bundle / "normalization.json"], opened):
                    with self.assertRaises(ValueError):
                        self._load()
                self.assertIn(manifest, opened)
                self.assertTrue(all(path.suffix == ".json" for path in opened))

    def test_normalization_provenance_mismatch_is_rejected_before_waveforms(self):
        path = self.bundle / "normalization.json"
        baseline = _read_json(path)
        manifest = self.bundle / "fold_1" / "training_manifest.json"
        for label, changes in (
            ("wrong batches", {"source_batches": [1, 3]}),
            ("wrong normalization load", {"fit_load_kg": 3}),
            ("wrong source digest", {"source_sha": "a" * 64}),
        ):
            with self.subTest(case=label):
                payload = json.loads(json.dumps(baseline))
                if "source_sha" in changes:
                    payload["modalities"]["vib"]["sources"][1]["sha256"] = changes["source_sha"]
                else:
                    payload.update(changes)
                self.config["normalization_sha256"] = _json(path, payload)
                with self._guard_opens([manifest, path], []):
                    with self.assertRaises(ValueError):
                        self._load()

    def test_tampered_source_array_is_rejected_even_if_header_and_size_match(self):
        path = self.data / "source_train_vib.npy"
        values = _waveform(1, "vib")
        values[0, 0, 0] = 0.25
        np.save(path, values, allow_pickle=False)
        with self.assertRaisesRegex(ValueError, "SHA256"):
            self._load()

    def test_each_fold_and_modality_trains_one_synthetic_complete_epoch(self):
        digest = "7" * 64
        output = self.root / "runs"
        with patch.object(fold_training, "load_config", return_value=(self.config, digest)):
            for fold in (1, 2):
                for modality, updates in (("vib", 15), ("elec", 25)):
                    with self.subTest(fold=fold, modality=modality):
                        summary = fold_training.train_fold(
                            fold=fold, modality=modality, seed=0, config_path=self.root / "unused-synthetic-config.json",
                            config_sha256=digest, data_root=self.data, bundle_root=self.bundle,
                            run_output=output, device="cpu",
                        )
                        self.assertEqual(summary["completed_epochs"], 1)
                        self.assertEqual(summary["optimizer_updates"], updates)
                        self.assertEqual(summary["best_epoch"], 1)
                        self.assertEqual(summary["stop_reason"], "max_epochs")
                        self.assertEqual(summary["normalization_sha256"], self.config["normalization_sha256"])
                        path = Path(summary["output_directory"])
                        self.assertEqual({p.name for p in path.iterdir()},
                                         {"best.pt", "last.pt", "epoch_metrics.csv", "training_summary.json"})
                        for name in ("best.pt", "last.pt"):
                            ckpt = torch.load(path / name, weights_only=True, map_location="cpu")
                            self.assertEqual(ckpt["epoch"], 1)
                            self.assertEqual(ckpt["update_count"], updates)
                            self.assertEqual(ckpt["config_sha256"], digest)
                            self.assertEqual(ckpt["modality"], modality)
                            self.assertEqual({int(state["step"]) for state in ckpt["optimizer_state_dict"]["state"].values()},
                                             {updates})


if __name__ == "__main__":
    unittest.main()
