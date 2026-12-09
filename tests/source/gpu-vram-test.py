#!/usr/bin/env python3

import argparse
import sys
import time

import torch


GIB = 2**30
MIB = 2**20


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Exercise most GPU memory with verified deterministic patterns."
    )
    parser.add_argument("--device", type=int, required=True)
    parser.add_argument("--duration", type=int, default=600)
    parser.add_argument("--target-gib", type=float, default=22.0)
    parser.add_argument("--chunk-mib", type=int, default=256)
    parser.add_argument("--reserve-mib", type=int, default=1536)
    parser.add_argument("--report-every", type=int, default=30)
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    if not torch.cuda.is_available():
        print("FAIL: CUDA is not available", flush=True)
        return 1
    if args.device < 0 or args.device >= torch.cuda.device_count():
        print(f"FAIL: CUDA device {args.device} does not exist", flush=True)
        return 2
    if (
        args.duration <= 0
        or args.target_gib <= 0
        or args.chunk_mib <= 0
        or args.reserve_mib <= 0
        or args.report_every <= 0
    ):
        print("FAIL: all numeric arguments must be positive", flush=True)
        return 2

    torch.cuda.set_device(args.device)
    device = torch.device("cuda", args.device)
    properties = torch.cuda.get_device_properties(device)
    free_bytes, total_bytes = torch.cuda.mem_get_info(device)
    chunk_bytes = args.chunk_mib * MIB
    reserve_bytes = args.reserve_mib * MIB
    requested_bytes = int(args.target_gib * GIB)
    usable_bytes = max(0, free_bytes - reserve_bytes)
    chunk_count = min(requested_bytes // chunk_bytes, usable_bytes // chunk_bytes)
    target_bytes = chunk_count * chunk_bytes

    if chunk_count < 4:
        print(
            f"FAIL: insufficient free VRAM after reserving {args.reserve_mib} MiB",
            flush=True,
        )
        return 1

    print(f"device_index={args.device}", flush=True)
    print(f"device_name={properties.name}", flush=True)
    print(f"torch_version={torch.__version__}", flush=True)
    print(f"cuda_runtime={torch.version.cuda}", flush=True)
    print(f"total_vram_gib={total_bytes / GIB:.3f}", flush=True)
    print(f"initial_free_vram_gib={free_bytes / GIB:.3f}", flush=True)
    print(f"target_vram_gib={target_bytes / GIB:.3f}", flush=True)
    print(f"coverage_percent={100 * target_bytes / total_bytes:.2f}", flush=True)
    print(f"chunk_mib={args.chunk_mib}", flush=True)
    print(f"chunk_count={chunk_count}", flush=True)
    print(f"duration_seconds={args.duration}", flush=True)

    chunks: list[torch.Tensor] = []
    base: torch.Tensor | None = None
    started = time.monotonic()
    deadline = started + args.duration
    next_report = started + args.report_every
    cycles = 0
    verified_bytes = 0
    patterns = (0, -1, 0x55555555, -0x55555556)

    try:
        with torch.inference_mode():
            elements_per_chunk = chunk_bytes // 4
            for _ in range(chunk_count):
                chunks.append(
                    torch.empty(elements_per_chunk, dtype=torch.int32, device=device)
                )
            torch.cuda.synchronize(device)
            allocated_bytes = torch.cuda.memory_allocated(device)
            print(f"allocated_vram_gib={allocated_bytes / GIB:.3f}", flush=True)

            base = torch.arange(elements_per_chunk, dtype=torch.int32, device=device)

            while time.monotonic() < deadline or cycles == 0:
                for pattern in patterns:
                    for chunk in chunks:
                        chunk.fill_(pattern)
                    torch.cuda.synchronize(device)

                    for chunk_index, chunk in enumerate(chunks):
                        mismatches = int(torch.count_nonzero(chunk != pattern).item())
                        if mismatches:
                            print(
                                "FAIL: static-pattern mismatch "
                                f"cycle={cycles + 1} pattern={pattern:#010x} "
                                f"chunk={chunk_index} mismatches={mismatches}",
                                flush=True,
                            )
                            return 1
                    verified_bytes += target_bytes

                for chunk_index, chunk in enumerate(chunks):
                    seed = ((chunk_index + 1) * 0x1F123BB5) & 0x7FFFFFFF
                    torch.bitwise_xor(base, seed, out=chunk)
                torch.cuda.synchronize(device)

                for chunk_index, chunk in enumerate(chunks):
                    seed = ((chunk_index + 1) * 0x1F123BB5) & 0x7FFFFFFF
                    expected = torch.bitwise_xor(base, seed)
                    mismatches = int(torch.count_nonzero(chunk != expected).item())
                    del expected
                    if mismatches:
                        print(
                            "FAIL: address-pattern mismatch "
                            f"cycle={cycles + 1} chunk={chunk_index} "
                            f"mismatches={mismatches}",
                            flush=True,
                        )
                        return 1
                verified_bytes += target_bytes
                cycles += 1

                now = time.monotonic()
                if now >= next_report:
                    print(
                        f"progress_seconds={now - started:.1f} cycles={cycles} "
                        f"verified_tib={verified_bytes / 2**40:.3f}",
                        flush=True,
                    )
                    next_report = now + args.report_every

            torch.cuda.synchronize(device)
            elapsed = time.monotonic() - started
            print(f"PASS: completed {cycles} full verified pattern cycles", flush=True)
            print(f"elapsed_seconds={elapsed:.2f}", flush=True)
            print(f"verified_tib={verified_bytes / 2**40:.3f}", flush=True)
            print(
                f"peak_allocated_gib={torch.cuda.max_memory_allocated(device) / GIB:.3f}",
                flush=True,
            )
            return 0
    except torch.cuda.OutOfMemoryError as exc:
        print(f"FAIL: CUDA out of memory: {exc}", flush=True)
        return 1
    except RuntimeError as exc:
        print(f"FAIL: CUDA runtime error: {exc}", flush=True)
        return 1
    finally:
        base = None
        chunks.clear()
        torch.cuda.empty_cache()


if __name__ == "__main__":
    sys.exit(main())
