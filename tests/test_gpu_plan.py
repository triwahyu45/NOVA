"""Offline unit tests."""
from pathlib import Path
import sys
import unittest
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from contextlib import redirect_stdout
from io import StringIO
import json

import gpu_plan


class GPUPlanTests(unittest.TestCase):
    def plan(self, *args):
        output = StringIO()
        with redirect_stdout(output):
            status = gpu_plan.main([*args, "--json"])
        return status, json.loads(output.getvalue())

    def test_weight_precision_and_memory_components(self):
        for precision, expected in (("fp32", 28), ("fp16", 14), ("bf16", 14), ("int8", 7), ("int4", 3.5)):
            with self.subTest(precision=precision):
                report = gpu_plan.estimate(7, precision, 4, 1, "infer")
                self.assertEqual(report["weights_gb"], expected)
                self.assertAlmostEqual(report["total_gb"], expected + report["overhead_gb"])

    def test_tier_boundaries_and_long_running(self):
        cases = ((4, False, "Local 4GB"), (15, False, "Colab Free T4 15GB"),
                 (15, True, "Paid L4 24GB"), (24, False, "Paid L4 24GB"),
                 (30, False, "Kaggle 2xT4 30GB"), (30, True, "Paid A100 40/80GB"),
                 (80, True, "Paid A100 40/80GB"), (80.1, False, None))
        for total, long_running, tier in cases:
            with self.subTest(total=total, long_running=long_running):
                self.assertEqual(gpu_plan.choose_tier(total, long_running)[0], tier)
        self.assertTrue(gpu_plan.choose_tier(30, False)[2])

    def test_training_and_context_increase_estimate(self):
        regular = gpu_plan.estimate(4, "bf16", 4, 1, "infer")["total_gb"]
        lora = gpu_plan.estimate(4, "bf16", 4, 1, "lora")["total_gb"]
        full = gpu_plan.estimate(4, "bf16", 4, 1, "full-ft")["total_gb"]
        batched = gpu_plan.estimate(4, "bf16", 8, 2, "infer")["total_gb"]
        self.assertLess(regular, lora)
        self.assertLess(lora, full)
        self.assertLess(regular, batched)

    def test_cli_reminders_and_unsupported_large_plan(self):
        code, report = self.plan("--params-b", "7", "--precision", "int8")
        self.assertEqual(code, 0)
        self.assertEqual(report["tier"], "Colab Free T4 15GB")
        self.assertTrue(any("colab stop" in item for item in report["free_tier_reminders"]))
        self.assertEqual(self.plan("--params-b", "70", "--precision", "fp16", "--workload", "full-ft")[0], 1)
        self.assertEqual(self.plan("--params-b", "nan", "--precision", "fp16")[0], 1)
