"""Verify published SCARA aggregate arithmetic using only the standard library.

This checks reported counts, scope and aggregation, not raw signals, labels,
training or sample independence. The full local runtime is not bundled here.
Run from any directory; the default input is the adjacent public_summary.json.
"""

import argparse
import json
import math
from pathlib import Path
from statistics import mean, stdev


MODES = ("Electrical", "VIB", "Fusion")
METHODS = tuple(f"{m}/{p}" for p in ("Frozen", "E2-Tent") for m in MODES) + (
    "Fusion/E4-Random",
)
LOADS = (0, 3, 6, 9)
SEEDS = (0, 1, 2, 3, 4)
DIRECTIONS = tuple((s, t) for s in LOADS for t in LOADS if s != t)
STREAM_SEEDS = (20261128, 20261129, 20261130, 20261201, 20261202)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def counts(values, denominator, context):
    require(isinstance(values, list) and len(values) == 4, f"{context}: four classes required")
    require(all(type(v) is int and 0 <= v <= denominator for v in values),
            f"{context}: invalid integer count")


def close(actual, expected, context):
    require(math.isclose(actual, expected, rel_tol=0, abs_tol=1e-10),
            f"{context}: {actual} != {expected}")


def verify(document):
    require(document["schema"] == "SCARA-public-aggregate-v1", "Unsupported schema")
    scope = document["scope"]
    require(scope["loads_kg"] == list(LOADS), "Load scope changed")
    require(scope["formal_training_seeds"] == list(SEEDS), "Formal Seeds must be 0-4")
    require(scope["excluded_pilot_seeds"] == [42], "Seed 42 must remain excluded")
    require(scope["normal_class_id"] == 2 and scope["class_names"] == [
        "花键螺母卡滞", "螺旋螺母卡滞", "正常丝杠", "缺滚珠"], "Class order changed")
    require((scope["batch"], scope["speed_rpm"], scope["window_length"],
             scope["folds_per_seed"], scope["windows_per_record"]) == (1, 4000, 1024, 5, 50),
            "Dataset/fold scope changed")
    require(scope["channels"] == {"Electrical": 6, "VIB": ["X", "Y", "Z"], "Fusion": 9},
            "Channel scope changed")
    require(scope["main_stream_seed"] == STREAM_SEEDS[0]
            and scope["sensitivity_stream_seeds"] == list(STREAM_SEEDS), "Stream Seeds changed")
    require(scope["vibration_cyclic_padding"] is True
            and scope["sample_point_sync"] == "UNVERIFIED", "Data limitations changed")

    expected_keys = {(s, t, seed) for s, t in DIRECTIONS for seed in SEEDS}
    conditions = {}
    for row in document["conditions"]:
        key = (row["source_load_kg"], row["target_load_kg"], row["training_seed"])
        require(key in expected_keys and key not in conditions, f"Unexpected/duplicate condition {key}")
        require(row["denominator_per_class"] == 250, f"{key}: denominator must be 5 x 50")
        require(set(row["correct"]) == set(METHODS), f"{key}: method coverage changed")
        for method, values in row["correct"].items():
            counts(values, 250, f"{key}/{method}")
        conditions[key] = row["correct"]
    require(set(conditions) == expected_keys, "Incomplete direction/Seed matrix")

    global_stats = {}
    for method in METHODS:
        # Equal Fold denominators allow summed correct / 250 to equal Fold-mean Recall.
        seed_values = [100 * sum(sum(conditions[s, t, seed][method]) for s, t in DIRECTIONS)
                       / (12 * 4 * 250) for seed in SEEDS]
        global_stats[method] = {"mean": mean(seed_values), "sample_sd": stdev(seed_values)}
    claims = document["expected_claims"]
    for method, field in (("Fusion/Frozen", "fusion_frozen_macro_all_percent"),
                          ("Fusion/E2-Tent", "fusion_e2_macro_all_percent"),
                          ("Fusion/E4-Random", "fusion_e4_macro_all_percent")):
        for statistic in ("mean", "sample_sd"):
            close(global_stats[method][statistic], claims[field][statistic], f"{field}/{statistic}")

    direction_rows, direction_counts = [], dict.fromkeys((
        "e4_improved_directions", "e4_improved_with_class_harm",
        "e2_improved_with_class_harm", "e2_declined_with_class_benefit"), 0)
    for source, target in DIRECTIONS:
        totals = {m: [sum(conditions[source, target, seed][m][c] for seed in SEEDS)
                      for c in range(4)] for m in METHODS}
        changes = {p: [a - b for a, b in zip(totals[f"Fusion/{p}"], totals["Fusion/Frozen"])]
                   for p in ("E2-Tent", "E4-Random")}
        e2, e4 = changes["E2-Tent"], changes["E4-Random"]
        direction_counts["e4_improved_directions"] += sum(e4) > 0
        direction_counts["e4_improved_with_class_harm"] += sum(e4) > 0 and min(e4) < 0
        direction_counts["e2_improved_with_class_harm"] += sum(e2) > 0 and min(e2) < 0
        direction_counts["e2_declined_with_class_benefit"] += sum(e2) < 0 and max(e2) > 0
        direction_rows.append((source, target, *[100 * sum(totals[m]) / (5 * 250 * 4)
                              for m in ("Fusion/Frozen", "Fusion/E2-Tent", "Fusion/E4-Random")]))
    for name, value in direction_counts.items():
        require(value == claims[name], f"{name}: {value} != {claims[name]}")

    # The cube retains both predictions for each true class, including wrong-to-wrong changes.
    paired = document["paired_transitions"]
    require(set(paired) == set(MODES), "Paired modality coverage changed")
    error_nets = {}
    for mode, cube in paired.items():
        require(isinstance(cube, list) and len(cube) == 4, f"{mode}: invalid transition cube")
        frozen_cm, tent_cm = [], []
        for true, matrix in enumerate(cube):
            require(isinstance(matrix, list) and len(matrix) == 4, f"{mode}: invalid matrix")
            for values in matrix:
                counts(values, 15000, f"{mode}/paired/{true}")
            require(sum(map(sum, matrix)) == 15000, f"{mode}/{true}: paired denominator")
            frozen_cm.append([sum(values) for values in matrix])
            tent_cm.append([sum(matrix[f][t] for f in range(4)) for t in range(4)])
            for protocol, cm in (("Frozen", frozen_cm), ("E2-Tent", tent_cm)):
                expected = sum(row[f"{mode}/{protocol}"][true] for row in conditions.values())
                require(cm[true][true] == expected, f"{mode}/{true}/{protocol}: marginal mismatch")

        def errors(cm):
            faults = (0, 1, 3)
            return {"fault_misses": sum(cm[c][2] for c in faults),
                    "fault_type_confusions": sum(cm[c][p] for c in faults for p in faults if p != c),
                    "false_alarms": sum(cm[2][p] for p in faults)}

        before, after = errors(frozen_cm), errors(tent_cm)
        error_nets[mode] = {key: after[key] - before[key] for key in before}
    require(error_nets["Fusion"] == claims["e2_fusion_error_net_counts"], "E2 risk-count mismatch")

    oof_keys = {(s, seed) for s in LOADS for seed in SEEDS}
    seen = set()
    for row in document["source_oof"]:
        key = (row["source_load_kg"], row["training_seed"])
        require(key in oof_keys and key not in seen and row["denominator_per_class"] == 50,
                "Invalid OOF scope/denominator")
        require(set(row["correct"]) == set(MODES), "OOF modality coverage changed")
        for values in row["correct"].values():
            counts(values, 50, "OOF")
        seen.add(key)
    require(seen == oof_keys, "Incomplete OOF matrix")

    extra_keys = {(stream, seed) for stream in STREAM_SEEDS[1:] for seed in SEEDS}
    seen = set()
    for row in document["stream_sensitivity"]:
        key = (row["stream_seed"], row["training_seed"])
        require(key in extra_keys and key not in seen and row["denominator_per_class"] == 250
                and (row["source_load_kg"], row["target_load_kg"]) == (0, 3), "Invalid sensitivity scope")
        counts(row["correct"], 250, "Sensitivity")
        seen.add(key)
    require(seen == extra_keys, "Incomplete extra stream matrix")
    seen = set()
    for row in document["pilot"]:
        protocol = row["protocol"]
        require(protocol in ("P1", "P2-Balanced") and protocol not in seen, "Invalid pilot")
        require((row["source_load_kg"], row["target_load_kg"], row["training_seed"],
                 row["fold"], row["denominator_per_class"]) == (0, 3, 0, 1, 50), "Pilot scope changed")
        counts(row["correct"], 50, "Pilot")
        seen.add(protocol)
    require(len(seen) == 2, "Incomplete pilot matrix")
    require(document["execution_counts"] == {
        "source_models": 300, "frozen_target_tasks": 900, "episodic_tasks": 900,
        "episodic_episodes": 3600, "episodic_updates": 14400, "random_main": 300,
        "random_extra": 100, "pilot_extra": 2, "e4_updates": 6432}, "Execution scope changed")
    return {"global": global_stats, "direction_counts": direction_counts,
            "directions": direction_rows, "e2_error_nets": error_nets}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("summary", nargs="?", type=Path,
                        default=Path(__file__).with_name("public_summary.json"))
    args = parser.parse_args()
    with args.summary.open(encoding="utf-8") as handle:
        result = verify(json.load(handle))
    print("PASS: aggregate scope, denominators, paired marginals and claims")
    print("Formal training Seeds 0-4; pilot Seed 42 excluded; SD across five Seeds.")
    for method in ("Fusion/Frozen", "Fusion/E2-Tent", "Fusion/E4-Random"):
        value = result["global"][method]
        print(f"{method}: {value['mean']:.10f} +/- {value['sample_sd']:.10f}%")
    print("Direction (kg) | Frozen % | E2 % | E4 %")
    for source, target, frozen, e2, e4 in result["directions"]:
        print(f"{source}->{target}: {frozen:.6f} | {e2:.6f} | {e4:.6f}")
    print("Direction counts:", result["direction_counts"])
    print("Fusion E2 minus Frozen risk counts:", result["e2_error_nets"]["Fusion"])
    print("Counts are model-window evaluations, not independent physical samples.")
    print("This does not reproduce training or independently validate raw data/labels.")


if __name__ == "__main__":
    main()
