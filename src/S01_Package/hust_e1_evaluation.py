"""Offline Recall/Delta/Gamma scoring of completely frozen HUST predictions.

This module does not import a model, load signal arrays, or select checkpoints.
Folds, seeds, blocks and windows are descriptive repetitions, not independent
physical acquisition units.
"""

import json
import math
import statistics
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

from .hust_e1_inference import (
    FREQUENCIES, MODEL_TYPES, file_sha256, require, training_id,
    validate_frozen_predictions,
)


MODEL_PAIRS = (("V-A", "VIB", "ACOUSTIC"),
               ("VA-V", "VA", "VIB"), ("VA-A", "VA", "ACOUSTIC"))


def metrics_from_confusion(confusion):
    """Rows are true classes, columns predicted classes; R denotes Recall."""
    require(len(confusion) == 6 and all(len(row) == 6 for row in confusion), "Expected a six-class confusion matrix")
    require(all(type(n) is int and n >= 0 for row in confusion for n in row), "Invalid confusion counts")
    totals = [sum(row) for row in confusion]
    require(all(n > 0 for n in totals), "Recall requires observations in all six classes")
    correct = [confusion[c][c] for c in range(6)]
    recalls = [correct[c] / totals[c] for c in range(6)]
    return {"class_recalls": recalls, "macro_recall": sum(recalls) / 6,
            "accuracy": sum(correct) / sum(totals), "confusion_matrix": [list(row) for row in confusion],
            "correct": correct, "totals": totals, "windows": sum(totals)}


def classification_metrics(labels, predictions):
    labels, predictions = list(labels), list(predictions)
    require(len(labels) == len(predictions), "Labels and predictions have different lengths")
    confusion = [[0] * 6 for _ in range(6)]
    for actual, predicted in zip(labels, predictions):
        require(type(actual) is int and actual in range(6) and type(predicted) is int and predicted in range(6),
                "Invalid six-class identity")
        confusion[actual][predicted] += 1
    return metrics_from_confusion(confusion)


def delta(left_recalls, right_recalls):
    require(len(left_recalls) == len(right_recalls) == 6, "Expected six class recalls")
    require(all(math.isfinite(x) and 0 <= x <= 1 for x in (*left_recalls, *right_recalls)), "Invalid recall")
    return [left - right for left, right in zip(left_recalls, right_recalls)]


def gamma(target_delta, source_delta):
    require(len(target_delta) == len(source_delta) == 6, "Expected six class deltas")
    return [target - source for target, source in zip(target_delta, source_delta)]


def oof_gamma(source_left_correct, source_right_correct, target_left_correct, target_right_correct,
              source_totals, target_totals):
    """Assert mean-fold Gamma == mean-target Delta minus source OOF Delta.

    Inputs are five-by-six integer count matrices. Source class denominators
    must be equal across folds; repeated target predictions are averaged across
    models and never interpreted as additional independent observations.
    Fraction arithmetic verifies the identity before converting results to JSON.
    """
    matrices = (source_left_correct, source_right_correct, target_left_correct,
                target_right_correct, source_totals, target_totals)
    require(all(len(m) == 5 and all(len(row) == 6 for row in m) for m in matrices), "Expected five folds and six classes")
    require(all(type(n) is int and n >= 0 for m in matrices for row in m for n in row), "Invalid fold counts")
    for f in range(5):
        for c in range(6):
            require(source_totals[f][c] > 0 and target_totals[f][c] > 0, "Empty fold denominator")
            require(source_left_correct[f][c] <= source_totals[f][c]
                    and source_right_correct[f][c] <= source_totals[f][c]
                    and target_left_correct[f][c] <= target_totals[f][c]
                    and target_right_correct[f][c] <= target_totals[f][c], "Correct count exceeds its denominator")
    require(all(len({source_totals[f][c] for f in range(5)}) == 1 for c in range(6)),
            "Equal source fold denominators are required for unweighted OOF equivalence")
    source_oof, target_mean, fold_mean, via_oof = [], [], [], []
    for c in range(6):
        ds = [Fraction(source_left_correct[f][c] - source_right_correct[f][c], source_totals[f][c]) for f in range(5)]
        dt = [Fraction(target_left_correct[f][c] - target_right_correct[f][c], target_totals[f][c]) for f in range(5)]
        pooled = Fraction(sum(source_left_correct[f][c] - source_right_correct[f][c] for f in range(5)),
                          sum(source_totals[f][c] for f in range(5)))
        average_target = sum(dt, Fraction(0)) / 5
        average_gamma = sum((dt[f] - ds[f] for f in range(5)), Fraction(0)) / 5
        require(average_gamma == average_target - pooled, "OOF Gamma identity failed")
        source_oof.append(float(pooled))
        target_mean.append(float(average_target))
        fold_mean.append(float(average_gamma))
        via_oof.append(float(average_target - pooled))
    return {"source_oof_delta": source_oof, "target_fold_mean_delta": target_mean,
            "gamma_fold_mean": fold_mean, "gamma_from_oof": via_oof, "exact_equivalence": True}


