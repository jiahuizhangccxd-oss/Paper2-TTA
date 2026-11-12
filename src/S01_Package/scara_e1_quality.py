"""Quality checks for the raw intervals referenced by an E1 window manifest."""

from bisect import bisect_right
from collections import defaultdict
from itertools import combinations
import math
import operator

import numpy as np


_MODALITIES = ("vib", "elec")
_SPLITS = {"source_train", "development", "target"}


def _plain(value):
    return value.item() if isinstance(value, np.generic) else value


def _reference(records, window):
    record = records[window["record_id"]]
    return {
        "window_id": _plain(window["window_id"]),
        "record_id": _plain(window["record_id"]),
        "modality": window["modality"],
        "source_file": str(record["source_file"]),
        "split_id": record["split_id"],
        "batch_id": int(record["batch_id"]),
        "load_kg": int(record["load_kg"]),
        "fault_class": int(record["fault_class"]),
        "screw_id": _plain(record["screw_id"]),
        "start_sample": int(window["start_sample"]),
        "end_sample_exclusive": int(window["end_sample_exclusive"]),
    }


def _covered_ranges(records, signals, windows):
    by_signal = defaultdict(list)
    channel_counts = {}
    channel_names = {}
    seen = set()
    for window in windows:
        key = (window["record_id"], window["modality"])
        if key[0] not in records or key not in signals or key[1] not in _MODALITIES:
            raise ValueError("Window must reference a known record and modality")
        if records[key[0]]["split_id"] not in _SPLITS:
            raise ValueError("Invalid record split")
        data = signals[key]
        if not isinstance(data, np.ndarray) or data.ndim != 2 or data.shape[1] == 0:
            raise ValueError("Each signal must be a nonempty-channel (time, channel) array")
        if data.dtype.kind not in "fiu":
            raise ValueError("Signals must contain real numeric values")
        start = operator.index(window["start_sample"])
        stop = operator.index(window["end_sample_exclusive"])
        if not 0 <= start < stop <= len(data):
            raise ValueError("Window offsets must lie within its original signal")
        if window["window_id"] in seen:
            raise ValueError("Window IDs must be unique")
        seen.add(window["window_id"])
        if channel_counts.setdefault(key[1], data.shape[1]) != data.shape[1]:
            raise ValueError("Channel counts must agree within each modality")
        if "channel_names" in window:
            names = tuple(window["channel_names"])
            if len(names) != data.shape[1] or channel_names.setdefault(key[1], names) != names:
                raise ValueError("Channel names must agree within each modality")
        by_signal[key].append(window)

    spans = defaultdict(list)
    for key, group in by_signal.items():
        group.sort(key=lambda w: (w["start_sample"], w["end_sample_exclusive"]))
        # Merge adjacent windows to search across their boundaries, without
        # extending the search into any unused tail or gap.
        start = int(group[0]["start_sample"])
        stop = int(group[0]["end_sample_exclusive"])
        for window in group[1:]:
            a, b = int(window["start_sample"]), int(window["end_sample_exclusive"])
            if a > stop:
                spans[key[1]].append((key[0], start, signals[key][start:stop]))
                start, stop = a, b
            else:
                stop = max(stop, b)
        spans[key[1]].append((key[0], start, signals[key][start:stop]))
    return by_signal, spans, channel_names


def _thresholds(records, spans, channel_names, multiplier):
    result = {}
    for modality, parts in spans.items():
        training = [values for record, _, values in parts if records[record]["split_id"] == "source_train"]
        cols = parts[0][2].shape[1]
        names = channel_names.get(modality, (None,) * cols)
        result[modality] = []
        for col, name in enumerate(names):
            finite = [a[np.isfinite(a[:, col]), col] for a in training]
            finite = np.concatenate(finite) if finite else np.empty(0)
            entry = {"channel_index": col, "channel_name": name, "n_finite_source_points": int(finite.size)}
            if finite.size:
                q1, q3 = map(float, np.quantile(finite, (0.25, 0.75)))
                spread = multiplier * (q3 - q1)
                lower, upper = q1 - spread, q3 + spread
                entry.update(q1=q1, q3=q3, lower=lower, upper=upper)
                if not all(math.isfinite(x) for x in (q1, q3, lower, upper)):
                    raise ValueError("Nonfinite IQR bound derived from source data")
            else:
                entry.update(q1=None, q3=None, lower=None, upper=None)
            result[modality].append(entry)
    return result


