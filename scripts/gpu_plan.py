#!/usr/bin/env python3
"""Estimate VRAM and choose a reference GPU tier from offline inputs."""

import argparse
import json
import math

BYTES_PER_WEIGHT = {"fp32": 4.0, "fp16": 2.0, "bf16": 2.0, "int8": 1.0, "int4": 0.5}
FREE_REMINDERS = (
    "Avoid persistent tunneling or UI hosting on free tiers.",
    "Run colab stop after a Colab run.",
)
ASSUMPTIONS = (
    "Decimal GB estimate for decoder models; architecture, quantization and framework can change usage.",
    "Uses a parameter-scaled proxy for KV cache or activations and assumes Adam-style optimizer state.",
    "Full fine-tuning uses at least 16 bytes per parameter; quantized weights do not imply quantized optimizer state.",
)


def estimate(params_b, precision, context_k, batch, workload):
    weights = params_b * BYTES_PER_WEIGHT[precision]
    # Proxy for batch/context dependent memory; actual KV cache requires architecture details.
    sequence = params_b * (0.035 if workload == "infer" else 0.12) * context_k * batch
    training = 0.0
    if workload == "lora":
        training = params_b * 0.16  # 1% trainable parameters at 16 bytes each
    elif workload == "full-ft":
        training = params_b * 16 - weights
    runtime = 1.0 + weights * 0.10
    total = weights + sequence + training + runtime
    if not math.isfinite(total):
        raise ValueError("VRAM estimate is outside numeric range")
    return {
        "weights_gb": weights, "sequence_gb": sequence, "training_state_gb": training,
        "runtime_gb": runtime, "overhead_gb": sequence + training + runtime, "total_gb": total,
    }


def choose_tier(total, long_running):
    if total <= 4:
        return "Local 4GB", 4, False
    if not long_running and total <= 15:
        return "Colab Free T4 15GB", 15, False
    if total <= 24:
        return "Paid L4 24GB", 24, False
    if not long_running and total <= 30:
        return "Kaggle 2xT4 30GB", 30, True
    if total <= 80:
        return "Paid A100 40/80GB", 40 if total <= 40 else 80, False
    return None, None, False


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--params-b", type=float, required=True)
    parser.add_argument("--precision", choices=BYTES_PER_WEIGHT, required=True)
    parser.add_argument("--context-k", type=float, default=4)
    parser.add_argument("--batch", type=int, default=1)
    parser.add_argument("--workload", choices=("infer", "lora", "full-ft"), default="infer")
    parser.add_argument("--long-running", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        if not all(math.isfinite(n) and n > 0 for n in (args.params_b, args.context_k, args.batch)):
            raise ValueError("params, context, and batch must be finite and positive")
        report = estimate(args.params_b, args.precision, args.context_k, args.batch, args.workload)
        tier, capacity, sharded = choose_tier(report["total_gb"], args.long_running)
        report = {
            **{key: round(value, 4) for key, value in report.items()},
            "tier": tier, "capacity_gb": capacity, "requires_sharding": sharded,
            "assumptions": list(ASSUMPTIONS), "free_tier_reminders": list(FREE_REMINDERS),
        }
        if sharded:
            report["assumptions"].append("Each T4 has 15 GB; this tier requires explicit multi-GPU sharding.")
        if tier is None:
            report["error"] = "Estimate exceeds all listed tiers; use a smaller configuration or plan multi-GPU offload."
    except (ArithmeticError, ValueError) as error:
        report = {"error": str(error), "free_tier_reminders": list(FREE_REMINDERS)}
    print(json.dumps(report) if args.json else "\n".join(f"{key}: {value}" for key, value in report.items()))
    return int("error" in report)


if __name__ == "__main__":
    raise SystemExit(main())