def descriptive(values):
    values = list(values)
    require(values and all(math.isfinite(v) for v in values), "Invalid descriptive observations")
    signs = {"positive": sum(v > 0 for v in values), "negative": sum(v < 0 for v in values),
             "zero": sum(v == 0 for v in values)}
    return {"n": len(values), "mean": statistics.mean(values),
            "sample_sd": statistics.stdev(values) if len(values) > 1 else None,
            "minimum": min(values), "maximum": max(values), "range": max(values) - min(values),
            "sign_counts": signs, "sign_proportions": {k: v / len(values) for k, v in signs.items()}}


def _vector_summary(vectors):
    return [descriptive(v[c] for v in vectors) for c in range(6)]


def _read_labels(path, identities):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    require(set(data) == {"schema", "windows", "source_windows"} and data["schema"] == "HUST-E1-score-labels-v1",
            "Invalid independent scoring mapping")
    require(isinstance(data["windows"], list), "Scoring mapping has no windows")
    source_windows = data["source_windows"]
    require(isinstance(source_windows, dict) and set(source_windows) == set(identities),
            "Private source provenance must cover every anonymous window")
    labels, record_classes = {}, {}
    original_ids, positions, original_records, anonymous_records = set(), set(), {}, {}
    original_to_anonymous = {}
    counts = Counter()
    for row in data["windows"]:
        require(set(row) == {"window_id", "anonymous_record_id", "class_id", "block_id", "set_frequency_hz"},
                "Unexpected scoring metadata")
        window = row["window_id"]
        require(window in identities and window not in labels, "Missing, extra or duplicate scoring window")
        require(type(row["class_id"]) is int and row["class_id"] in range(6), "Invalid score class")
        identity = row["anonymous_record_id"], row["block_id"], row["set_frequency_hz"]
        require(identity == identities[window], "Scoring identity differs from frozen predictions")
        source = source_windows[window]
        require(isinstance(source, dict) and set(source) == {
            "record_id", "class_id", "set_frequency_hz", "block_id", "window_id",
            "window_start", "window_end", "raw_file_sha256", "array_file_sha256"},
            "Private source provenance must retain the nine original metadata fields")
        require(all(source[key] == row[key] for key in ("class_id", "block_id", "set_frequency_hz")),
                "Private source provenance differs from the anonymous label mapping")
        require(all(isinstance(source[key], str) and source[key] for key in ("record_id", "window_id")),
                "Missing original record/window identity")
        start, end = source["window_start"], source["window_end"]
        require(type(start) is int and type(end) is int and 0 <= start < 163840
                and start % 2048 == 0 and end == start + 2048
                and start // 32768 == row["block_id"] and (end - 1) // 32768 == row["block_id"],
                "Original window boundaries differ from the fixed existing windows")
        require(all(isinstance(source[key], str) and len(source[key]) == 64
                    and all(c in "0123456789abcdef" for c in source[key])
                    for key in ("raw_file_sha256", "array_file_sha256")), "Invalid original source SHA256")
        position = source["record_id"], start
        require(source["window_id"] not in original_ids and position not in positions,
                "Duplicated original window identity or position")
        original_ids.add(source["window_id"])
        positions.add(position)
        original_identity = (source["class_id"], source["set_frequency_hz"],
                             source["raw_file_sha256"], source["array_file_sha256"])
        require(original_records.setdefault(source["record_id"], original_identity) == original_identity,
                "Original record provenance changed between windows")
        require(anonymous_records.setdefault(row["anonymous_record_id"], source["record_id"]) == source["record_id"]
                and original_to_anonymous.setdefault(source["record_id"], row["anonymous_record_id"]) == row["anonymous_record_id"],
                "Original and anonymous records must correspond one to one")
        record = row["anonymous_record_id"], row["set_frequency_hz"]
        require(record_classes.setdefault(record, row["class_id"]) == row["class_id"], "Record label changed")
        labels[window] = row["class_id"]
        counts[row["set_frequency_hz"], row["class_id"], row["block_id"]] += 1
    require(set(labels) == set(identities), "Scoring mapping must cover every anonymous window exactly once")
    expected = {(frequency, c, block) for frequency in FREQUENCIES for c in range(6) for block in range(5)}
    require(set(counts) == expected and set(counts.values()) == {16}, "Scoring coverage must be 80 windows/class/frequency")
    require(len(record_classes) == 24, "Expected six anonymous records at each frequency")
    require(len(original_records) == 24 and all(sum(record == r for record, _ in positions) == 80
                                               for r in original_records), "Original record coverage differs")
    return labels


