"""Synthetic-only HUST protocol regressions; temporary artifacts are cleaned up."""

import copy
import csv
import hashlib
import inspect
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import uuid

import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader

from src.S01_Package import hust_e1_data as data
from src.S01_Package import hust_e1_models as models
from src.S01_Package import hust_e1_training as training
from src.S01_Package import hust_e1_inference as inference
from src.S01_Package import hust_e1_evaluation as evaluation


MBGM = Path(os.environ.get("HUST_MBGM_ROOT", Path(__file__).resolve().parents[2].parent / "MBGM"))


def synthetic_rows(frequency=5):
    return data.build_window_metadata([
        {"record_id": f"synthetic-{frequency}-{c}", "class_id": c, "set_frequency_hz": frequency,
         "raw_file_sha256": hashlib.sha256(f"raw-{frequency}-{c}".encode()).hexdigest(),
         "array_file_sha256": hashlib.sha256(f"array-{frequency}".encode()).hexdigest()}
        for c in range(6)])


class TinyModel(nn.Module):
    def __init__(self):
        super().__init__()
        self.head = nn.Linear(3, 6)
        self.model_type = "VIB"
        self.provenance = {"synthetic": True}

    def forward(self, vibration, acoustic=None):
        return self.head(vibration.mean(-1))


class SyntheticInputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.rows = synthetic_rows()
        cls.values = np.random.default_rng(8).normal(size=(480, 2048, 4)).astype(np.float64)
        cls.values = cls.values * np.array([1., 2., 3., 4.]) + np.array([10., -20., 30., -40.])
        cls.indices = [i for i, r in enumerate(cls.rows) if r["block_id"] in (2, 3, 4)]
        cls.train_rows = [cls.rows[i] for i in cls.indices]
        cls.stats = data.fit_normalization(cls.values[cls.indices], cls.train_rows, 5, 1)

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="hust_e1_synthetic_")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)

    def bundle(self):
        selected = [i for i, r in enumerate(self.rows) if r["block_id"] != 0]
        return data.prepare_training_bundle(self.root / "inputs", self.values[selected],
                                           [self.rows[i] for i in selected], 5, 1)

    def test_record_has_80_windows_and_each_block_16(self):
        self.assertEqual(len(self.rows), 480)
        for c in range(6):
            rows = [r for r in self.rows if r["class_id"] == c]
            self.assertEqual(len(rows), 80)
            for b in range(5):
                self.assertEqual(sum(r["block_id"] == b for r in rows), 16)
            for j, row in enumerate(rows):
                self.assertEqual((row["window_start"], row["window_end"]), (2048*j, 2048*(j+1)))

    def test_fixed_folds_are_disjoint_and_each_window_has_3_1_1_roles(self):
        memberships = {r["window_id"]: [] for r in self.rows}
        for fold in range(1, 6):
            splits = data.split_windows(self.rows, 5, fold)
            groups = {role: {r["window_id"] for r in rows} for role, rows in splits.items()}
            self.assertEqual([len(groups[k]) for k in ("train", "development", "source_holdout")], [288, 96, 96])
            for a, b in (("train", "development"), ("train", "source_holdout"), ("development", "source_holdout")):
                self.assertFalse(groups[a] & groups[b])
            for role, ids in groups.items():
                for identity in ids:
                    memberships[identity].append(role)
        for roles in memberships.values():
            self.assertEqual([roles.count(k) for k in ("train", "development", "source_holdout")], [3, 1, 1])

    def test_normalization_float64_population_statistics_only_train(self):
        values = self.values[self.indices]
        np.testing.assert_array_equal(self.stats["mean"], values.mean(axis=(0, 1), dtype=np.float64))
        np.testing.assert_array_equal(self.stats["std"], values.std(axis=(0, 1), ddof=0, dtype=np.float64))
        self.assertEqual(self.stats["points_per_channel"], 589824)
        self.assertEqual(self.stats["fit_window_count"], 288)
        self.assertEqual(self.stats["dtype"], "float64")

    def test_normalization_applies_without_epsilon_then_converts_float32(self):
        raw = self.values[:2]
        actual = data.apply_normalization(raw, self.stats)
        expected = ((raw - self.stats["mean"]) / self.stats["std"]).astype(np.float32)
        self.assertEqual(actual.dtype, np.float32)
        np.testing.assert_array_equal(actual, expected)

    def test_zero_or_nonfinite_statistics_fail(self):
        for value in (0., float("nan"), float("inf")):
            stats = copy.deepcopy(self.stats)
            stats["std"][0] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                data.apply_normalization(self.values[:1], stats)

    def test_development_cannot_fit_source_normalization(self):
        rows = [r for r in self.rows if r["block_id"] == 1]
        with self.assertRaises(ValueError):
            data.fit_normalization(self.values[:96], rows, 5, 1)

    def test_bundle_reload_channel_order_and_access_allowlist(self):
        files = self.bundle()
        source, dev, lineage = data.load_training_bundle(files["bundle_path"], files["normalization_path"])
        self.assertEqual((len(source), len(dev)), (288, 96))
        item = source[0]
        expected = data.apply_normalization(self.values[self.indices[:1]], self.stats)[0]
        np.testing.assert_array_equal(item["vibration"].numpy(), expected[:, :3].T)
        np.testing.assert_array_equal(item["acoustic"].numpy(), expected[:, 3:].T)
        self.assertEqual(item["label"].dtype, torch.int64)
        self.assertEqual({r["role"] for r in lineage["input_access"]},
                         {"training_bundle", "normalization", "train", "development"})

    def test_target_or_original_array_declaration_rejected_before_open(self):
        files = self.bundle()
        original = data.read_json(files["bundle_path"])
        for mutation in ("target", "raw_array"):
            bundle = copy.deepcopy(original)
            if mutation == "target": bundle["target_frequency"] = 10
            else: bundle["roles"]["train"]["filename"] = "HUST_05Hz_6_data.npy"
            path = self.root / (mutation + ".json")
            data.write_json(path, bundle)
            with patch.object(data.np, "load", side_effect=AssertionError("signal bytes must not open")) as opened:
                with self.assertRaises(ValueError):
                    data.load_training_bundle(path, files["normalization_path"])
                opened.assert_not_called()

    def test_bundle_and_normalization_sha_changes_are_rejected(self):
        files = self.bundle()
        with Path(files["normalization_path"]).open("ab") as stream: stream.write(b" ")
        with self.assertRaisesRegex(ValueError, "SHA256"):
            data.load_training_bundle(files["bundle_path"], files["normalization_path"])

    def test_anonymous_loader_has_no_labels_or_class_order(self):
        files = self.bundle()
        anonymous = data.prepare_anonymous_view(self.root / "anonymous", self.values, self.rows)
        dataset, lineage = data.load_anonymous_view(anonymous["view_path"], files["normalization_path"])
        self.assertEqual(len(dataset), 480)
        self.assertEqual(set(dataset[0]), {"vibration", "acoustic", "anonymous_record_id", "block_id", "window_id", "set_frequency_hz"})
        self.assertNotIn("class_id", json.dumps(data.read_json(anonymous["view_path"])))
        self.assertEqual({x["role"] for x in lineage["input_access"]}, {"anonymous_view", "anonymous_signals", "normalization"})
        self.assertEqual(len({r["window_id"] for r in dataset.rows}), 480)
        self.assertTrue(all(len(r["anonymous_record_id"]) == 32 for r in dataset.rows))

    def test_training_preparation_refuses_holdout_values(self):
        with self.assertRaises(ValueError):
            data.prepare_training_bundle(self.root / "invalid", self.values, self.rows, 5, 1)

    def test_existing_npy_reader_never_reads_source_holdout_rows(self):
        path=self.root/"HUST_05Hz_6_data.npy"
        np.save(path,self.values,allow_pickle=False)
        rows=[r for r in self.rows if r["block_id"]!=0]
        reads=[]; original_open=Path.open
        class Reader:
            def __init__(self,stream): self.stream=stream
            def __getattr__(self,name): return getattr(self.stream,name)
            def __enter__(self): return self
            def __exit__(self,*args): self.stream.close()
            def read(self,n=-1):
                start=self.stream.tell();value=self.stream.read(n);reads.append((start,len(value)));return value
        def opened(p,*args,**kwargs):
            stream=original_open(p,*args,**kwargs)
            return Reader(stream) if Path(p)==path else stream
        with patch.object(Path,"open",opened), patch.object(data.np,"load",side_effect=AssertionError("No full-array loading")):
            files=data.prepare_from_source_npy(self.root/"bounded",path,rows,5,1)
        access=files["source_access"]; offset=access["header"]["data_offset"]
        actual=[(start,count) for start,count in reads if start>=offset]
        expected=[(r["byte_offset"],r["byte_count"]) for r in access["read_intervals"]]
        self.assertEqual(actual,expected)
        self.assertEqual(len(actual),384)
        self.assertTrue(all((i%80)//16!=0 for i in access["authorized_row_indices"]))
        source,dev,lineage=data.load_training_bundle(files["bundle_path"],files["normalization_path"])
        self.assertEqual((len(source),len(dev)),(288,96))
        self.assertEqual(lineage["input_provenance"]["source_access"],access)

    def test_raw_float32_cannot_silently_replace_float64_source_values(self):
        with self.assertRaises(ValueError):
            data.fit_normalization(self.values[self.indices].astype(np.float32),self.train_rows,5,1)


class ModelAndTrainingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)

    def test_three_model_shapes_parameters_and_frozen_frequency(self):
        for name, active, registered in (("VIB",1701254,2282758),("ACOUSTIC",1697414,2275078),("VA",1689822,2246894)):
            with self.subTest(model=name):
                model = models.build_model(name, MBGM).eval()
                with torch.no_grad(): output = model(torch.randn(2,3,2048), torch.randn(2,1,2048))
                self.assertEqual(output.shape, (2,6))
                report = model.parameter_report()
                self.assertEqual((report["active"],report["registered"]), (active,registered))
                self.assertEqual(sum(p.numel() for p in models.trainable_parameters(model)), active)
                self.assertTrue(all(not p.requires_grad for n,p in model.named_parameters() if ".freq_net." in n))

    def test_va_weights_and_bn_buffers_are_independent(self):
        model = models.build_model("VA", MBGM)
        self.assertFalse({id(p) for p in model.vibration_encoder.parameters()} & {id(p) for p in model.acoustic_encoder.parameters()})
        self.assertFalse({id(p) for p in model.vibration_encoder.buffers()} & {id(p) for p in model.acoustic_encoder.buffers()})

    def test_synthetic_backprop_updates_time_projection_head_but_not_frequency(self):
        config,_ = training.load_config(training.CONFIG_PATH)
        for name in ("VIB","ACOUSTIC","VA"):
            with self.subTest(model=name):
                model = models.build_model(name, MBGM).train()
                optimizer = training.make_optimizer(model, config)
                before = model.head.weight.detach().clone()
                logits = model(torch.randn(2,3,2048),torch.randn(2,1,2048))
                nn.CrossEntropyLoss()(logits,torch.tensor([0,1])).backward()
                for encoder in (model.vibration_encoder,model.acoustic_encoder):
                    if encoder is None: continue
                    self.assertTrue(torch.any(encoder.time_net[0].branches[0][0].weight.grad != 0))
                    self.assertTrue(torch.any(encoder.fusion[0].weight.grad != 0))
                    self.assertTrue(all(p.grad is None for p in encoder.freq_net.parameters()))
                    self.assertEqual(encoder.model_normalization_mode,"none")
                optimizer.step()
                self.assertFalse(torch.equal(before,model.head.weight))

    def test_sgd_all_defaults_and_no_scheduler(self):
        config,_ = training.load_config(training.CONFIG_PATH)
        optimizer = training.make_optimizer(TinyModel(), config)
        for key,value in config["optimizer"].items():
            if key != "name": self.assertEqual(optimizer.defaults[key],value)
        self.assertIsNone(config["scheduler"])

    def test_full_epoch_keeps_all_288_windows_and_18_updates(self):
        dataset = [{"vibration":torch.randn(3,2048),"acoustic":torch.randn(1,2048),"label":torch.tensor(i%6)} for i in range(288)]
        model=TinyModel(); config,_=training.load_config(training.CONFIG_PATH)
        loader=DataLoader(dataset,batch_size=16,drop_last=False)
        result=training.run_epoch(model,loader,torch.device("cpu"),training.make_optimizer(model,config))
        self.assertEqual((result["updates"],result["windows"],result["totals"]),(18,288,[48]*6))

    def test_seed_initializations_and_model_independent_epoch_order(self):
        weights=[]
        for seed in range(5):
            training.seed_everything(seed); weights.append(TinyModel().head.weight.detach().clone())
        self.assertTrue(all(not torch.equal(weights[0],w) for w in weights[1:]))
        order=training.epoch_order(288,5,1,0,1)
        torch.randn(10000)
        self.assertEqual(order,training.epoch_order(288,5,1,0,1))
        self.assertEqual(set(order),set(range(288)))
        self.assertNotEqual(order,training.epoch_order(288,5,1,0,2))

    def test_early_stopping_minimum_patience_and_earliest_tie(self):
        selection=training.EpochSelection()
        for epoch in range(1,22):
            improved=selection.observe(epoch,0.5)
            self.assertEqual(improved,epoch==1)
            self.assertEqual(selection.stop_after(epoch),epoch==21)
        self.assertEqual(selection.best_epoch,1)
        selection.observe(22,0.6)
        self.assertEqual(selection.stale_epochs,0)

    def test_development_eval_does_not_update_bn_or_dropout(self):
        model=models.build_model("VA",MBGM)
        dataset=[{"vibration":torch.randn(3,2048),"acoustic":torch.randn(1,2048),"label":torch.tensor(i)} for i in range(6)]
        before={n:b.clone() for n,b in model.named_buffers()}
        result=training.run_epoch(model,DataLoader(dataset,batch_size=6),torch.device("cpu"))
        self.assertEqual(result["updates"],0)
        self.assertTrue(all(torch.equal(before[n],b) for n,b in model.named_buffers()))
        self.assertTrue(all(not m.training for m in model.modules() if isinstance(m,(nn.Dropout,nn.BatchNorm1d))))

    def test_model_dependency_identity_and_unverified_cache_rejection(self):
        provenance=models.verify_dependency_source(MBGM)
        self.assertEqual(provenance["mbgm_commit"],models.MBGM_COMMIT)
        self.assertEqual(len(provenance["mbgm_dependency_sha256"]),4)
        with patch.dict(__import__("sys").modules,{"mbgm":object()}), self.assertRaises(RuntimeError):
            models.build_model("VA",MBGM)

    def test_best_last_reload_and_config_hash(self):
        with tempfile.TemporaryDirectory(prefix="hust_e1_synthetic_") as temporary:
            root=Path(temporary)
            fake_dataset=[None]*288; dev_dataset=[None]*96
            def result(model,loader,device,optimizer=None):
                return {"loss":1.,"macro_recall":1.,"class_recalls":[1.]*6,"correct":[16]*6,
                        "totals":[16]*6,"confusion_matrix":np.diag([16]*6).tolist(),
                        "updates":18 if optimizer else 0,"windows":288 if optimizer else 96}
            lineage={"source_frequency_hz":5,"fold":1,"input_access":[],"normalization_sha256":"0"*64}
            norm=root/"run/inputs/normalization.json"; norm.parent.mkdir(parents=True); norm.write_text("{}")
            lineage["normalization_sha256"] = data.sha256(norm)
            bundle=root/"run/inputs/training_bundle.json";bundle.write_text("{}")
            lineage["bundle_sha256"]=data.sha256(bundle)
            with patch.object(data,"load_training_bundle",return_value=(fake_dataset,dev_dataset,lineage)), \
                 patch.object(training,"build_model",side_effect=lambda *a:TinyModel()), \
                 patch.object(training,"run_epoch",side_effect=result):
                summary=training.train_task(model_type="VIB",source_frequency=5,fold=1,seed=0,
                    config_path=training.CONFIG_PATH,training_bundle=bundle,normalization_path=norm,
                    run_root=root/"run",mbgm_root=MBGM)
            self.assertEqual((summary["epochs"],summary["best_epoch"],summary["optimizer_updates"]),(21,1,378))
            model=TinyModel(); config,config_hash=training.load_config(training.CONFIG_PATH)
            for name,epoch in (("best",1),("last",21)):
                path=root/"run/checkpoints"/summary["training_id"]/(name+".pt")
                restored=training.restore_checkpoint(path,model,training.make_optimizer(model,config),data.sha256(path))
                self.assertEqual(restored["epoch"],epoch)
                self.assertEqual(restored["config_sha256"],config_hash)

    def test_training_signature_has_no_target_argument(self):
        self.assertFalse(any("target" in name for name in inspect.signature(training.train_task).parameters))

    def test_maximum_is_100_complete_epochs_and_1800_updates(self):
        with tempfile.TemporaryDirectory(prefix="hust_e1_synthetic_") as temporary:
            root=Path(temporary); norm=root/"run/inputs/normalization.json";norm.parent.mkdir(parents=True);norm.write_text("{}")
            validation_calls=0
            def result(model,loader,device,optimizer=None):
                nonlocal validation_calls
                if optimizer is None: validation_calls+=1
                hits=validation_calls//2
                correct=[min(16,max(0,hits-16*c)) for c in range(6)]
                return {"loss":1.,"macro_recall":sum(correct)/96,"class_recalls":[h/16 for h in correct],
                        "correct":correct,"totals":[16]*6,"updates":18 if optimizer else 0,
                        "windows":288 if optimizer else 96}
            bundle=root/"run/inputs/training_bundle.json";bundle.write_text("{}")
            lineage={"source_frequency_hz":5,"fold":1,"input_access":[],"normalization_sha256":data.sha256(norm),"bundle_sha256":data.sha256(bundle)}
            with patch.object(data,"load_training_bundle",return_value=([None]*288,[None]*96,lineage)), \
                 patch.object(training,"build_model",side_effect=lambda *a:TinyModel()), \
                 patch.object(training,"run_epoch",side_effect=result):
                summary=training.train_task(model_type="VIB",source_frequency=5,fold=1,seed=0,
                    config_path=training.CONFIG_PATH,training_bundle=bundle,normalization_path=norm,
                    run_root=root/"run",mbgm_root=MBGM)
            self.assertEqual((summary["epochs"],summary["optimizer_updates"]),(100,1800))
            self.assertFalse(summary["early_stopped"])

    def test_dependency_change_is_rejected_before_source_execution(self):
        real_git=models._git
        def changed(root,*args):
            value=real_git(root,*args)
            if args[0]=="show" and args[1].endswith("model_normalization.py"):
                return value+b"\n# synthetic altered dependency\n"
            return value
        with patch.object(models,"_git",side_effect=changed), self.assertRaises(RuntimeError):
            models.build_model("VA",MBGM)

    def test_real_va_full_epoch_bytesio_checkpoint_is_weights_only_compatible(self):
        import random

        config, config_hash = training.load_config(training.CONFIG_PATH)
        model = models.build_model("VA", MBGM)
        optimizer = training.make_optimizer(model, config)

        def artificial_windows(count):
            vibration, acoustic = torch.randn(6, 3, 2048), torch.randn(6, 1, 2048)
            return [{"vibration": vibration[i % 6], "acoustic": acoustic[i % 6],
                     "label": torch.tensor(i % 6)} for i in range(count)]

        train = training.run_epoch(model, DataLoader(artificial_windows(288), batch_size=16),
                                   torch.device("cpu"), optimizer)
        dev = training.run_epoch(model, DataLoader(artificial_windows(96), batch_size=16),
                                 torch.device("cpu"))
        self.assertEqual((train["updates"], train["windows"], train["totals"]), (18, 288, [48] * 6))
        self.assertEqual((dev["updates"], dev["totals"]), (0, [16] * 6))
        identity, norm_hash = inference.training_id(5, 1, "VA", 0), "a" * 64
        # These in-memory fixture identities do not represent real data artifacts.
        lineage = {"source_frequency_hz": 5, "fold": 1, "bundle_sha256": "b" * 64,
                   "normalization_sha256": norm_hash, "training_membership_sha256": "c" * 64,
                   "input_access": [{"role": role, "path": "memory://" + role,
                                     "sha256": norm_hash if role == "normalization" else "d" * 64}
                                    for role in ("training_bundle", "normalization", "train", "development")]}
        numpy_state = np.random.get_state()
        checkpoint = {"schema": "HUST-E1-checkpoint-v1", "training_id": identity,
                      "model_type": "VA", "source_frequency": 5, "fold": 1, "seed": 0,
                      "epoch": 1, "optimizer_updates": train["updates"], "best_epoch": 1,
                      "stale_epochs": 0, "model_state_dict": model.state_dict(),
                      "optimizer_state_dict": optimizer.state_dict(), "development": dev,
                      "normalization_sha256": norm_hash, "config_sha256": config_hash,
                      "lineage": lineage, "model_provenance": model.provenance,
                      **training._code_identity(), "environment": {"pytorch": str(torch.__version__),
                                                                   "device": "cpu", "synthetic": True},
                      "rng_state": {"python": random.getstate(),
                                    "numpy": [numpy_state[0], numpy_state[1].tolist(), *numpy_state[2:]],
                                    "torch_cpu": torch.get_rng_state(),
                                    "torch_cuda": torch.cuda.get_rng_state_all() if torch.cuda.is_available() else []}}
        selection = training.EpochSelection()
        selection.observe(1, sum(__import__("fractions").Fraction(h,n) for h,n in zip(dev["correct"],dev["totals"])) / 6)
        checkpoint = training.make_checkpoint(model=model, optimizer=optimizer, selection=selection,
            epoch=1, updates=18, metadata={**checkpoint, "source_data_manifest_sha256":lineage["bundle_sha256"]},
            development=dev, best_development=dev, epoch_record={"epoch":1})
        checkpoint["checkpoint_kind"]="best"
        stream = io.BytesIO()
        torch.save(checkpoint, stream)
        payload = stream.getvalue()
        restored = torch.load(io.BytesIO(payload), weights_only=True, map_location="cpu")
        self.assertIs(type(restored["model_provenance"]["external_dependencies"]["torch"]), str)
        self.assertEqual(restored["model_provenance"], model.provenance)
        self.assertTrue(restored["optimizer_state_dict"]["state"])
        digest = hashlib.sha256(payload).hexdigest()
        task = {"training_id": identity, "model_type": "VA", "source_frequency": 5,
                "fold": 1, "seed": 0, "config_sha256": config_hash,
                "normalization": {"path": "normalization.json", "sha256": norm_hash},
                "best": {"path": "best.pt", "sha256": digest}}
        memory_path = unittest.mock.Mock()
        memory_path.read_bytes.return_value = payload
        accepted = inference._checkpoint(memory_path, task, "best")
        clone = models.build_model("VA", MBGM)
        clone.load_state_dict(accepted["model_state_dict"], strict=True)
        self.assertTrue(torch.equal(clone.head.weight, model.head.weight))


class EvaluationTests(unittest.TestCase):
    def test_recall_confusion_and_all_three_delta_directions(self):
        good=evaluation.classification_metrics(range(6),range(6))
        bad=evaluation.classification_metrics(range(6),[(c+1)%6 for c in range(6)])
        self.assertEqual(good["macro_recall"],1.)
        self.assertEqual(bad["macro_recall"],0.)
        self.assertEqual(evaluation.delta(good["class_recalls"],bad["class_recalls"]),[1.]*6)
        self.assertEqual(evaluation.delta([.5]*6,[1.]*6),[-.5]*6)
        self.assertEqual(evaluation.gamma([1.]*6,[.5]*6),[.5]*6)

    def test_source_oof_and_fold_mean_gamma_exact_equivalence(self):
        left=[[f+c+1 for c in range(6)] for f in range(5)]
        right=[[c for c in range(6)] for f in range(5)]
        result=evaluation.oof_gamma(left,right,[[n*3 for n in row] for row in left],right,
                                    [[16]*6 for _ in range(5)],[[80]*6 for _ in range(5)])
        self.assertTrue(result["exact_equivalence"])
        self.assertEqual(result["gamma_fold_mean"],result["gamma_from_oof"])

    def test_unequal_oof_denominators_fail(self):
        counts=[[1]*6 for _ in range(5)]; totals=[[16]*6 for _ in range(5)];totals[0][0]=15
        with self.assertRaises(ValueError): evaluation.oof_gamma(counts,counts,counts,counts,totals,[[80]*6 for _ in range(5)])

    def test_sample_sd_direction_ratios_and_zero_are_explicit(self):
        result=evaluation.descriptive([-1.,0.,1.,1.,-1.])
        self.assertEqual(result["sample_sd"],1.)
        self.assertEqual(result["sign_counts"],{"positive":2,"negative":2,"zero":1})

    def test_registry_requires_exactly_300_tasks(self):
        self.assertEqual(len(inference.expected_training_tasks()),300)
        with tempfile.TemporaryDirectory(prefix="hust_e1_synthetic_") as temporary:
            path=Path(temporary)/"registry.json"
            path.write_text(json.dumps({"schema":"HUST-E1-training-registry-v1","status":"FROZEN","tasks":[]}))
            with self.assertRaises(ValueError): inference.validate_training_registry(path,data.sha256(path))

    def test_scoring_refuses_unfrozen_predictions_before_label_access(self):
        with patch.object(evaluation,"validate_frozen_predictions",side_effect=ValueError("not frozen")), \
             patch.object(evaluation,"_read_labels") as labels:
            with self.assertRaises(ValueError):
                evaluation.evaluate_frozen_predictions(prediction_path="absent",freeze_path="absent",
                    label_mapping_path="must-not-open",registry_path="absent",registry_sha256="0"*64)
            labels.assert_not_called()

    def test_prediction_schema_excludes_true_label_and_needs_all_directions(self):
        self.assertNotIn("true_label",inference.PREDICTION_FIELDS)
        self.assertEqual(len(inference.PREDICTION_FIELDS),9)
        task=inference.expected_training_tasks()[0]
        with self.assertRaises(ValueError): inference._complete_coverage({}, {}, {task["training_id"]:task})

    def _prediction_fixture(self, root, complete=False):
        """Full protocol identities; no signal files or executable checkpoints."""
        root = Path(root)
        artifact = root / "synthetic-checkpoint.bin"
        artifact.write_bytes(b"not executable: checkpoint tests are separate")
        normalizer = root / "synthetic-normalization.json"
        normalizer.write_text("{}", encoding="utf-8")
        tasks = inference.expected_training_tasks()
        for task in tasks:
            task.update(best={"path": artifact.name, "sha256": data.sha256(artifact)},
                        last={"path": artifact.name, "sha256": data.sha256(artifact)},
                        normalization={"path": normalizer.name, "sha256": data.sha256(normalizer)},
                        config_sha256="a" * 64)
        registry = root / "training_registry.json"
        # Only heavyweight checkpoint validation is isolated. The exact 300-task
        # registry schema, prediction parser and full-coverage logic run normally.
        with patch.object(inference, "_verify_registry_artifacts"):
            registry_sha = inference.freeze_training_registry(registry, tasks)
        anonymous, labels, original = [], [], {}
        by_frequency = {}
        for frequency in inference.FREQUENCIES:
            current, record_ids = [], {}
            for source in synthetic_rows(frequency):
                record = record_ids.setdefault(source["record_id"], uuid.uuid4().hex)
                row = {"window_id": uuid.uuid4().hex, "anonymous_record_id": record,
                       "block_id": source["block_id"], "set_frequency_hz": frequency}
                current.append(row)
                labels.append({**row, "class_id": source["class_id"]})
                original[row["window_id"]] = source
            by_frequency[frequency] = current
            anonymous.extend(current)
        prediction = root / "predictions.jsonl"
        freeze = root / "predictions_frozen.json"
        label_path = root / "private_labels.json"
        label_path.write_text(json.dumps({"schema": "HUST-E1-score-labels-v1", "windows": labels,
                                          "source_windows": original}), encoding="utf-8")
        inference.bind_prediction_inputs(prediction, {"view_sha256": "b" * 64, "array_sha256": "c" * 64},
                                         anonymous, registry_sha)

        def generate():
            for task in tasks:
                for evaluation_id in ("SOURCE-HOLDOUT", *[f"TARGET-T{f:02d}" for f in inference.FREQUENCIES
                                                           if f != task["source_frequency"]]):
                    frequency = inference.evaluation_frequency(task, evaluation_id)
                    for row in by_frequency[frequency]:
                        if evaluation_id == "SOURCE-HOLDOUT" and row["block_id"] != task["fold"] - 1:
                            continue
                        source = original[row["window_id"]]
                        label, index = source["class_id"], source["window_start"] // 2048
                        if task["model_type"] == "VIB":
                            correct = frequency == 5 or index % 4 != 0
                        elif task["model_type"] == "ACOUSTIC":
                            correct = frequency != 5 and index % 4 == 0
                        else:
                            correct = index % 2 == 0
                        predicted = label if correct else (label + 1) % 6
                        logits = [0] * 6
                        logits[predicted] = 1
                        yield {"training_id": task["training_id"], "evaluation_id": evaluation_id,
                               "anonymous_record_id": row["anonymous_record_id"], "block_id": row["block_id"],
                               "window_id": row["window_id"], "predicted_label": predicted, "logits": logits,
                               "checkpoint_sha256": task["best"]["sha256"],
                               "normalization_sha256": task["normalization"]["sha256"]}

        def write_predictions(all_evaluations):
            with prediction.open("w", encoding="utf-8") as handle:
                for index, row in enumerate(generate()):
                    if not all_evaluations and index == 96:
                        break
                    handle.write(json.dumps(row, separators=(",", ":")) + "\n")
        write_predictions(complete)
        return {"prediction_path": prediction, "freeze_path": freeze, "label_mapping_path": label_path,
                "registry_path": registry, "registry_sha256": registry_sha,
                "write_predictions": write_predictions, "generate": generate, "anonymous": anonymous}

    def test_full_300_model_1200_evaluation_freeze_score_and_tamper_gates(self):
        with tempfile.TemporaryDirectory(prefix="hust_e1_synthetic_full_") as temporary:
            fixture = self._prediction_fixture(temporary)
            freeze_args = {k: fixture[k] for k in ("registry_path", "registry_sha256", "prediction_path", "freeze_path")}
            score_args = {**freeze_args, "label_mapping_path": fixture["label_mapping_path"]}
            with patch.object(inference, "_verify_registry_artifacts"), \
                 patch.object(evaluation, "_read_labels") as labels:
                with self.assertRaisesRegex(ValueError, "evaluations must be complete"):
                    inference.freeze_predictions(**freeze_args)
                self.assertFalse(fixture["freeze_path"].exists())
                with self.assertRaises((ValueError, FileNotFoundError)):
                    evaluation.evaluate_frozen_predictions(**score_args)
                labels.assert_not_called()
            fixture["write_predictions"](True)
            # No model or waveform API is allowed in this positive offline test.
            with patch.object(inference, "_verify_registry_artifacts", side_effect=AssertionError("Stage B cannot reopen last")) as artifacts, \
                 patch.object(torch, "load", side_effect=AssertionError("No checkpoint load")) as checkpoint_load, \
                 patch.object(np, "load", side_effect=AssertionError("No signal load")) as signal_load, \
                 patch.object(models, "build_model", side_effect=AssertionError("No inference")) as build_model:
                frozen = inference.freeze_predictions(**freeze_args)
                self.assertEqual((frozen["evaluation_count"], frozen["row_count"]), (1200, 460800))
                result = evaluation.evaluate_frozen_predictions(**score_args)
                artifacts.assert_not_called()
                checkpoint_load.assert_not_called(); signal_load.assert_not_called(); build_model.assert_not_called()
            self.assertEqual(result["counts"], {"models": 300, "evaluations": 1200,
                             "prediction_rows": 460800, "unique_anonymous_windows": 1920, "physical_records": 24})
            expected_lengths = {"evaluations": 1200, "target_blocks": 4500, "source_oof": 60,
                                "pairs_per_fold_seed": 900, "gamma_per_seed_oof": 180,
                                "models_five_seed_per_fold": 240, "models_five_fold_mean_and_range": 48,
                                "models_per_seed_fold_mean": 240, "models_five_seed_stability": 48,
                                "pairs_five_seed_per_fold": 180, "pairs_five_fold_mean_and_range": 36,
                                "five_seed_stability": 36}
            for name, count in expected_lengths.items():
                self.assertEqual(len(result[name]), count, name)
            expected_gamma = {"V-A": -.5, "VA-V": .25, "VA-A": -.25}
            for row in result["gamma_per_seed_oof"]:
                self.assertTrue(row["exact_equivalence"])
                self.assertEqual(row["gamma_fold_mean"], row["gamma_from_oof"])
                if row["source_frequency"] == 5:
                    self.assertEqual(row["gamma_fold_mean"], [expected_gamma[row["pair"]]] * 6)
            self.assertTrue(all(row["totals"] == [80] * 6 for row in result["source_oof"]))
            self.assertTrue(all(row["totals"] == [16] * 6 for row in result["target_blocks"]))
            with self.assertRaisesRegex(ValueError, "already frozen"):
                inference.append_predictions(fixture["prediction_path"], [next(fixture["generate"]())],
                    registry_path=fixture["registry_path"], registry_sha256=fixture["registry_sha256"],
                    freeze_path=fixture["freeze_path"])
            # Both hashes must be checked before opening labels, even when the
            # altered JSON remains syntactically readable.
            for path in (fixture["prediction_path"], Path(temporary) / "prediction_inputs.json"):
                previous_length = path.stat().st_size
                with path.open("ab") as handle:
                    handle.write(b" \n")
                with patch.object(evaluation, "_read_labels") as labels:
                    with self.assertRaisesRegex(ValueError, "SHA256 differs"):
                        evaluation.evaluate_frozen_predictions(**score_args)
                    labels.assert_not_called()
                with path.open("r+b") as handle:
                    handle.truncate(previous_length)

    def test_true_label_injected_append_leaves_no_output_file(self):
        with tempfile.TemporaryDirectory(prefix="hust_e1_synthetic_reject_") as temporary:
            fixture = self._prediction_fixture(temporary)
            incoming = []
            for index, row in enumerate(fixture["generate"]()):
                if index == 96:
                    break
                incoming.append(row)
            incoming[0]["true_label"] = 0
            output = Path(temporary) / "rejected_predictions.jsonl"
            with self.assertRaisesRegex(ValueError, "only the approved fields"):
                inference.append_predictions(output, incoming, registry_path=fixture["registry_path"],
                    registry_sha256=fixture["registry_sha256"], freeze_path=fixture["freeze_path"])
            self.assertFalse(output.exists())
            self.assertFalse(output.with_suffix(".jsonl.lock").exists())

    def test_private_source_window_provenance_is_required_and_checked(self):
        with tempfile.TemporaryDirectory(prefix="hust_e1_synthetic_provenance_") as temporary:
            fixture = self._prediction_fixture(temporary)
            path = fixture["label_mapping_path"]
            original = json.loads(path.read_text(encoding="utf-8"))
            identities = {r["window_id"]: (r["anonymous_record_id"], r["block_id"], r["set_frequency_hz"])
                          for r in fixture["anonymous"]}
            self.assertEqual(len(evaluation._read_labels(path, identities)), 1920)
            first = next(iter(original["source_windows"]))
            for field, invalid in (("window_start", 1), ("raw_file_sha256", "not-a-digest"), ("class_id", 6)):
                corrupt = copy.deepcopy(original)
                corrupt["source_windows"][first][field] = invalid
                path.write_text(json.dumps(corrupt), encoding="utf-8")
                with self.assertRaises(ValueError):
                    evaluation._read_labels(path, identities)
            corrupt = copy.deepcopy(original)
            del corrupt["source_windows"]
            path.write_text(json.dumps(corrupt), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "scoring mapping"):
                evaluation._read_labels(path, identities)

    def test_prediction_input_binding_rejects_changed_signal_view_and_partial_view(self):
        with tempfile.TemporaryDirectory(prefix="hust_e1_synthetic_binding_") as temporary:
            fixture = self._prediction_fixture(temporary)
            lineage = {"view_sha256": "b" * 64, "array_sha256": "c" * 64}
            bound = inference.bind_prediction_inputs(fixture["prediction_path"], lineage,
                        fixture["anonymous"], fixture["registry_sha256"])
            self.assertEqual(bound, data.sha256(Path(temporary) / "prediction_inputs.json"))
            for field in ("view_sha256", "array_sha256"):
                with self.assertRaisesRegex(ValueError, "changed across predictions"):
                    inference.bind_prediction_inputs(fixture["prediction_path"], {**lineage, field: "d" * 64},
                        fixture["anonymous"], fixture["registry_sha256"])
            with self.assertRaisesRegex(ValueError, "full 1920-window"):
                inference.bind_prediction_inputs(fixture["prediction_path"], lineage,
                        fixture["anonymous"][:480], fixture["registry_sha256"])

    def test_checkpoint_rejects_unapproved_fused_sgd_setting(self):
        task = inference.expected_training_tasks()[0]
        task.update(config_sha256="a" * 64, normalization={"sha256": "b" * 64})
        group = {"params": [0], "lr": .001, "momentum": .9, "weight_decay": .0001, "dampening": 0,
                 "nesterov": False, "maximize": False, "foreach": None, "differentiable": False, "fused": True}
        checkpoint = {"schema": "HUST-E1-checkpoint-v1", **task, "epoch": 1, "optimizer_updates": 18,
                      "normalization_sha256": "b" * 64, "model_state_dict": {"synthetic": torch.ones(1)},
                      "optimizer_state_dict": {"state": {0: {"momentum_buffer": torch.ones(1)}}, "param_groups": [group]},
                      "lineage": {}, "model_provenance": {}, "git_commit": "0" * 40, "code_sha256": {},
                      "environment": {}, "best_epoch": 1, "stale_epochs": 0, "development": {}}
        stream = io.BytesIO()
        torch.save(checkpoint, stream)
        payload = stream.getvalue()
        task["best"] = {"sha256": hashlib.sha256(payload).hexdigest()}
        with patch.object(Path, "read_bytes", return_value=payload):
            with self.assertRaisesRegex(ValueError, "SGD settings differ"):
                inference._checkpoint(Path("synthetic-memory-only.pt"), task, "best")


class GPUAcceptanceTests(unittest.TestCase):
    """Real MBGM structures, artificial signals, strict CUDA only; no CPU fallback."""

    stress_results = []
    resume_results = []

    @classmethod
    def setUpClass(cls):
        # This must precede the first CUDA context, including model allocation.
        cls.numeric_settings = training.configure_numerics()
        if not torch.cuda.is_available():
            raise AssertionError("E1_0D_BLOCKED: CUDA is required for GPU acceptance; CPU is not a substitute")
        torch.set_num_threads(1)
        cls.device = torch.device("cuda")
        cls.config, cls.config_hash = training.load_config(training.CONFIG_PATH)
        rows = synthetic_rows(5)
        cls.train_rows = [r for r in rows if r["block_id"] in (2, 3, 4)]
        cls.dev_rows = [r for r in rows if r["block_id"] == 1]
        rng = np.random.default_rng(1707)
        train_values = rng.normal(size=(288, 2048, 4))
        dev_values = rng.normal(size=(96, 2048, 4))
        # Deliberately artificial, reproducible class-related time-domain modes.
        time_axis = np.arange(2048, dtype=np.float64) / 2048
        for values, metadata in ((train_values, cls.train_rows), (dev_values, cls.dev_rows)):
            for index, row in enumerate(metadata):
                mode = np.sin(2 * np.pi * (row["class_id"] + 2) * time_axis)
                values[index] += mode[:, None] * np.array([.2, .3, .4, .5])
        cls.stats = data.fit_normalization(train_values, cls.train_rows, 5, 1)
        cls.source = data.HUSTTrainingDataset(data.apply_normalization(train_values, cls.stats), cls.train_rows)
        cls.development = data.HUSTTrainingDataset(data.apply_normalization(dev_values, cls.stats), cls.dev_rows)
        cls.normalization_hash = hashlib.sha256(data.canonical_bytes(cls.stats)).hexdigest()
        cls.manifest_hash = data.membership_sha256(cls.train_rows + cls.dev_rows)
        cls.code_identity = training._code_identity()

    def setUp(self):
        torch.cuda.synchronize()
        torch.cuda.empty_cache()
        self.cuda_baseline = torch.cuda.memory_allocated()

    def tearDown(self):
        import gc
        gc.collect()
        torch.cuda.synchronize()
        torch.cuda.empty_cache()
        before_clear = torch.cuda.memory_allocated()
        # Pinned PyTorch 2.4.1 retains cuBLAS workspaces after all tensors die.
        # Clear that library cache separately; keep the original zero-leak
        # assertion, so a surviving model/tensor still fails acceptance.
        if before_clear > self.cuda_baseline:
            clear_workspaces = getattr(torch._C, "_cuda_clearCublasWorkspaces", None)
            self.assertTrue(callable(clear_workspaces), "Cannot verify persistent cuBLAS workspace cleanup")
            clear_workspaces()
            torch.cuda.synchronize()
            torch.cuda.empty_cache()
            print("HUST_E1_GPU_WORKSPACE_CLEANUP " + json.dumps({
                "allocated_before_clear_bytes": before_clear,
                "allocated_after_clear_bytes": torch.cuda.memory_allocated(),
                "baseline_bytes": self.cuda_baseline,
                "released_library_workspace_bytes": before_clear - torch.cuda.memory_allocated()}, sort_keys=True), flush=True)
        self.assertLessEqual(torch.cuda.memory_allocated(), self.cuda_baseline,
                             "A GPU model/optimizer/tensor survived the acceptance test")

    @staticmethod
    def _cpu_tree(value):
        if isinstance(value, torch.Tensor):
            return value.detach().cpu().clone()
        if isinstance(value, dict):
            return {key: GPUAcceptanceTests._cpu_tree(item) for key, item in value.items()}
        if isinstance(value, list):
            return [GPUAcceptanceTests._cpu_tree(item) for item in value]
        if isinstance(value, tuple):
            return tuple(GPUAcceptanceTests._cpu_tree(item) for item in value)
        return copy.deepcopy(value)

    def _assert_exact_tree(self, left, right, prefix="state"):
        if isinstance(left, torch.Tensor):
            self.assertIsInstance(right, torch.Tensor, prefix)
            self.assertEqual((left.dtype, tuple(left.shape)), (right.dtype, tuple(right.shape)), prefix)
            difference = 0.0 if torch.equal(left, right) else float((left.to(torch.float64) - right.to(torch.float64)).abs().max())
            self.assertTrue(torch.equal(left, right), f"{prefix}: not bitwise equal; max_abs_difference={difference}")
        elif isinstance(left, dict):
            self.assertEqual(set(left), set(right), prefix)
            for key in left:
                self._assert_exact_tree(left[key], right[key], prefix + "." + str(key))
        elif isinstance(left, (list, tuple)):
            self.assertIs(type(left), type(right), prefix)
            self.assertEqual(len(left), len(right), prefix)
            for index, (a, b) in enumerate(zip(left, right)):
                self._assert_exact_tree(a, b, prefix + f"[{index}]")
        else:
            self.assertEqual(left, right, prefix)

    def _loaders(self, epoch):
        order = training.epoch_order(288, 5, 1, 0, epoch)
        train_loader = DataLoader(self.source, batch_size=16, sampler=order, drop_last=False, num_workers=0,
                                  generator=torch.Generator().manual_seed(2100 + epoch))
        dev_loader = DataLoader(self.development, batch_size=16, shuffle=False, drop_last=False, num_workers=0,
                                generator=torch.Generator().manual_seed(3100 + epoch))
        return train_loader, dev_loader, order

    @staticmethod
    def _bn_state(model):
        return {name: value.detach().cpu().clone() for name, value in model.named_buffers()
                if name.endswith(("running_mean", "running_var", "num_batches_tracked"))}

    def _metadata(self, model):
        return {"training_id": inference.training_id(5, 1, model.model_type, 0), "model_type": model.model_type,
                "source_frequency": 5, "fold": 1, "seed": 0, "config_sha256": self.config_hash,
                "normalization_sha256": self.normalization_hash, "source_data_manifest_sha256": self.manifest_hash,
                "lineage": {"source_frequency_hz": 5, "fold": 1, "bundle_sha256": self.manifest_hash,
                            "normalization_sha256": self.normalization_hash,
                            "training_membership_sha256": data.membership_sha256(self.train_rows),
                            "input_access": [{"role": "train", "path": "synthetic-memory://train", "sha256": self.manifest_hash},
                                             {"role": "development", "path": "synthetic-memory://development", "sha256": self.manifest_hash}]},
                "model_provenance": model.provenance, **self.code_identity,
                "environment": {"device": "cuda", "synthetic": True, "numeric_settings": self.numeric_settings}}

    def _stress_model(self, model_type):
        import gc
        import time
        import weakref
        training.seed_everything(0)
        torch.cuda.reset_peak_memory_stats()
        model = models.build_model(model_type, MBGM).to(self.device)
        optimizer = training.make_optimizer(model, self.config)
        before_parameters = {name: value.detach().cpu().clone() for name, value in model.named_parameters()
                             if value.requires_grad}
        before_bn = self._bn_state(model)
        dropout_modes, handles, gradient_groups = [], [], set()
        for name, module in model.named_modules():
            if isinstance(module, nn.Dropout) and ".freq_net." not in name:
                handles.append(module.register_forward_hook(lambda layer, args, output: dropout_modes.append(layer.training)))
        branches = [name for name in ("vibration_encoder", "acoustic_encoder") if getattr(model, name) is not None]
        steps = 0
        bound_step = optimizer.step

        def checked_step(*args, **kwargs):
            nonlocal steps
            for name, parameter in model.named_parameters():
                if ".freq_net." in name:
                    self.assertFalse(parameter.requires_grad, name)
                    self.assertIsNone(parameter.grad, name)
                elif parameter.requires_grad:
                    self.assertIsNotNone(parameter.grad, name)
                    self.assertTrue(torch.isfinite(parameter.grad).all().item(), name)
                    if parameter.grad.abs().max().item() > 0:
                        if name.startswith("head."):
                            gradient_groups.add("head")
                        for branch in branches:
                            for part in ("time_net", "fusion"):
                                if name.startswith(branch + "." + part + "."):
                                    gradient_groups.add(branch + "." + part)
            result = bound_step(*args, **kwargs)
            steps += 1
            return result

        train_loader, dev_loader, _ = self._loaders(1)
        try:
            torch.cuda.synchronize()
            start = time.perf_counter()
            with patch.object(optimizer, "step", side_effect=checked_step):
                train = training.run_epoch(model, train_loader, self.device, optimizer)
            torch.cuda.synchronize()
            train_wall = time.perf_counter() - start
            self.assertEqual((train["updates"], train["windows"], train["totals"], steps), (18, 288, [48] * 6, 18))
            self.assertTrue(np.isfinite(train["loss"]))
            after_bn = self._bn_state(model)
            active_bn = [name for name in before_bn if ".freq_net." not in name]
            self.assertTrue(active_bn, "No active BatchNorm buffers found")
            self.assertTrue(any(not torch.equal(before_bn[name], after_bn[name]) for name in active_bn))
            for name in before_bn:
                if ".freq_net." in name:
                    self.assertTrue(torch.equal(before_bn[name], after_bn[name]), name)
                elif name.endswith("num_batches_tracked"):
                    self.assertEqual(int(after_bn[name] - before_bn[name]), 18, name)
            parameters = dict(model.named_parameters())
            self.assertTrue(any(not torch.equal(value, parameters[name].detach().cpu()) for name, value in before_parameters.items()))
            self.assertTrue(all(torch.isfinite(value).all().item() for value in model.parameters()))
            self.assertEqual(gradient_groups, {"head", *[branch + "." + part for branch in branches for part in ("time_net", "fusion")]})
            self.assertTrue(dropout_modes and all(dropout_modes), "Active Dropout did not run in train mode")
            training_dropout_calls = len(dropout_modes)
            start = time.perf_counter()
            development = training.run_epoch(model, dev_loader, self.device)
            torch.cuda.synchronize()
            dev_wall = time.perf_counter() - start
            self.assertEqual((development["updates"], development["windows"], development["totals"]), (0, 96, [16] * 6))
            self.assertTrue(np.isfinite(development["loss"]))
            self._assert_exact_tree(after_bn, self._bn_state(model), "eval_BatchNorm")
            self.assertGreater(len(dropout_modes), training_dropout_calls)
            self.assertFalse(any(dropout_modes[training_dropout_calls:]), "Dropout was active during development")
            record = {"model_type": model_type, "updates": steps, "train_epoch_wall_seconds": train_wall,
                      "dev_wall_seconds": dev_wall, "peak_allocated_bytes": torch.cuda.max_memory_allocated(),
                      "peak_reserved_bytes": torch.cuda.max_memory_reserved(),
                      "measurement_scope": "Synthetic complete epoch and development; includes gradient assertions"}
            type(self).stress_results.append(record)
            print("HUST_E1_GPU_STRESS " + json.dumps(record, sort_keys=True), flush=True)
        finally:
            for handle in handles:
                handle.remove()
            # The captured bound step would otherwise keep the optimizer alive.
            model_ref, optimizer_ref = weakref.ref(model), weakref.ref(optimizer)
            del bound_step, optimizer, model
            gc.collect()
            self.assertIsNone(model_ref(), "Stress model survived release")
            self.assertIsNone(optimizer_ref(), "Stress optimizer survived release")
            torch.cuda.empty_cache()

    def _run_epochs(self, model, optimizer, selection, metadata, start_epoch, end_epoch, directory,
                    best_development=None):
        from fractions import Fraction
        records, last = [], None
        for epoch in range(start_epoch, end_epoch + 1):
            loader, dev_loader, order = self._loaders(epoch)
            train = training.run_epoch(model, loader, self.device, optimizer)
            dev = training.run_epoch(model, dev_loader, self.device)
            self.assertEqual((train["updates"], train["windows"], dev["windows"]), (18, 288, 96))
            score = sum(Fraction(h, n) for h, n in zip(dev["correct"], dev["totals"])) / 6
            improved = selection.observe(epoch, score)
            if improved:
                best_development = copy.deepcopy(dev)
            record = {"epoch": epoch, "train_loss": train["loss"], "dev_loss": dev["loss"],
                      "dev_macro_recall": dev["macro_recall"], "updates": 18,
                      "order_sha": hashlib.sha256(np.asarray(order, dtype="<i8").tobytes()).hexdigest()}
            records.append(record)
            last = training.make_checkpoint(model=model, optimizer=optimizer, selection=selection, epoch=epoch,
                updates=epoch * 18, metadata=metadata, development=dev,
                best_development=best_development, epoch_record=record)
            training.save_checkpoint(Path(directory) / "last.pt", last)
            if improved:
                best = dict(last)
                best["checkpoint_kind"] = "best"
                training.save_checkpoint(Path(directory) / "best.pt", best)
        return self._cpu_tree(last), records, best_development

    def _resume_model(self, model_type):
        import gc
        import weakref
        with tempfile.TemporaryDirectory(prefix="hust_e1_gpu_resume_") as temporary:
            root = Path(temporary)
            continuous, interrupted = root / "continuous", root / "interrupted"
            continuous.mkdir(); interrupted.mkdir()
            training.seed_everything(0)
            model = models.build_model(model_type, MBGM).to(self.device)
            optimizer = training.make_optimizer(model, self.config)
            metadata = self._metadata(model)
            selection = training.EpochSelection(20, 20)
            expected, expected_records, _ = self._run_epochs(model, optimizer, selection, metadata, 1, 3, continuous)
            expected_best = torch.load(continuous / "best.pt", map_location="cpu", weights_only=True)
            model_ref, optimizer_ref = weakref.ref(model), weakref.ref(optimizer)
            del model, optimizer, selection
            gc.collect(); torch.cuda.synchronize(); torch.cuda.empty_cache()
            self.assertIsNone(model_ref()); self.assertIsNone(optimizer_ref())

            training.seed_everything(0)
            model = models.build_model(model_type, MBGM).to(self.device)
            optimizer = training.make_optimizer(model, self.config)
            selection = training.EpochSelection(20, 20)
            _, first_records, _ = self._run_epochs(model, optimizer, selection, metadata, 1, 1, interrupted)
            digest = data.sha256(interrupted / "last.pt")
            model_ref, optimizer_ref = weakref.ref(model), weakref.ref(optimizer)
            del model, optimizer, selection
            gc.collect(); torch.cuda.synchronize(); torch.cuda.empty_cache()
            self.assertIsNone(model_ref()); self.assertIsNone(optimizer_ref())

            # Reinitialization consumes RNG; the production restore helper must
            # restore RNG only after loading model, optimizer and selection.
            model = models.build_model(model_type, MBGM).to(self.device)
            optimizer = training.make_optimizer(model, self.config)
            selection = training.EpochSelection(20, 20)
            checkpoint = training.restore_checkpoint(interrupted / "last.pt", model, optimizer, digest,
                expected_metadata=metadata, selection=selection, restore_rng=True, require_last=True)
            self.assertEqual(checkpoint["completed_epoch"], 1)
            self.assertEqual(checkpoint["total_update_count"], 18)
            actual, remaining_records, _ = self._run_epochs(model, optimizer, selection, metadata, 2, 3, interrupted,
                                                          best_development=checkpoint["best_development"])
            actual_best = torch.load(interrupted / "best.pt", map_location="cpu", weights_only=True)
            self._assert_exact_tree(expected, actual, "last_checkpoint")
            self._assert_exact_tree(expected_best, actual_best, "best_checkpoint")
            self._assert_exact_tree(expected_records, first_records + remaining_records, "epoch_logs")
            self.assertEqual((actual["completed_epoch"], actual["total_update_count"]), (3, 54))
            record = {"model_type": model_type, "continuous_epochs": 3, "interrupted_epochs": [1, 2],
                      "updates": 54, "model_optimizer_bn_rng_selection_logs_bitwise_equal": True,
                      "maximum_absolute_difference": 0.0, "full_model_optimizer_release_verified": True}
            type(self).resume_results.append(record)
            print("HUST_E1_GPU_RESUME " + json.dumps(record, sort_keys=True), flush=True)
            del checkpoint, model, optimizer, selection
            gc.collect(); torch.cuda.synchronize(); torch.cuda.empty_cache()
        self.assertFalse(root.exists(), "Synthetic checkpoint temporary directory was not cleaned")

    def test_00_strict_numeric_configuration_precedes_cuda_and_is_effective(self):
        import subprocess
        import sys
        script = "\n".join([
            "import os", "os.environ.pop('CUBLAS_WORKSPACE_CONFIG', None)",
            "import torch", "assert not torch.cuda.is_initialized()",
            "from src.S01_Package import hust_e1_training as t", "t.configure_numerics()",
            "assert not torch.cuda.is_initialized()", "assert os.environ['CUBLAS_WORKSPACE_CONFIG'] == ':4096:8'",
            "assert torch.backends.cudnn.deterministic and not torch.backends.cudnn.benchmark",
            "assert not torch.backends.cudnn.allow_tf32 and not torch.backends.cuda.matmul.allow_tf32",
            "assert torch.are_deterministic_algorithms_enabled()", "print('pre_context_numeric_configuration_OK')"])
        result = subprocess.run([sys.executable, "-B", "-c", script], check=True, capture_output=True, text=True,
                                cwd=Path(__file__).resolve().parents[2])
        self.assertIn("pre_context_numeric_configuration_OK", result.stdout)
        self.assertEqual(os.environ.get("CUBLAS_WORKSPACE_CONFIG"), ":4096:8")
        self.assertTrue(torch.backends.cudnn.deterministic)
        self.assertFalse(torch.backends.cudnn.benchmark)
        self.assertFalse(torch.backends.cudnn.allow_tf32)
        self.assertFalse(torch.backends.cuda.matmul.allow_tf32)
        self.assertTrue(torch.are_deterministic_algorithms_enabled())
        self.assertFalse(torch.is_deterministic_algorithms_warn_only_enabled())
        self.assertFalse(torch.is_autocast_enabled())
        self.assertEqual(self.source.values.dtype, np.dtype("float32"))
        self.assertEqual(self.development.values.dtype, np.dtype("float32"))
        print("HUST_E1_GPU_NUMERICS " + json.dumps(self.numeric_settings, sort_keys=True), flush=True)

    def test_01_vibration_complete_gpu_epoch(self):
        self._stress_model("VIB")

    def test_02_acoustic_complete_gpu_epoch(self):
        self._stress_model("ACOUSTIC")

    def test_03_va_complete_gpu_epoch(self):
        self._stress_model("VA")

    def test_04_vibration_gpu_epoch_boundary_resume_is_bitwise_exact(self):
        self._resume_model("VIB")

    def test_05_acoustic_gpu_epoch_boundary_resume_is_bitwise_exact(self):
        self._resume_model("ACOUSTIC")

    def test_06_va_gpu_epoch_boundary_resume_is_bitwise_exact(self):
        self._resume_model("VA")


class SerialExecutionTests(unittest.TestCase):
    def test_training_and_evaluation_order_has_300_and_1200_unique_identities(self):
        tasks = inference.expected_training_tasks()
        expected = [(frequency, fold, seed, model)
                    for frequency in (5, 10, 20, 30) for fold in range(1, 6)
                    for seed in range(5) for model in ("VIB", "ACOUSTIC", "VA")]
        self.assertEqual([(task["source_frequency"], task["fold"], task["seed"], task["model_type"])
                          for task in tasks], expected)
        self.assertEqual(len({task["training_id"] for task in tasks}), 300)
        evaluations = inference.expected_evaluation_tasks()
        self.assertEqual(len(evaluations), 1200)
        self.assertEqual(len({(task["training_id"], task["evaluation_id"]) for task in evaluations}), 1200)
        for offset, task in enumerate(tasks):
            group = evaluations[offset * 4:(offset + 1) * 4]
            self.assertEqual(group[0]["evaluation_id"], "SOURCE-HOLDOUT")
            self.assertEqual([item["target_frequency"] for item in group[1:]],
                             [frequency for frequency in (5, 10, 20, 30)
                              if frequency != task["source_frequency"]])
            self.assertTrue(all(item["training_id"] == task["training_id"] for item in group))

    def test_executor_delegates_validated_skip_and_resume_in_fixed_serial_order(self):
        tasks = inference.expected_training_tasks()
        calls, resolved = [], []
        with tempfile.TemporaryDirectory(prefix="hust_e1_serial_") as temporary:
            root = Path(temporary)
            for task in tasks[:2]:
                directory = root / "checkpoints" / task["training_id"]
                directory.mkdir(parents=True)
                (directory / "last.pt").write_bytes(b"synthetic executor sentinel, never deserialized")

            def resolver(identity):
                resolved.append(identity["training_id"])
                return {"training_bundle": root / "prepared/training_bundle.json",
                        "normalization_path": root / "prepared/normalization.json"}

            def fake_train(**kwargs):
                calls.append(kwargs)
                identity = inference.training_id(kwargs["source_frequency"], kwargs["fold"],
                                                  kwargs["model_type"], kwargs["seed"])
                return {"training_id": identity, "skipped_completed": identity == tasks[0]["training_id"],
                        "resumed": kwargs["resume"]}

            with patch.object(training, "train_task", side_effect=fake_train), \
                 patch.object(torch.cuda, "is_available", return_value=False), \
                 patch("gc.collect", return_value=0):
                results = training.run_serial_tasks(config_path=training.CONFIG_PATH, run_root=root,
                    mbgm_root=MBGM, bundle_resolver=resolver, device="cpu")
            self.assertEqual(resolved, [task["training_id"] for task in tasks])
            self.assertEqual([result["training_id"] for result in results], resolved)
            self.assertTrue(results[0]["skipped_completed"])
            self.assertEqual([call["resume"] for call in calls], [True, True] + [False] * 298)
            for call, expected in zip(calls, tasks):
                self.assertEqual((call["source_frequency"], call["fold"], call["seed"], call["model_type"]),
                                 (expected["source_frequency"], expected["fold"], expected["seed"], expected["model_type"]))
                self.assertEqual(call["training_bundle"], root / "prepared/training_bundle.json")
                self.assertEqual(call["normalization_path"], root / "prepared/normalization.json")
                self.assertEqual(call["device"], "cpu")
        self.assertFalse(Path(temporary).exists())

    def test_executor_rejects_partial_task_without_a_committed_last_before_training(self):
        task = inference.expected_training_tasks()[0]
        with tempfile.TemporaryDirectory(prefix="hust_e1_serial_") as temporary:
            root = Path(temporary)
            (root / "checkpoints" / task["training_id"]).mkdir(parents=True)
            resolver = unittest.mock.Mock(return_value={"training_bundle": "unused", "normalization_path": "unused"})
            with patch.object(training, "train_task") as train, \
                 patch.object(torch.cuda, "is_available", return_value=False):
                with self.assertRaises(ValueError):
                    training.run_serial_tasks(config_path=training.CONFIG_PATH, run_root=root,
                        mbgm_root=MBGM, bundle_resolver=resolver, device="cpu")
                train.assert_not_called()
        self.assertFalse(Path(temporary).exists())

    def test_serial_lock_is_reentrant_only_for_the_owner_and_excludes_another_thread(self):
        import threading

        with tempfile.TemporaryDirectory(prefix="hust_e1_serial_") as temporary:
            root, results = Path(temporary), []

            def contender():
                try:
                    with training._serial_lock(root):
                        results.append("entered")
                except OSError:
                    results.append("blocked")

            with training._serial_lock(root):
                with training._serial_lock(root):
                    worker = threading.Thread(target=contender)
                    worker.start()
                    worker.join(timeout=5)
                    self.assertFalse(worker.is_alive())
                    self.assertEqual(results, ["blocked"])
            with training._serial_lock(root):
                results.append("reacquired")
            self.assertEqual(results, ["blocked", "reacquired"])
        self.assertFalse(Path(temporary).exists())

    @staticmethod
    def _input_index(root):
        groups = []
        for frequency in (5, 10, 20, 30):
            for fold in range(1, 6):
                group = {"source_frequency": frequency, "fold": fold}
                for role, name in (("training_bundle", "training_bundle.json"), ("normalization", "normalization.json")):
                    path = root / "inputs" / f"S{frequency:02d}" / f"F{fold:02d}" / name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(b"{}")
                    group[role] = {"path": path.relative_to(root).as_posix(), "sha256": data.sha256(path)}
                groups.append(group)
        index = {"schema": "HUST-E1-input-index-v1", "groups": groups}
        path = root / "inputs-index.json"
        path.write_bytes(data.canonical_bytes(index))
        return path, index

    def test_input_index_reads_only_its_selected_group_and_detects_metadata_tampering(self):
        from src.S03_Scripts import hust_e1 as cli

        with tempfile.TemporaryDirectory(prefix="hust_e1_index_") as temporary:
            root = Path(temporary)
            index_path, _ = self._input_index(root)
            index_hash, original, reads = data.sha256(index_path), Path.read_bytes, []

            def tracked(path):
                reads.append(path)
                return original(path)

            with patch.object(Path, "read_bytes", autospec=True, side_effect=tracked):
                resolver = cli.load_inputs_index(index_path, index_hash, root)
                self.assertEqual(reads, [index_path])
                selected = resolver({"source_frequency": 5, "fold": 1})
                self.assertEqual(reads[1:], [selected["training_bundle"], selected["normalization_path"]])
            selected["normalization_path"].write_bytes(b"{\"synthetic_changed\":true}")
            with self.assertRaises(ValueError):
                resolver({"source_frequency": 5, "fold": 1})
        self.assertFalse(Path(temporary).exists())

    def test_bad_index_hash_and_escaping_or_array_paths_fail_before_group_file_reads(self):
        from src.S03_Scripts import hust_e1 as cli

        with tempfile.TemporaryDirectory(prefix="hust_e1_index_") as temporary:
            root = Path(temporary)
            index_path, index = self._input_index(root)
            with patch.object(cli.json, "loads", side_effect=AssertionError("Decoded before SHA verification")):
                with self.assertRaises(ValueError):
                    cli.load_inputs_index(index_path, "0" * 64, root)
            original = Path.read_bytes
            for name in ("../training_bundle.json", "inputs/source_train.npy", "C:/private/training_bundle.json"):
                candidate = copy.deepcopy(index)
                candidate["groups"][0]["training_bundle"]["path"] = name
                index_path.write_bytes(data.canonical_bytes(candidate))
                digest, reads = data.sha256(index_path), []

                def tracked(path):
                    reads.append(path)
                    return original(path)

                with self.subTest(path=name), patch.object(Path, "read_bytes", autospec=True, side_effect=tracked):
                    with self.assertRaises(ValueError):
                        cli.load_inputs_index(index_path, digest, root)
                    self.assertEqual(reads, [index_path])
        self.assertFalse(Path(temporary).exists())


class TaskRecoveryTests(unittest.TestCase):
    """Exercise production task transactions with a tiny artificial model."""

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="hust_e1_recovery_")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.run = self.root / "run"
        inputs = self.run / "inputs"
        inputs.mkdir(parents=True)
        self.norm = inputs / "normalization.json"; self.norm.write_text("{}")
        self.bundle = inputs / "training_bundle.json"; self.bundle.write_text("{}")
        self.lineage = {"source_frequency_hz":5,"fold":1,"input_access":[],
                        "bundle_sha256":data.sha256(self.bundle),"normalization_sha256":data.sha256(self.norm)}
        self.kwargs = dict(model_type="VIB",source_frequency=5,fold=1,seed=0,
            config_path=training.CONFIG_PATH,training_bundle=self.bundle,normalization_path=self.norm,
            run_root=self.run,mbgm_root=MBGM)
        self.task = inference.training_id(5,1,"VIB",0)
        self.output = self.run / "checkpoints" / self.task

    @staticmethod
    def _result(model,loader,device,optimizer=None):
        return {"loss":1.,"macro_recall":1.,"class_recalls":[1.]*6,"correct":[16]*6,
                "totals":[16]*6,"updates":18 if optimizer else 0,"windows":288 if optimizer else 96}

    def _mocks(self):
        from contextlib import ExitStack
        stack=ExitStack()
        stack.enter_context(patch.object(training,"build_model",side_effect=lambda *args:TinyModel()))
        stack.enter_context(patch.object(data,"load_training_bundle",return_value=([None]*288,[None]*96,self.lineage)))
        return stack

    def _interrupt(self):
        calls=0
        def interrupted(model,loader,device,optimizer=None):
            nonlocal calls
            if optimizer is not None:
                calls+=1
                if calls==2:
                    with torch.no_grad(): model.head.weight.add_(100)
                    raise RuntimeError("synthetic middle-of-epoch interruption")
            return self._result(model,loader,device,optimizer)
        with self._mocks(),patch.object(training,"run_epoch",side_effect=interrupted):
            with self.assertRaisesRegex(RuntimeError,"middle-of-epoch"):
                training.train_task(**self.kwargs)

    def test_atomic_checkpoint_failure_keeps_previous_bytes(self):
        path=self.root/"last.pt"
        training.save_checkpoint(path,{"value":torch.ones(2)})
        previous=path.read_bytes()
        def partial(value,stream):
            stream.write(b"incomplete");raise OSError("synthetic interrupted serialization")
        with patch.object(training.torch,"save",side_effect=partial),self.assertRaises(OSError):
            training.save_checkpoint(path,{"value":torch.zeros(2)})
        self.assertEqual(path.read_bytes(),previous)
        self.assertEqual(list(self.root.glob("*.tmp")),[])

    def test_mid_epoch_resume_replays_only_uncommitted_epoch_and_skips_done(self):
        self._interrupt()
        first=torch.load(self.output/"last.pt",map_location="cpu",weights_only=True)
        self.assertEqual((first["completed_epoch"],first["total_update_count"]),(1,18))
        with self._mocks(),patch.object(training,"run_epoch",side_effect=self._result):
            result=training.train_task(**self.kwargs,resume=True)
        self.assertEqual((result["epochs"],result["optimizer_updates"],result["best_epoch"]),(21,378,1))
        with (self.run/"epoch_metrics.csv").open(newline="") as stream: rows=list(csv.DictReader(stream))
        self.assertEqual([int(row["epoch"]) for row in rows],list(range(1,22)))
        with patch.object(training,"build_model",side_effect=lambda *a:TinyModel()), \
             patch.object(data,"load_training_bundle",side_effect=AssertionError("Completed task must not read arrays")), \
             patch.object(training,"run_epoch",side_effect=AssertionError("Completed task must not train")):
            skipped=training.train_task(**self.kwargs,resume=True)
        self.assertTrue(skipped["skipped_completed"])
        with (self.run/"training_summary.csv").open(newline="") as stream:
            self.assertEqual(len(list(csv.DictReader(stream))),1)

    def test_resume_rejects_manifest_normalization_and_identity_changes(self):
        self._interrupt()
        path=self.output/"last.pt";digest=data.sha256(path)
        original=torch.load(path,map_location="cpu",weights_only=True)
        config,_=training.load_config(training.CONFIG_PATH)
        keys=("training_id","model_type","source_frequency","fold","seed","config_sha256",
              "normalization_sha256","source_data_manifest_sha256","git_commit","code_sha256","lineage")
        for key in keys:
            metadata={name:original[name] for name in (*keys,"environment")}
            metadata[key]="synthetic-mismatch"
            model=TinyModel()
            with self.subTest(field=key),self.assertRaises(ValueError):
                training.restore_checkpoint(path,model,training.make_optimizer(model,config),digest,
                    expected_metadata=metadata,selection=training.EpochSelection(),restore_rng=True,require_last=True)
        model=TinyModel()
        with self.assertRaisesRegex(ValueError,"Only last"):
            training.restore_checkpoint(self.output/"best.pt",model,training.make_optimizer(model,config),
                data.sha256(self.output/"best.pt"),require_last=True)
        self.bundle.write_text("{ }")
        with patch.object(training,"build_model",side_effect=lambda *a:TinyModel()),self.assertRaisesRegex(ValueError,"manifest"):
            training.train_task(**self.kwargs,resume=True)

    def test_last_commit_repairs_missing_best_and_missing_epoch_log(self):
        actual_save=training.save_checkpoint
        def fail_best(path,value):
            if Path(path).name=="best.pt":raise OSError("synthetic best-write interruption")
            return actual_save(path,value)
        with self._mocks(),patch.object(training,"run_epoch",side_effect=self._result), \
             patch.object(training,"save_checkpoint",side_effect=fail_best),self.assertRaises(OSError):
            training.train_task(**self.kwargs)
        self.assertTrue((self.output/"last.pt").is_file())
        self.assertFalse((self.output/"best.pt").exists())
        self.assertFalse((self.run/"epoch_metrics.csv").exists())
        with self._mocks(),patch.object(training,"run_epoch",side_effect=self._result):
            result=training.train_task(**self.kwargs,resume=True)
        self.assertEqual(result["best_epoch"],1)
        with (self.run/"epoch_metrics.csv").open(newline="") as stream:
            self.assertEqual(len(list(csv.DictReader(stream))),21)

    def test_completed_task_checkpoint_tamper_is_not_silently_skipped(self):
        with self._mocks(),patch.object(training,"run_epoch",side_effect=self._result):
            training.train_task(**self.kwargs)
        path=self.output/"best.pt"
        checkpoint=torch.load(path,map_location="cpu",weights_only=True)
        checkpoint["model_state_dict"]["head.weight"].add_(1)
        training.save_checkpoint(path,checkpoint)
        with self.assertRaisesRegex(ValueError,"Completed checkpoint SHA256 differs"):
            training.train_task(**self.kwargs,resume=True)


if __name__ == "__main__":
    unittest.main()
