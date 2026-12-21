"""Synthetic receipts only. No simulated score is a candidate result."""

import json
import tempfile
import unittest
from pathlib import Path

from benchmarks.scripts import table_sft as s


@unittest.skipUnless(s.FONTS.is_dir(), "Pilot requires macOS supplemental fonts")
class TableSft(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(directory.cleanup)
        cls.root = Path(directory.name) / "corpus"
        cls.report = s.build(cls.root)

    def test_split(self):
        self.assertEqual(
            [r["pages"] for r in self.report["splits"].values()], [100, 20, 30]
        )
        self.assertFalse((self.root / "test/gemini.template.jsonl").exists())
        self.assertEqual(self.report["splits"]["test"]["holds"], 6)
        with self.assertRaises(FileExistsError):
            s.build(self.root)

    def test_comparison(self):
        rows = [
            m
            for m in json.loads((self.root / "manifest.json").read_text())
            if m["split"] == "validation"
        ]
        predictions = []
        for model in (s.BASE, s.MODEL, "mock"):
            for row, label in zip(
                rows, s.read_lines(self.root / "validation/gold.jsonl"), strict=True
            ):
                predictions.append(
                    dict(
                        model=model,
                        sha256=row["sha256"],
                        manifest=self.report["manifest"],
                        prediction=label,
                        usd=1 if model == s.MODEL else 0.5,
                        seconds=2,
                        counted_input=10,
                        billed_input=10,
                    )
                )
        file = self.root / "mock.jsonl"

        def run():
            file.write_text("".join(s.compact(p) + "\n" for p in predictions))
            return s.score(self.root, "validation", file, "mock")["arms"]

        predictions[0]["prediction"]["tables"][0]["html"] = predictions[0][
            "prediction"
        ]["tables"][0]["html"].replace("B", "X", 1)
        predictions[4]["prediction"]["tables"][0]["uncertain_cells"] = []
        predictions[5]["prediction"]["tables"][0]["bbox"] = [0, 1, 2, 3]
        predictions[6]["prediction"] = {}
        results = run()
        self.assertEqual(results[s.BASE]["passed"], 16)
        self.assertTrue(results["mock"]["screen_pass"])
        self.assertFalse(results[s.BASE]["screen_pass"])
        predictions[0]["billed_input"] = 11
        with self.assertRaisesRegex(ValueError, "accounting"):
            run()
        predictions[0]["billed_input"] = 10
        predictions.pop()
        with self.assertRaisesRegex(ValueError, "missing"):
            run()

    def test_corruption(self):
        p = self.root / "train/001.png"
        raw = p.read_bytes()
        try:
            p.write_bytes(raw + b"X")
            with self.assertRaisesRegex(ValueError, "integrity"):
                s.verify(self.root)
        finally:
            p.write_bytes(raw)
