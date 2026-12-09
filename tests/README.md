# GPU acceptance test record

The November 18 acceptance setup had two cards installed. The FE stayed in motherboard slot 3. The INNO replaced the other FE in slot 7. I recorded the GPU UUID and PCI bus before selecting a device. Both power limits were 350 W. CUDA saw just the INNO during the individual tests. The two-card Qwen replays deliberately used both devices.

## Test sequence

| Stage | How it was checked | Evidence |
|---|---|---|
| Physical inspection | Reviewed 17 photos and hand-spun the three axial fans. The X3 label, PCIe contacts and dual eight-pin sockets matched the purchase. A few fins were bent and some fasteners were discolored. All three fans later spun under power. | [Hardware inspection and limits](../docs/third-rtx-3090.md#used-card-acceptance-november-18) |
| Light CUDA check | Compared every element of two 512 × 512 matrix outputs against a CPU reference in FP32 and FP16, then checked four patterns over 256 MiB. | [Source](source/cuda-smoke.py) · [Passing checks](results/cuda-smoke.txt) |
| Sustained compute | Ran 8,192 × 8,192 matrix multiplies for 120 s. The selected output values were checked during the run. Completed 8,460 iterations. | [Source](source/gpu-matmul-ramp.py) · [Output](results/stock-compute.txt) |
| VRAM correctness | Requested 22 GiB with 256 MiB chunks. The tester reserved headroom and obtained 87 chunks, or 21.75 GiB. It filled every chunk before checking it, using four fixed bit patterns and an address/chunk-dependent fifth pattern. | [Source used for the implementation review](source/gpu-vram-test.py) · [Full test output](results/vram-patterns.txt) · [Stage telemetry](../data/stock-acceptance.csv) |
| Real inference | Both cards ran a 50K-limit Qwen workload, followed by 26 frozen requests in a 262,144-token context. At the final request the model read a 261,873-token history and produced another 255 tokens. | [Two-card run results](results/two-card-inference.json) · [Run order and temperatures](../docs/third-rtx-3090.md#used-card-acceptance-november-18) |
| Idle thermal diagnosis | Alternated checked CUDA work with idle, then repeated inside one continuously running CUDA process. Counter growth followed the P8 idle state. The INNO was 41 °C when the counter grew by 9.997 s over 14.92 s. | [Idle and CUDA phases for both cards](results/idle-transitions.csv) · [Counter interpretation and firmware review](../docs/third-rtx-3090.md#used-card-acceptance-november-18) |
| Ten-minute FurMark | Selected the INNO on an isolated headless display and ran Vulkan FurMark for 600,000 ms with the FE idle. Earlier display and device-selection guard stops were recorded separately. | [Ten-minute test results](results/furmark-10min.json) |
| Native Ampere identity | Compiled for native sm_86, observed execution on SM IDs 0–81, checked integer work against a host reference and BF16 Tensor Core multiplication with FP32 accumulation. | [CUDA source](source/verify_ampere.cu) · [Device and calculation results](results/ampere-check.json) |
| Thirty-minute FurMark | FurMark 2.11.0.4 for Linux, Vulkan, 1920 × 1080, artifact scanner enabled. Sampled both the loaded INNO and idle FE. Reconciled the wrapper failure against the vendor timer and shutdown messages. | [Reviewed result](results/furmark-30min.json) · [Vendor log excerpt](results/furmark-vendor-finish.txt) · [Both cards’ telemetry](../data/furmark-30min.csv) |
| Three-card commissioning | Moved the INNO to slot 1, moved the retained FE to 4 and restored the other FE in 7. Checked each GPU alone at 250 W, loaded the adjacent FEs together for 180 s, then ran all three on Qwen for 16 min before the full-window runs. | [Placement and inference results](results/three-card-commissioning.json) · [Full-context results](../data/README.md) |
| Cold boot and eleventh fan | Shut down, added the side intake and sampled after boot. Read back 250 W on each GPU after the startup service ran. Repeated the same full-context depth-5 workload. | [Power limits](../data/cold-boot.csv) · [Matched cooling measurements](../data/third-3090-cooling.csv) |

## How to read the FurMark result

![FurMark running at 1920 × 1080. At 29:57 the artifact scanner displays zero total artifacts.](../assets/images/furmark-29m57s.png)

FurMark returned status 1, and the harness expected the literal duration 1,800,000 ms. The vendor recorded **1,800,004 ms**, **373,617 frames** and a clean engine shutdown. The last readable scanner value was zero at 29:57. The screenshot at 29:59 no longer showed a numeric count. The separate cooldown logger returned status 143 after recording 31 samples per card. Its exit reason remains unresolved.

I accepted the INNO after comparing those records with the CUDA results, VRAM checks and loaded temperature trace. All 82 SMs executed the identity test. The VRAM allocation covered 21.75 GiB of the 24 GiB advertised framebuffer. Individual memory package markings, previous repairs and unused framebuffer bytes were outside the check.

## Using the archived code

The historical source files preserve the checks as implemented. The native probe requires a single visible CUDA device and explicitly checks PCI bus 33 decimal, the address of the INNO in its **two-card** test layout. The INNO later moved to another bus. The Python tests require CUDA-enabled PyTorch. The original VRAM invocation used device 0 *within UUID-restricted CUDA visibility*, 600 s, a 22 GiB target and 30 s progress intervals. The recorded PyTorch build was 2.14.0+cu130. Reported power and temperatures came from a separate monitor.

To verify the published receipts and tables on any computer with Python 3, run `python3 tests/verify_records.py` from the repository root. It reads local files and requires no GPU.
