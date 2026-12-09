import os
import time
import json
import torch

assert torch.cuda.device_count() == 1, "Expected only the selected INNO in CUDA visibility"
p = torch.cuda.get_device_properties(0)
print(json.dumps({"visible_uuid": os.environ["CUDA_VISIBLE_DEVICES"],
                  "name": p.name, "compute_capability": [p.major, p.minor],
                  "total_memory_bytes": p.total_memory,
                  "multiprocessors": p.multi_processor_count,
                  "reported_uuid": str(getattr(p, "uuid", "unavailable"))}), flush=True)
assert (p.major, p.minor) == (8, 6)
assert p.total_memory > 23 * 2**30
torch.set_num_threads(4)
torch.backends.cuda.matmul.allow_tf32 = False
torch.manual_seed(3090)
a = torch.randint(-4, 5, (512, 512), dtype=torch.int32)
b = torch.randint(-4, 5, (512, 512), dtype=torch.int32)
reference = a.double() @ b.double()
for dtype in (torch.float32, torch.float16):
    result = a.to(device="cuda", dtype=dtype) @ b.to(device="cuda", dtype=dtype)
    torch.cuda.synchronize()
    expected = reference.to(dtype=dtype).double()
    assert torch.equal(result.cpu().double(), expected), f"Matrix mismatch {dtype}"
    print(f"PASS: all 262144 matrix output elements match CPU reference ({dtype})", flush=True)
    time.sleep(1)
for pattern in (0, -1, 0x55555555, -0x55555556):
    buf = torch.full((64 * 2**20,), pattern, dtype=torch.int32, device="cuda")
    assert torch.count_nonzero(buf != pattern).item() == 0
    del buf
    print(f"PASS: 256 MiB VRAM pattern {pattern}", flush=True)
torch.cuda.synchronize()
print("PASS: targeted light CUDA/VRAM smoke test", flush=True)