def evaluate_frozen_predictions(*, prediction_path, freeze_path, label_mapping_path, registry_path, registry_sha256):
    """Score only after the complete 300-model / 1200-evaluation phase is frozen."""
    registry, identities, freeze = validate_frozen_predictions(
        prediction_path, freeze_path, registry_path, registry_sha256)
    # Deliberately the first label access: even a malformed/incomplete prediction
    # file must fail the phase gate before this function opens the score mapping.
    labels = _read_labels(label_mapping_path, identities)
    tasks = {task["training_id"]: task for task in registry["tasks"]}
    confusion = defaultdict(lambda: [[0] * 6 for _ in range(6)])
    blocks = defaultdict(lambda: [[0] * 6 for _ in range(6)])
    oof_confusion = defaultdict(lambda: [[0] * 6 for _ in range(6)])
    oof_windows = defaultdict(set)
    with Path(prediction_path).open(encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            key = row["training_id"], row["evaluation_id"]
            task = tasks[row["training_id"]]
            actual, predicted = labels[row["window_id"]], row["predicted_label"]
            confusion[key][actual][predicted] += 1
            blocks[key + (row["block_id"],)][actual][predicted] += 1
            if row["evaluation_id"] == "SOURCE-HOLDOUT":
                oof_key = task["source_frequency"], task["model_type"], task["seed"]
                require(row["window_id"] not in oof_windows[oof_key], "Source OOF window predicted more than once")
                oof_windows[oof_key].add(row["window_id"])
                oof_confusion[oof_key][actual][predicted] += 1
    require(file_sha256(prediction_path) == freeze["prediction_sha256"], "Predictions changed during scoring")
    metrics = {key: metrics_from_confusion(value) for key, value in confusion.items()}
    oof = {key: metrics_from_confusion(value) for key, value in oof_confusion.items()}
    require(len(oof) == 60 and all(value["totals"] == [80] * 6 for value in oof.values()), "Source OOF coverage differs")
    evaluation_rows = []
    for (name, evaluation), result in sorted(metrics.items()):
        task = tasks[name]
        require(result["totals"] == [16 if evaluation == "SOURCE-HOLDOUT" else 80] * 6, "Evaluation class counts differ")
        evaluation_rows.append({"training_id": name, "evaluation_id": evaluation, **result})
    block_rows = [{"training_id": name, "evaluation_id": evaluation, "block_id": block,
                   **metrics_from_confusion(value)}
                  for (name, evaluation, block), value in sorted(blocks.items()) if evaluation != "SOURCE-HOLDOUT"]
    oof_rows = [{"source_frequency": source, "model_type": model, "seed": seed, **value}
                for (source, model, seed), value in sorted(oof.items())]

    pair_rows, seed_rows = [], []
    for source in FREQUENCIES:
        for target in FREQUENCIES:
            if source == target:
                continue
            for pair, left, right in MODEL_PAIRS:
                for seed in range(5):
                    left_s, right_s, left_t, right_t = [], [], [], []
                    for fold in range(1, 6):
                        left_name = training_id(source, fold, left, seed)
                        right_name = training_id(source, fold, right, seed)
                        ls, rs = metrics[left_name, "SOURCE-HOLDOUT"], metrics[right_name, "SOURCE-HOLDOUT"]
                        lt, rt = metrics[left_name, f"TARGET-T{target:02d}"], metrics[right_name, f"TARGET-T{target:02d}"]
                        # Preserve mathematical zeros for sign counts. Subtracting
                        # rounded float recalls can turn an exact zero into noise.
                        ds_exact = [Fraction(ls["correct"][c] - rs["correct"][c], 16) for c in range(6)]
                        dt_exact = [Fraction(lt["correct"][c] - rt["correct"][c], 80) for c in range(6)]
                        ds, dt = list(map(float, ds_exact)), list(map(float, dt_exact))
                        pair_rows.append({"source_frequency": source, "target_frequency": target, "pair": pair,
                                          "fold": fold, "seed": seed, "source_delta": ds,
                                          "target_delta": dt,
                                          "gamma": [float(t - s) for t, s in zip(dt_exact, ds_exact)]})
                        left_s.append(ls["correct"]); right_s.append(rs["correct"])
                        left_t.append(lt["correct"]); right_t.append(rt["correct"])
                    result = oof_gamma(left_s, right_s, left_t, right_t, [[16] * 6 for _ in range(5)],
                                       [[80] * 6 for _ in range(5)])
                    seed_rows.append({"source_frequency": source, "target_frequency": target,
                                      "pair": pair, "seed": seed, **result})

    # Within-fold variability across five seeds, then range of five fold means.
    model_fold_groups, model_groups = defaultdict(list), defaultdict(list)
    for row in evaluation_rows:
        task = tasks[row["training_id"]]
        key = task["source_frequency"], row["evaluation_id"], task["model_type"], task["fold"]
        model_fold_groups[key].append(row)
    model_fold_rows = []
    for key, values in sorted(model_fold_groups.items()):
        source, evaluation, model, fold = key
        result = {"source_frequency": source, "evaluation_id": evaluation, "model_type": model, "fold": fold,
                  "class_recalls": _vector_summary([v["class_recalls"] for v in values]),
                  "macro_recall": descriptive(v["macro_recall"] for v in values),
                  "accuracy": descriptive(v["accuracy"] for v in values)}
        model_fold_rows.append(result)
        model_groups[source, evaluation, model].append(result)
    model_folds = [{"source_frequency": key[0], "evaluation_id": key[1], "model_type": key[2],
                    "class_recall_fold_means": _vector_summary([[s["mean"] for s in row["class_recalls"]] for row in values]),
                    "macro_recall_fold_means": descriptive(row["macro_recall"]["mean"] for row in values),
                    "accuracy_fold_means": descriptive(row["accuracy"]["mean"] for row in values)}
                   for key, values in sorted(model_groups.items())]
    model_seed_groups = defaultdict(list)
    for row in evaluation_rows:
        task = tasks[row["training_id"]]
        model_seed_groups[task["source_frequency"], row["evaluation_id"], task["model_type"], task["seed"]].append(row)
    model_seed_means, model_seed_summary = [], defaultdict(list)
    for key, values in sorted(model_seed_groups.items()):
        result = {"source_frequency": key[0], "evaluation_id": key[1], "model_type": key[2], "seed": key[3],
                  "class_recalls": [statistics.mean(v["class_recalls"][c] for v in values) for c in range(6)],
                  "macro_recall": statistics.mean(v["macro_recall"] for v in values),
                  "accuracy": statistics.mean(v["accuracy"] for v in values)}
        model_seed_means.append(result)
        model_seed_summary[key[:3]].append(result)
    model_seed_stability = [{"source_frequency": key[0], "evaluation_id": key[1], "model_type": key[2],
                             "class_recalls": _vector_summary([v["class_recalls"] for v in values]),
                             "macro_recall": descriptive(v["macro_recall"] for v in values),
                             "accuracy": descriptive(v["accuracy"] for v in values)}
                            for key, values in sorted(model_seed_summary.items())]
    pair_fold_groups, pair_groups = defaultdict(list), defaultdict(list)
    for row in pair_rows:
        pair_fold_groups[row["source_frequency"], row["target_frequency"], row["pair"], row["fold"]].append(row)
    pair_fold_rows = []
    for key, values in sorted(pair_fold_groups.items()):
        result = {"source_frequency": key[0], "target_frequency": key[1], "pair": key[2], "fold": key[3],
                  **{field: _vector_summary([row[field] for row in values]) for field in ("source_delta", "target_delta", "gamma")}}
        pair_fold_rows.append(result)
        pair_groups[key[:3]].append(result)
    pair_folds = [{"source_frequency": key[0], "target_frequency": key[1], "pair": key[2],
                   **{field + "_fold_means": _vector_summary([[s["mean"] for s in row[field]] for row in values])
                      for field in ("source_delta", "target_delta", "gamma")}}
                  for key, values in sorted(pair_groups.items())]
    seed_groups = defaultdict(list)
    for row in seed_rows:
        seed_groups[row["source_frequency"], row["target_frequency"], row["pair"]].append(row)
    seed_stability = [{"source_frequency": key[0], "target_frequency": key[1], "pair": key[2],
                       "gamma_five_seed_summary": _vector_summary([row["gamma_fold_mean"] for row in values])}
                      for key, values in sorted(seed_groups.items())]
    return {"schema": "HUST-E1-offline-evaluation-v1", "recall_definition": "TP / true-class count",
            "provenance": {"registry_sha256": registry_sha256, "prediction_sha256": freeze["prediction_sha256"],
                           "prediction_inputs_sha256": freeze["prediction_inputs_sha256"],
                           "freeze_sha256": file_sha256(freeze_path), "label_mapping_sha256": file_sha256(label_mapping_path)},
            "counts": {"models": len(tasks), "evaluations": len(metrics), "prediction_rows": freeze["row_count"],
                       "unique_anonymous_windows": len(identities), "physical_records": 24},
            "evaluations": evaluation_rows, "target_blocks": block_rows, "source_oof": oof_rows,
            "pairs_per_fold_seed": pair_rows, "gamma_per_seed_oof": seed_rows,
            "models_five_seed_per_fold": model_fold_rows, "models_five_fold_mean_and_range": model_folds,
            "models_per_seed_fold_mean": model_seed_means, "models_five_seed_stability": model_seed_stability,
            "pairs_five_seed_per_fold": pair_fold_rows, "pairs_five_fold_mean_and_range": pair_folds,
            "five_seed_stability": seed_stability,
            "interpretation": "Descriptive only; fold, seed, block and window are not independent physical acquisitions. "
                              "Each target has 80 unique windows per class evaluated by five fold models; "
                              "the repeated predictions are not 400 independent windows. No population significance inference."}