def _window_checks(records, signals, windows, thresholds, hard_errors, review_flags):
    candidates = defaultdict(list)
    for window in windows:
        ref = _reference(records, window)
        data = signals[ref["record_id"], ref["modality"]][ref["start_sample"]:ref["end_sample_exclusive"]]
        finite = np.isfinite(data)
        if not finite.all():
            rows, cols = np.nonzero(~finite)
            hard_errors.append({
                "kind": "nonfinite_values",
                **ref,
                "n_values": int(len(rows)),
                "channel_indices": sorted(set(map(int, cols))),
                "first_affected_sample": ref["start_sample"] + int(rows[0]),
                "last_affected_sample": ref["start_sample"] + int(rows[-1]),
            })
        if np.all(data == 0):
            hard_errors.append({"kind": "all_zero_window", **ref})
        constant = np.flatnonzero(finite.all(axis=0) & np.all(data == data[0], axis=0))
        if constant.size:
            review_flags.append({"kind": "constant_channels", **ref, "channel_indices": constant.tolist()})
        extremes = []
        for bound in thresholds[ref["modality"]]:
            if bound["lower"] is None:
                continue
            col = bound["channel_index"]
            lower = finite[:, col] & (data[:, col] < bound["lower"])
            upper = finite[:, col] & (data[:, col] > bound["upper"])
            locations = np.flatnonzero(lower | upper)
            if locations.size:
                extremes.append({
                    "channel_index": col,
                    "channel_name": bound["channel_name"],
                    "n_below": int(lower.sum()),
                    "n_above": int(upper.sum()),
                    "first_affected_sample": ref["start_sample"] + int(locations[0]),
                    "last_affected_sample": ref["start_sample"] + int(locations[-1]),
                })
        if extremes:
            review_flags.append({"kind": "outside_source_iqr_bounds", **ref, "channels": extremes})

        # Numeric tuple equality gives +0 and -0 the same candidate key. The
        # remaining samples must also compare exactly before declaring a match.
        taps = tuple(data[[0, len(data) // 2, len(data) - 1]].flat)
        key = (ref["modality"], data.shape, taps)
        groups = candidates[key]
        for representative, group in groups:
            if np.array_equal(representative, data):
                group.append(ref)
                break
        else:
            groups.append((data, [ref]))

    for groups in candidates.values():
        for _, group in groups:
            if len(group) > 1:
                splits = sorted({ref["split_id"] for ref in group})
                finding = {"kind": "exact_window_repeat", "split_ids": splits, "windows": group}
                (hard_errors if len(splits) > 1 else review_flags).append(finding)


def _prefix_equal(a, b):
    """Length of the equal prefix, using bounded temporary arrays."""
    count = min(len(a), len(b))
    for start in range(0, count, 4096):
        stop = min(start + 4096, count)
        equal_rows = np.all(a[start:stop] == b[start:stop], axis=1)
        if not equal_rows.all():
            return start + int(np.argmin(equal_rows))
    return count


def _repeat_groups(parts, length):
    """Find potential repeats with sparse probes at every eligible offset."""
    n_channels = parts[0][2].shape[1]
    probes = (
        (0, 0), (0, n_channels - 1), (length // 3, n_channels // 2),
        (2 * length // 3, 0), (length - 1, n_channels - 1),
    )
    counts = [len(values) - length + 1 for _, _, values in parts]
    ends = np.cumsum(counts).tolist()
    keys = [
        np.concatenate([values[tap:tap + count, col] for (_, _, values), count in zip(parts, counts)])
        for tap, col in dict.fromkeys(probes)
    ]
    order = np.lexsort(keys)
    neighbors_equal = np.ones(len(order) - 1, dtype=bool)
    for key in keys:
        neighbors_equal &= key[order[:-1]] == key[order[1:]]
    repeated = np.flatnonzero(neighbors_equal)
    del keys, neighbors_equal
    for chunk in np.split(repeated, np.flatnonzero(np.diff(repeated) != 1) + 1):
        if not chunk.size:
            continue
        indices = order[chunk[0]:chunk[-1] + 2]
        group = []
        for index in indices.tolist():
            span = bisect_right(ends, index)
            group.append((span, index - (ends[span - 1] if span else 0)))
        yield group


def _segment_side(records, by_signal, modality, part, start, stop):
    record_id, offset, _ = part
    start, stop = offset + start, offset + stop
    record = records[record_id]
    return {
        "record_id": _plain(record_id),
        "source_file": str(record["source_file"]),
        "split_id": record["split_id"],
        "batch_id": int(record["batch_id"]),
        "load_kg": int(record["load_kg"]),
        "fault_class": int(record["fault_class"]),
        "screw_id": _plain(record["screw_id"]),
        "start_sample": start,
        "end_sample_exclusive": stop,
        "affected_windows": [
            _reference(records, window)
            for window in by_signal[record_id, modality]
            if window["start_sample"] < stop and window["end_sample_exclusive"] > start
        ],
    }


def _segment_checks(records, by_signal, spans, length, hard_errors, review_flags):
    for modality, all_parts in spans.items():
        parts = [part for part in all_parts if len(part[2]) >= length]
        if not parts:
            continue
        verified = defaultdict(list)
        for group in _repeat_groups(parts, length):
            for (a, i), (b, j) in combinations(group, 2):
                if (a, i) > (b, j):
                    a, b, i, j = b, a, j, i
                shift = j - i
                intervals = verified[a, b, shift]
                if any(start <= i and i + length <= stop for start, stop in intervals):
                    continue
                first, second = parts[a][2], parts[b][2]
                if not np.array_equal(first[i:i + length], second[j:j + length]):
                    continue
                left = _prefix_equal(first[:i][::-1], second[:j][::-1])
                right = _prefix_equal(first[i + length:], second[j + length:])
                # Maximal equal intervals for a fixed offset are disjoint.
                # Later candidates in this interval are skipped above.
                intervals.append((i - left, i + length + right))

        for (a, b, shift), intervals in sorted(verified.items()):
            for start, stop in sorted(intervals):
                first = _segment_side(records, by_signal, modality, parts[a], start, stop)
                second = _segment_side(records, by_signal, modality, parts[b], start + shift, stop + shift)
                splits = sorted({first["split_id"], second["split_id"]})
                finding = {
                    "kind": "exact_segment_repeat",
                    "modality": modality,
                    "n_samples": stop - start,
                    "split_ids": splits,
                    "first": first,
                    "second": second,
                }
                (hard_errors if len(splits) > 1 else review_flags).append(finding)


def _target_summary(records, spans, channel_names):
    groups = defaultdict(list)
    for modality, parts in spans.items():
        for record_id, _, data in parts:
            record = records[record_id]
            if record["split_id"] == "target":
                key = (int(record["batch_id"]), int(record["load_kg"]), int(record["fault_class"]), modality)
                groups[key].append((record_id, data))

    result = []
    for (batch, load, fault, modality), entries in sorted(groups.items()):
        cols = entries[0][1].shape[1]
        names = channel_names.get(modality, (None,) * cols)
        for col, name in enumerate(names):
            values = np.concatenate([a[:, col] for _, a in entries])
            finite = values[np.isfinite(values)]
            result.append({
                "batch_id": batch,
                "load_kg": load,
                "fault_class": fault,
                "modality": modality,
                "channel_index": col,
                "channel_name": name,
                "n_records": len({record_id for record_id, _ in entries}),
                "n_finite": int(finite.size),
                "n_nonfinite": int(values.size - finite.size),
                "min": float(finite.min()) if finite.size else None,
                "max": float(finite.max()) if finite.size else None,
                "median_abs": float(np.median(np.abs(finite))) if finite.size else None,
            })
    return result


def audit_windows(records, signals, windows, *, extreme_iqr_multiplier, repeat_min_samples):
    """Report exact repeats and raw-window quality without altering any input."""
    multiplier = float(extreme_iqr_multiplier)
    repeat_length = operator.index(repeat_min_samples)
    if not math.isfinite(multiplier) or multiplier <= 0 or repeat_length < 2:
        raise ValueError("IQR multiplier must be finite and positive, repeat length at least two")
    if not windows:
        raise ValueError("Window manifest is empty")
    by_signal, spans, channel_names = _covered_ranges(records, signals, windows)
    thresholds = _thresholds(records, spans, channel_names, multiplier)
    hard_errors = []
    review_flags = []
    for modality, channels in thresholds.items():
        for channel in channels:
            if channel["lower"] is None:
                hard_errors.append({"kind": "no_finite_source_points", "modality": modality, **channel})
    _window_checks(records, signals, windows, thresholds, hard_errors, review_flags)
    _segment_checks(records, by_signal, spans, repeat_length, hard_errors, review_flags)
    return {
        "status": "FAIL" if hard_errors else "REVIEW" if review_flags else "PASS",
        "hard_errors": hard_errors,
        "review_flags": review_flags,
        "extreme_thresholds": thresholds,
        "extreme_iqr_multiplier": multiplier,
        "repeat_min_samples": repeat_length,
        "target_input_summary": _target_summary(records, spans, channel_names),
        "policy": (
            "Source-training IQR bounds are a review screen, independent of normalization. "
            "Findings do not delete or modify windows. Exact repeat checks cover only intervals "
            "referenced by the window manifest and do not establish acquisition independence."
        ),
    }
