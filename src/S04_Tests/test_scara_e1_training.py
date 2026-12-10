from __future__ import annotations

import csv
import hashlib
import importlib.util
import io
import json
import os
import random
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


HAS_TRAINING_DEPS = all(importlib.util.find_spec(name) for name in ("numpy", "torch"))
if HAS_TRAINING_DEPS:
    import numpy as np
    import torch
    from torch import nn
    from torch.utils.data import DataLoader, TensorDataset

    from src.S01_Package import scara_e1_training as training

CUDA_AVAILABLE = HAS_TRAINING_DEPS and torch.cuda.is_available()


@unittest.skipUnless(HAS_TRAINING_DEPS, "SCARA training tests require NumPy and PyTorch")
class ScaraE1TrainingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        threads = torch.get_num_threads()
        torch.set_num_threads(1)
        cls.addClassCleanup(torch.set_num_threads, threads)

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

    def test_both_locked_models_take_an_adamw_step_for_the_tail_batch(self):
        for modality, channels, expected_parameters, n_windows, steps in (
            ("vib", 3, 1732, 116, 8), ("elec", 6, 1948, 200, 13),
        ):
            with self.subTest(modality=modality):
                generator = training.seed_everything(0)
                model = training.build_model(modality)
                inputs = torch.randn(n_windows, channels, 1024, generator=generator)
                labels = torch.arange(n_windows) % 4
                self.assertEqual(model(inputs[:2]).shape, (2, 4))
                self.assertEqual(sum(p.numel() for p in model.parameters()), expected_parameters)

                optimizer = torch.optim.AdamW(model.parameters(), lr=0.001, weight_decay=0.001)
                loader = DataLoader(TensorDataset(inputs, labels), batch_size=16, drop_last=False)
                before = model[0].weight.detach().clone()
                result = training.run_epoch(model, loader, torch.device("cpu"), optimizer)

                self.assertEqual(result["totals"], [n_windows // 4] * 4)
                self.assertEqual(result["updates"], steps)
                self.assertGreater(result["loss"], 0)
                self.assertTrue(torch.any(model[0].weight.grad != 0))
                self.assertFalse(torch.equal(model[0].weight, before))
                self.assertEqual({int(state["step"]) for state in optimizer.state.values()}, {steps})

    def test_development_recall_balances_classes_and_loss_balances_examples(self):
        labels = torch.tensor([0, 0, 0, 0, 1, 1, 2, 3])
        predictions = torch.tensor([0, 0, 0, 0, 1, 2, 3, 2])
        logits = nn.functional.one_hot(predictions, 4).float() * 6 - 3
        loader = DataLoader(TensorDataset(logits, labels), batch_size=3)
        model = nn.Identity()

        result = training.run_epoch(model, loader, torch.device("cpu"))

        self.assertFalse(model.training)
        self.assertEqual(result["updates"], 0)
        self.assertEqual(result["correct"], [4, 1, 0, 0])
        self.assertEqual(result["totals"], [4, 2, 1, 1])
        self.assertEqual(result["class_recalls"], [1.0, 0.5, 0.0, 0.0])
        self.assertEqual(result["macro_recall"], 0.375)
        self.assertAlmostEqual(result["loss"], nn.functional.cross_entropy(logits, labels).item(), places=6)

    @unittest.skipUnless(CUDA_AVAILABLE, "Synthetic CUDA smoke test requires CUDA")
    def test_locked_cnn_can_update_once_on_cuda(self):
        os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
        with patch.object(torch.cuda, "is_available", return_value=True), torch.random.fork_rng(devices=[0]):
            for modality, channels in (("vib", 3), ("elec", 6)):
                with self.subTest(modality=modality):
                    generator = training.seed_everything(1)
                    model = training.build_model(modality).to("cuda")
                    optimizer = torch.optim.AdamW(model.parameters(), lr=0.001, weight_decay=0.001)
                    loader = DataLoader(TensorDataset(torch.randn(4, channels, 1024, generator=generator),
                                                      torch.arange(4)), batch_size=4)
                    result = training.run_epoch(model, loader, torch.device("cuda"), optimizer)
                    self.assertEqual(result["updates"], 1)
                    self.assertTrue(torch.isfinite(model[0].weight.grad).all())

    def test_locked_seeds_repeat_across_rngs_and_separate_loader_order(self):
        def sample(seed):
            generator = training.seed_everything(seed)
            model = training.build_model("vib")
            weights = hashlib.sha256(model[0].weight.detach().numpy().tobytes()).hexdigest()
            order = tuple(torch.randperm(20, generator=generator).tolist())
            return random.random(), float(np.random.random()), torch.rand(4).tolist(), weights, order

        orders = set()
        initializations = set()
        for seed in range(5):
            first = sample(seed)
            self.assertEqual(first, sample(seed))
            initializations.add(first[-2])
            orders.add(first[-1])
        self.assertEqual(len(orders), 5)
        self.assertEqual(len(initializations), 5)

    def test_early_stopping_counts_ties_and_preserves_first_best_epoch(self):
        selection = training.EarlyStopping(patience=2)
        self.assertTrue(selection.observe(1, 0.25))
        self.assertFalse(selection.observe(2, 0.25))
        self.assertEqual(selection.best_epoch, 1)
        self.assertTrue(selection.observe(3, 0.5))
        self.assertEqual(selection.stale_epochs, 0)
        self.assertFalse(selection.observe(4, 0.5))
        self.assertFalse(selection.should_stop)
        self.assertFalse(selection.observe(5, 0.25))
        self.assertTrue(selection.should_stop)
        self.assertEqual(selection.best_epoch, 3)

    def test_trainer_reloads_best_and_last_checkpoints_after_tied_development_scores(self):
        config = {
            "config_version": "synthetic-test",
            "cnn": {"layers": [], "training": {
                "seeds": [0, 1, 2, 3, 4], "train_batch_size": 4, "development_batch_size": 4,
                "optimizer": {"lr": 0.001, "weight_decay": 0.01, "betas": [0.9, 0.999], "eps": 1e-8},
                "early_stopping_patience_epochs": 10, "max_epochs": 12,
            }},
        }
        generator = torch.Generator().manual_seed(123)
        labels = torch.tensor([0, 1, 2, 3, 0])
        source = TensorDataset(torch.randn(5, 3, 1024, generator=generator), labels)
        development = TensorDataset(torch.randn(5, 3, 1024, generator=generator), labels)
        run_epoch = training.run_epoch

        def epoch_with_tied_development(model, loader, device, optimizer=None):
            if optimizer is not None:
                return run_epoch(model, loader, device, optimizer)
            self.assertIs(loader.dataset, development)
            return {"loss": 1.0, "macro_recall": 0.25, "class_recalls": [1.0, 0.0, 0.0, 0.0],
                    "correct": [2, 0, 0, 0], "totals": [2, 1, 1, 1], "updates": 0}

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config_path = root / "configuration.json"
            config_path.write_text(json.dumps(config), encoding="utf-8")
            payload = config_path.read_bytes()
            digest = hashlib.sha256(payload).hexdigest()
            arguments = dict(modality="vib", config_path=config_path, data_root=root / "input",
                             split_manifest=root / "source_and_dev.csv", normalization_stats=root / "stats.json",
                             run_output=root / "result", seed=2, device="cpu")
            with (patch.object(training, "APPROVED_CONFIG_BYTES", len(payload)),
                  patch.object(training.inputs, "APPROVED_CONFIG_SHA256", digest),
                  patch.object(training.inputs, "load_training_inputs", return_value=(source, development, {})),
                  patch.object(training, "_code_identity", return_value={}),
                  patch.object(training, "run_epoch", side_effect=epoch_with_tied_development)):
                summary = training.train_single_modality(**arguments)
                self.assertEqual(summary["best_epoch"], 1)
                self.assertEqual(summary["completed_epochs"], 11)
                self.assertEqual(summary["optimizer_updates"], 22)
                self.assertEqual(summary["stop_reason"], "early_stopping")
                self.assertEqual(summary["config_sha256"], digest)
                with self.assertRaises(FileExistsError):
                    training.train_single_modality(**arguments)
                config_path.write_bytes(payload.replace(b"synthetic-test", b"synthetic-fake"))
                with self.assertRaisesRegex(ValueError, "configuration SHA256"):
                    training.train_single_modality(**arguments)

            output = arguments["run_output"] / "checkpoints/main/vib/seed-2"
            self.assertEqual(json.loads((output / "training_summary.json").read_text(encoding="utf-8")), summary)
            with (output / "epoch_metrics.csv").open(encoding="utf-8", newline="") as handle:
                metrics = list(csv.DictReader(handle))
            self.assertEqual([int(row["cumulative_optimizer_updates"]) for row in metrics], list(range(2, 23, 2)))
            self.assertEqual([int(row["early_stopping_counter"]) for row in metrics], list(range(11)))
            self.assertTrue(all(row["best_epoch"] == "1" for row in metrics))

            for filename, epoch, steps in (("best.pt", 1, 2), ("last.pt", 11, 22)):
                checkpoint = torch.load(output / filename, map_location="cpu", weights_only=True)
                self.assertEqual((checkpoint["epoch"], checkpoint["update_count"]), (epoch, steps))
                self.assertEqual(checkpoint["config_sha256"], digest)
                self.assertEqual(checkpoint["seed"], 2)
                model = training.build_model("vib")
                model.load_state_dict(checkpoint["model_state_dict"])
                self.assertEqual(model(development.tensors[0]).shape, (5, 4))
                self.assertTrue(torch.isfinite(model(development.tensors[0])).all())
                optimizer = torch.optim.AdamW(model.parameters())
                optimizer.load_state_dict(checkpoint["optimizer_state_dict"])
                self.assertEqual({int(state["step"]) for state in optimizer.state.values()}, {steps})

    def test_prepare_manifest_reads_only_the_approved_prefix(self):
        approved = b"role,label\nsource_train,0\ndevelopment,1\n"
        target_suffix = b"target,3\n"
        prefix_reads = []

        class PrefixOnlyStream(io.BytesIO):
            def read(self, size=-1):
                if size < 0 or self.tell() + size > len(approved):
                    raise AssertionError("Attempted to read sealed target bytes")
                prefix_reads.append(size)
                return super().read(size)

        digest = hashlib.sha256(approved).hexdigest()
        with tempfile.TemporaryDirectory() as directory:
            full = Path(directory) / "full.csv"
            full.write_bytes(approved + target_suffix)
            result = Path(directory) / "training.csv"
            original_open = Path.open

            def open_prefix(path, *args, **kwargs):
                if path == full:
                    self.assertEqual(kwargs.get("buffering"), 0)
                    return PrefixOnlyStream(approved + target_suffix)
                return original_open(path, *args, **kwargs)

            with (patch.object(training.inputs, "TRAINING_MANIFEST_BYTES", len(approved)),
                  patch.object(training.inputs, "TRAINING_MANIFEST_SHA256", digest),
                  patch.object(Path, "open", open_prefix)):
                self.assertEqual(training.inputs.prepare_split_manifest(full, result), digest)
            self.assertEqual(result.read_bytes(), approved)
            self.assertEqual(prefix_reads, [len(approved)])

    def test_input_loader_opens_only_the_source_and_development_bundle(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            config, manifest, stats, arrays, expectations = self._synthetic_input_bundle(root)
            digest = hashlib.sha256(json.dumps(config).encode()).hexdigest()
            full_manifest = root / "full.csv"
            full_manifest.write_bytes(manifest.read_bytes() + b"target,synthetic-target-label\n")
            original_open = Path.open
            opened = []

            def open_training_file(path, *args, **kwargs):
                self.assertIn(path, {manifest, stats, *arrays.values()})
                opened.append(path)
                return original_open(path, *args, **kwargs)

            manifest_length = manifest.stat().st_size
            manifest_digest = hashlib.sha256(manifest.read_bytes()).hexdigest()
            development_digests = {
                mode: hashlib.sha256(arrays["development", mode].read_bytes()).hexdigest()
                for mode in ("vib", "elec")
            }
            with (patch.object(training.inputs, "APPROVED_CONFIG_SHA256", digest),
                  patch.object(training.inputs, "TRAINING_MANIFEST_BYTES", manifest_length),
                  patch.object(training.inputs, "TRAINING_MANIFEST_SHA256", manifest_digest),
                  patch.object(training.inputs, "NORMALIZATION_STATS_BYTES", stats.stat().st_size),
                  patch.object(training.inputs, "DEVELOPMENT_SHA256", development_digests),
                  patch.object(Path, "open", open_training_file)):
                with self.assertRaisesRegex(ValueError, "training/development-only manifest size"):
                    training.inputs.load_training_inputs("vib", config, digest, root, full_manifest, stats)
                self.assertEqual(opened, [])

                for mode, n_windows, channels in (("vib", 116, 3), ("elec", 200, 6)):
                    with self.subTest(modality=mode):
                        opened.clear()
                        source, development, lineage = training.inputs.load_training_inputs(
                            mode, config, digest, root, manifest, stats)
                        self.assertCountEqual(opened, [manifest, stats, arrays["source_train", mode],
                                                       arrays["development", mode]])
                        self.assertEqual(lineage["training_manifest_sha256"], manifest_digest)
                        self.assertEqual(lineage["development_array_sha256"], development_digests[mode])
                        for role, dataset in (("source_train", source), ("development", development)):
                            x, y = dataset.tensors
                            self.assertEqual(x.shape, (n_windows, channels, 1024))
                            self.assertEqual(x.dtype, torch.float32)
                            self.assertTrue(x.is_contiguous())
                            self.assertEqual(y.tolist(), [label for label in range(4) for _ in range(n_windows // 4)])
                            self.assertTrue(np.allclose(x[0, :, :3].numpy(), expectations[role, mode], rtol=1e-6))

                # A same-size byte change must fail the digest check, not be silently accepted.
                dev_path = arrays["development", "vib"]
                with original_open(dev_path, "r+b") as handle:
                    handle.seek(-1, os.SEEK_END)
                    last = handle.read(1)
                    handle.seek(-1, os.SEEK_END)
                    handle.write(bytes([last[0] ^ 1]))
                with self.assertRaisesRegex(ValueError, "Unexpected SHA256"):
                    training.inputs.load_training_inputs("vib", config, digest, root, manifest, stats)

    def test_cli_runs_independent_modalities_with_only_synthetic_source_and_development(self):
        from src.S03_Scripts.train_scara_e1 import main

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            data_root = root / "inputs"
            data_root.mkdir()
            config, manifest, stats, arrays, _ = self._synthetic_input_bundle(data_root)
            config.update(config_version="synthetic-cli", cnn={"layers": [], "training": {
                "seeds": list(range(5)), "train_batch_size": 16, "development_batch_size": 16,
                "optimizer": {"lr": 0.001, "weight_decay": 0.001, "betas": [0.9, 0.999], "eps": 1e-8},
                "max_epochs": 1, "early_stopping_patience_epochs": 10,
            }})
            config_path = root / "config.json"
            config_path.write_text(json.dumps(config), encoding="utf-8")
            digest = training.inputs.sha256(config_path)
            run = root / "synthetic-output"
            with (patch.object(training, "APPROVED_CONFIG_BYTES", config_path.stat().st_size),
                  patch.object(training.inputs, "APPROVED_CONFIG_SHA256", digest),
                  patch.object(training.inputs, "TRAINING_MANIFEST_BYTES", manifest.stat().st_size),
                  patch.object(training.inputs, "TRAINING_MANIFEST_SHA256", training.inputs.sha256(manifest)),
                  patch.object(training.inputs, "NORMALIZATION_STATS_BYTES", stats.stat().st_size),
                  patch.object(training.inputs, "DEVELOPMENT_SHA256", {
                      mode: training.inputs.sha256(arrays["development", mode]) for mode in ("vib", "elec")
                  })):
                for mode, expected_steps in (("vib", 8), ("elec", 13)):
                    with self.subTest(modality=mode):
                        main(["train", "--modality", mode, "--config", str(config_path), "--data-root", str(data_root),
                              "--split-manifest", str(manifest), "--normalization-stats", str(stats),
                              "--run-output", str(run), "--seed", "0", "--device", "cpu"])
                        output = run / "checkpoints/main" / mode / "seed-0"
                        self.assertEqual({path.name for path in output.iterdir()},
                                         {"best.pt", "last.pt", "epoch_metrics.csv", "training_summary.json"})
                        checkpoint = torch.load(output / "best.pt", map_location="cpu", weights_only=True)
                        self.assertEqual((checkpoint["modality"], checkpoint["update_count"]), (mode, expected_steps))
                        self.assertEqual(checkpoint["config_sha256"], digest)
                        self.assertEqual(checkpoint["normalization_sha256"], training.inputs.sha256(stats))
                        self.assertEqual(checkpoint["source_train_array_sha256"],
                                         training.inputs.sha256(arrays["source_train", mode]))
                        self.assertEqual(len(checkpoint["source_raw_sha256"]), 4)
                        self.assertRegex(checkpoint["git_commit"], r"^[0-9a-f]{40,64}$")
                        self.assertTrue(checkpoint["environment"]["deterministic_algorithms"])

    def _synthetic_input_bundle(self, root):
        normalization = {
            "fit_split": "source_train", "fit_batch_id": 1, "fit_load_kg": 0,
            "compute_dtype": "float64", "reduction_axes": [0, 1], "ddof": 0, "minimum_std": 1e-12,
        }
        config = {
            "experiment_version": "synthetic", "baseline_git_commit": "synthetic-commit",
            "e1_1_run_id": "synthetic-generation", "split_decision": "synthetic-A",
            "normalization": {**normalization, "transform_dtype": "float64", "model_input_dtype": "float32",
                              "sources": {}},
            "provenance": {"e1_1": {"window_manifest_sha256": "0" * 64},
                           "e1_2": {"run_id": "synthetic-normalization", "config_sha256": "1" * 64,
                                    "normalization_code_sha256": "2" * 64}},
        }
        stats = {**normalization, "experiment_version": config["experiment_version"],
                 "baseline_git_commit": config["baseline_git_commit"], "e1_1_run_id": config["e1_1_run_id"],
                 "split_decision": config["split_decision"], "run_id": config["provenance"]["e1_2"]["run_id"],
                 "config_sha256": "1" * 64, "calculation_code_sha256": "2" * 64, "modalities": {}}
        channels = {"vib": ["x_axis", "y_axis", "z_axis"],
                    "elec": [f"{name}_channel_data" for name in ("SF", "CF", "UF", "VF", "WF", "dCF")]}
        arrays, expectations, windows = {}, {}, []
        for mode, per_record in (("vib", 29), ("elec", 50)):
            names = channels[mode]
            shape = [4 * per_record, 1024, len(names)]
            values = np.arange(shape[0])[:, None, None] + np.arange(1024)[None, :, None] / 1024
            values = values + np.arange(shape[2])[None, None, :]
            means, deviations = values.mean(axis=(0, 1)), values.std(axis=(0, 1))
            for role, batch, offset in (("source_train", 1, 0), ("development", 2, 100)):
                path = root / f"{role}_{mode}.npy"
                np.save(path, values + offset, allow_pickle=False)
                arrays[role, mode] = path
                expectations[role, mode] = ((values[0, :3, :] + offset - means) / deviations).T
                for label in range(4):
                    record_id = f"synthetic-{role}-{label}"
                    source_digest = hashlib.sha256(record_id.encode()).hexdigest()
                    for j in range(per_record):
                        start = 1024 * j
                        windows.append({
                            "window_id": f"{record_id}:{mode}:{start}", "record_id": record_id,
                            "source_file_sha256": source_digest, "modality": mode, "channel_names": json.dumps(names),
                            "start_sample": start, "end_sample_exclusive": start + 1024, "sampling_rate": 1600,
                            "window_length": 1024, "stride": 1024, "label": label, "fault_class": label,
                            "screw_id": f"synthetic-{batch}-screw-{min(label, 2)}", "batch_id": batch,
                            "load_kg": 0, "speed_rpm": 4000, "split_id": role, "pairing_id": "",
                            "generation_code_commit": config["baseline_git_commit"], "data_version": "synthetic",
                            "split_version": "synthetic", "array_row": per_record * label + j,
                            "normalization_fit_source": "NONE",
                        })
            path = arrays["source_train", mode]
            source_digest = hashlib.sha256(path.read_bytes()).hexdigest()
            config["normalization"]["sources"][mode] = {
                "file": path.name, "sha256": source_digest, "shape": shape, "channels": names,
            }
            stats["modalities"][mode] = {
                "input_file": path.name, "input_sha256": source_digest, "input_shape": shape,
                "points_per_channel": shape[0] * 1024,
                "channels": [{"channel": name, "mean": mean, "std": deviation}
                             for name, mean, deviation in zip(names, means.tolist(), deviations.tolist())],
            }

        manifest = root / "training_and_development.csv"
        with manifest.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(windows[0]))
            writer.writeheader()
            writer.writerows(windows)
        statistics = root / "normalization_stats.json"
        statistics.write_text(json.dumps(stats), encoding="utf-8")
        config["provenance"]["e1_2"]["normalization_stats_sha256"] = hashlib.sha256(statistics.read_bytes()).hexdigest()
        return config, manifest, statistics, arrays, expectations


if __name__ == "__main__":
    unittest.main()
