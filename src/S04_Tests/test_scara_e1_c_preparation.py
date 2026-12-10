"""Synthetic checks of the Scheme C preparation input boundaries."""

import hashlib
import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

HAS_NUMPY = importlib.util.find_spec("numpy") is not None
if HAS_NUMPY:
    import numpy as np

    from src.S03_Scripts import prepare_scara_e1_c as preparation


@unittest.skipUnless(HAS_NUMPY, "SCARA preparation tests require NumPy")
class ScaraE1CPreparationTests(unittest.TestCase):
    def test_source_statistics_pool_both_batches_in_float64(self):
        modalities = {"vib": (1, ["x", "y", "z"]), "elec": (1, ["u", "v"])}
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            hashes = {}
            for mode, (_, channels) in modalities.items():
                channel = np.arange(len(channels), dtype=np.float64)
                for role, level in (("source_train", 1 + channel), ("development", 5 + 3 * channel)):
                    name = f"{role}_{mode}.npy"
                    np.save(root / name, np.broadcast_to(level, (4, 1024, len(channels))).copy())
                    hashes[name] = hashlib.sha256((root / name).read_bytes()).hexdigest()

            original_open = Path.open
            opened = []

            def open_source(path, *args, **kwargs):
                self.assertEqual(path.parent, root)
                self.assertIn(path.name, hashes)
                opened.append(path.name)
                return original_open(path, *args, **kwargs)

            with patch.object(preparation, "MODALITIES", modalities), patch.object(Path, "open", open_source):
                result = preparation.source_stats(root, hashes)

            self.assertCountEqual(opened, hashes.keys())
            self.assertEqual((result["source_batches"], result["ddof"], result["dtype"]), ([1, 2], 0, "float64"))
            for mode, (_, channels) in modalities.items():
                stats = result["modalities"][mode]
                self.assertEqual(stats["points_per_channel"], 8 * 1024)
                self.assertEqual(stats["sources"], [
                    {"filename": name, "sha256": hashes[name], "batch_id": batch}
                    for batch, role in ((1, "source_train"), (2, "development"))
                    for name in [f"{role}_{mode}.npy"]
                ])
                self.assertEqual(stats["channels"], [
                    {"name": name, "mean": float(3 + 2 * index), "std": float(2 + index)}
                    for index, name in enumerate(channels)
                ])

    def test_development_reads_only_the_two_zero_load_payload_blocks(self):
        mode = "vib"
        channels = ["x", "y", "z"]
        filename = "target_vib.npy"
        historical_sha256 = "1" * 64
        header_length = 128
        values = np.arange(32 * 1024 * len(channels), dtype=np.float64).reshape(32, 1024, len(channels))
        row_bytes = values[0].nbytes
        permitted = {3: range(0, 4), 4: range(16, 20)}
        permitted_reads = {
            (header_length + rows.start * row_bytes, len(rows) * row_bytes) for rows in permitted.values()
        }
        groups = {(batch, 0, mode): [{"array_row": str(row)} for row in rows] for batch, rows in permitted.items()}
        recorded = []
        test = self

        class GuardedReader:
            def __init__(self, stream):
                self.stream = stream

            def __enter__(self):
                return self

            def __exit__(self, *exc):
                self.stream.close()

            def tell(self):
                return self.stream.tell()

            def seek(self, offset):
                test.assertIn(offset, {start for start, _ in permitted_reads})
                return self.stream.seek(offset)

            def read(self, size=-1):
                start = self.tell()
                test.assertGreaterEqual(size, 0, "Unbounded archive read")
                if start < header_length:
                    test.assertLessEqual(start + size, header_length, "Read overlaps NPY payload")
                else:
                    test.assertIn((start, size), permitted_reads, "Read outside the two approved development blocks")
                recorded.append((start, size))
                return self.stream.read(size)

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            np.save(root / filename, values)
            original_open = Path.open

            def open_archive(path, *args, **kwargs):
                self.assertEqual(path, root / filename)
                self.assertEqual(kwargs.get("buffering"), 0)
                return GuardedReader(original_open(path, *args, **kwargs))

            with (patch.object(preparation, "MODALITIES", {mode: (1, channels)}),
                  patch.object(Path, "open", open_archive)):
                arrays, provenance = preparation.read_dev_blocks(root, {filename: historical_sha256}, groups)

        self.assertEqual(sum(size for start, size in recorded if start < header_length), header_length)
        self.assertCountEqual([(start, size) for start, size in recorded if start >= header_length], permitted_reads)
        self.assertEqual(set(arrays), {(3, mode), (4, mode)})
        evidence = provenance[mode]
        self.assertEqual(evidence["historical_file_sha256"], historical_sha256)
        self.assertFalse(evidence["historical_file_sha256_recomputed"])
        self.assertEqual(evidence["header_bytes_read"], header_length)
        for entry in evidence["payload_reads"]:
            batch = entry["batch_id"]
            expected = values[permitted[batch].start:permitted[batch].stop]
            np.testing.assert_array_equal(arrays[batch, mode], expected)
            self.assertEqual(entry["load_kg"], 0)
            self.assertEqual(entry["payload_sha256"], hashlib.sha256(expected.tobytes()).hexdigest())


if __name__ == "__main__":
    unittest.main()
