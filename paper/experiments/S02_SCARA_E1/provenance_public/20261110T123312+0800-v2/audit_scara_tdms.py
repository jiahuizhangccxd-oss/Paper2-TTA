"""Verify one local TDMS and, optionally, 50 existing NPY rows.

The reader supports contiguous little-endian float64 segments with a new
object list per segment. It reports channel checks and comparison results.
TDMS format reference:
https://www.ni.com/en/support/documentation/supplemental/07/tdms-file-format-internal-structure.html
"""

import argparse
from collections import defaultdict
import json
from pathlib import Path
import struct
import sys

import numpy as np


ELECTRIC = tuple(f"{name}_channel_data" for name in ("SF", "CF", "UF", "VF", "WF", "dCF"))
XYZ = ("x_axis", "y_axis", "z_axis")
VIBRATION = (*XYZ, "single_axis")
GROUPS = {"1600Hz_elc": ELECTRIC, "1600Hz_vib": VIBRATION}
WINDOW_LENGTH = 1024
LEGACY_ROW_COUNT = 50
LEGACY_VIBRATION_LENGTH = 30541
LEAD = struct.Struct("<4sIIQQ")
PROPERTY_SIZES = {
    1: 1, 2: 2, 3: 4, 4: 8, 5: 1, 6: 2, 7: 4, 8: 8,
    9: 4, 10: 8, 0x19: 4, 0x1A: 8, 0x21: 1, 0x44: 16,
}


class VerificationError(ValueError):
    """A verification failure whose message is safe to display."""


def require(condition, message):
    if not condition:
        raise VerificationError(message)


def read_channel_indexes(blob, start, stop):
    position = start

    def take(size):
        nonlocal position
        require(position + size <= stop, "Truncated TDMS metadata.")
        field = blob[position:position + size]
        position += size
        return field

    def unsigned():
        return struct.unpack("<I", take(4))[0]

    def string():
        return take(unsigned()).decode("utf-8")

    indexes = []
    for _ in range(unsigned()):
        object_name = string()
        index_length = unsigned()
        if index_length != 0xFFFFFFFF:
            require(index_length == 20, "Unsupported TDMS channel index.")
            kind, dimension, count = struct.unpack("<IIQ", take(16))
            require((kind, dimension) == (10, 1), "Unsupported TDMS channel type or dimension.")
            indexes.append((object_name, count))
        for _ in range(unsigned()):
            string()
            property_type = unsigned()
            if property_type == 0x20:
                string()
            else:
                require(property_type in PROPERTY_SIZES, "Unsupported TDMS property type.")
                take(PROPERTY_SIZES[property_type])
    require(position == stop, "Unexpected TDMS metadata bytes.")
    return indexes


def read_tdms(path):
    blob = path.read_bytes()
    selected = {
        f"/'{group}'/'{channel}'": (group, channel)
        for group, channels in GROUPS.items() for channel in channels
    }
    samples = defaultdict(list)
    offset = 0
    while offset < len(blob):
        require(offset + LEAD.size <= len(blob), "Truncated TDMS segment header.")
        tag, flags, version, next_offset, raw_offset = LEAD.unpack_from(blob, offset)
        require(tag == b"TDSm" and flags == 14 and version in (4712, 4713),
                "Unsupported TDMS segment layout.")
        base = offset + LEAD.size
        raw_start = base + raw_offset
        stop = len(blob) if next_offset == 2**64 - 1 else base + next_offset
        require(base <= raw_start <= stop <= len(blob), "Invalid TDMS segment boundaries.")
        cursor = raw_start
        for object_name, count in read_channel_indexes(blob, base, raw_start):
            end = cursor + count * 8
            require(end <= stop, "Truncated TDMS raw channel.")
            if object_name in selected:
                samples[selected[object_name]].append(np.frombuffer(blob, "<f8", count, cursor))
            cursor = end
        require(cursor == stop, "Unexpected TDMS raw data layout.")
        offset = stop
    require(set(samples) == set(selected.values()), "Missing required 1.6 kHz channels.")
    return {key: parts[0] if len(parts) == 1 else np.concatenate(parts) for key, parts in samples.items()}


def summarize_channels(samples):
    summary = {}
    for group, names in GROUPS.items():
        lengths = {len(samples[group, name]) for name in names}
        require(len(lengths) == 1 and min(lengths) > 0, "Missing or unequal channel lengths within a group.")
        require(all(np.isfinite(samples[group, name]).all() for name in names), "Nonfinite TDMS samples.")
        summary[group] = {"channels": names, "samples_per_channel": lengths.pop(), "all_finite": True}
    return summary


def compare_npy(samples, path, row_start):
    stored = np.load(path, mmap_mode="r", allow_pickle=False)
    row_end = row_start + LEGACY_ROW_COUNT
    require(isinstance(stored, np.ndarray) and stored.ndim == 3 and stored.shape[1:] == (WINDOW_LENGTH, 9),
            "Expected a three-dimensional legacy NPY data array with 1024 points and nine columns per row.")
    require(row_end <= len(stored), "The requested 50 existing NPY rows are out of bounds.")
    existing = stored[row_start:row_end].reshape(-1, 9)
    require(np.issubdtype(existing.dtype, np.floating) and np.isfinite(existing).all(),
            "Expected finite floating-point values in the requested NPY rows.")
    electric = np.column_stack([samples["1600Hz_elc", name] for name in ELECTRIC])
    xyz = np.column_stack([samples["1600Hz_vib", name] for name in XYZ])
    require(len(electric) == len(existing) and len(xyz) == LEGACY_VIBRATION_LENGTH,
            "The original signal lengths do not match the legacy comparison.")
    # Index the original XYZ sequence for comparison with existing NPY rows.
    vibration = xyz[np.arange(len(existing)) % LEGACY_VIBRATION_LENGTH]
    expected = np.column_stack((electric, vibration))
    differences = np.abs(existing - expected)
    return {
        "exact_match": bool(np.array_equal(existing, expected)),
        "compared_values": existing.size,
        "equal_values": int(np.count_nonzero(existing == expected)),
        "max_abs_difference": float(np.max(differences)),
        "window_length": WINDOW_LENGTH,
        "electrical_stride": WINDOW_LENGTH,
        "legacy_vibration_reuse": "original XYZ at t % 30541",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tdms", type=Path, required=True, help="One authorized local TDMS file")
    parser.add_argument("--npy", type=Path, help="Optional authorized local legacy NPY data file")
    parser.add_argument("--row-start", type=int, help="Zero-based start of 50 existing rows in the NPY")
    args = parser.parse_args()
    if (args.npy is None) != (args.row_start is None) or (args.row_start is not None and args.row_start < 0):
        parser.error("Use --npy and a nonnegative --row-start together.")

    try:
        samples = read_tdms(args.tdms)
        result = {
            "nominal_sampling_rate_hz": 1600,
            "sampling_rate_basis": "TDMS group names and acquisition description",
            "sample_level_sync": "UNVERIFIED",
            "groups": summarize_channels(samples),
        }
        if args.npy is not None:
            result["legacy_comparison"] = compare_npy(samples, args.npy, args.row_start)
    except VerificationError as error:
        print(error, file=sys.stderr)
        return 2
    except (OSError, ValueError, struct.error, EOFError):
        print("Could not read or decode the local input.", file=sys.stderr)
        return 2

    print(json.dumps(result, indent=2))
    return int("legacy_comparison" in result and not result["legacy_comparison"]["exact_match"])


if __name__ == "__main__":
    raise SystemExit(main())
