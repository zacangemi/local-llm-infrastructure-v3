#!/usr/bin/env python3

import argparse
import sys
import time

import torch


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run a timed, deterministic CUDA matrix-multiplication ramp."
    )
    parser.add_argument("--device", type=int, required=True)
    parser.add_argument("--duration", type=int, default=300)
    parser.add_argument("--matrix-size", type=int, default=8192)
    parser.add_argument("--report-every", type=int, default=30)
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    if not torch.cuda.is_available():
        print("FAIL: CUDA is not available", flush=True)
        return 1
    if args.device < 0 or args.device >= torch.cuda.device_count():
        print(f"FAIL: CUDA device {args.device} does not exist", flush=True)
        return 1
    if args.duration <= 0 or args.matrix_size <= 0 or args.report_every <= 0:
        print("FAIL: duration, matrix size, and report interval must be positive", flush=True)
        return 2

    torch.cuda.set_device(args.device)
    device = torch.device("cuda", args.device)
    properties = torch.cuda.get_device_properties(device)
    expected = float(args.matrix_size)

    print(f"device_index={args.device}", flush=True)
    print(f"device_name={properties.name}", flush=True)
    print(f"matrix_size={args.matrix_size}", flush=True)
    print(f"duration_seconds={args.duration}", flush=True)
    print(f"torch_version={torch.__version__}", flush=True)
    print(f"cuda_runtime={torch.version.cuda}", flush=True)

    try:
        with torch.inference_mode():
            a = torch.ones(
                (args.matrix_size, args.matrix_size), dtype=torch.float16, device=device
            )
            b = torch.ones_like(a)
            result = torch.empty_like(a)

            for _ in range(3):
                torch.mm(a, b, out=result)
            torch.cuda.synchronize(device)

            started = time.monotonic()
            next_report = started + args.report_every
            iterations = 0

            while time.monotonic() - started < args.duration:
                for _ in range(10):
                    torch.mm(a, b, out=result)
                    iterations += 1
                torch.cuda.synchronize(device)

                samples = result[
                    [0, args.matrix_size // 2, args.matrix_size - 1],
                    [0, args.matrix_size // 2, args.matrix_size - 1],
                ].float()
                if not torch.all(samples == expected).item():
                    print(
                        f"FAIL: computation mismatch at iteration {iterations}: "
                        f"expected={expected}, samples={samples.tolist()}",
                        flush=True,
                    )
                    return 1

                now = time.monotonic()
                if now >= next_report:
                    elapsed = now - started
                    print(
                        f"progress_seconds={elapsed:.1f} iterations={iterations} "
                        f"verified_samples={samples.tolist()}",
                        flush=True,
                    )
                    next_report = now + args.report_every

            torch.cuda.synchronize(device)
            elapsed = time.monotonic() - started
            operations = iterations * 2 * args.matrix_size**3
            tflops = operations / elapsed / 1e12

            print(f"PASS: completed {iterations} verified iterations", flush=True)
            print(f"elapsed_seconds={elapsed:.2f}", flush=True)
            print(f"approx_tflops={tflops:.2f}", flush=True)
            print(
                f"peak_allocated_mib={torch.cuda.max_memory_allocated(device) / 2**20:.1f}",
                flush=True,
            )
    except torch.cuda.OutOfMemoryError as exc:
        print(f"FAIL: CUDA out of memory: {exc}", flush=True)
        return 1
    except RuntimeError as exc:
        print(f"FAIL: CUDA runtime error: {exc}", flush=True)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
