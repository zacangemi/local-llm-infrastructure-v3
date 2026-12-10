# Adding a third RTX 3090 to the WRX90 workstation

In November 2026 I expanded this workstation from two 24 GiB RTX 3090 Founders Editions to three RTX 3090s and **72 GiB of aggregate GPU memory**. I kept the Phanteks case, AX1600i, motherboard, CPU and both FEs. A used two-slot INNO3D X3 let me leave one complete rear expansion row open for its intake while connecting all three cards directly at PCIe 4.0 x16. This record covers the purchase, hardware acceptance, placement, cooling and a representative inference result.

## What changed and what it cost

| Item | Before | After |
|---|---|---|
| GPU placement, top to bottom | FE in motherboard slot 3, FE in slot 7 | INNO in slot 1, FE in slot 4, FE in slot 7 |
| GPU memory | 2 × 24 GiB | 3 × 24 GiB, explicitly distributed by llama.cpp |
| Cooling | 10 Phanteks T30 case fans | 11 T30s, plus the Noctua NH-U14S TR5-SP6 CPU cooler |
| Operating GPU limits used for the reported comparison | 350 W per card in the two-card acceptance layout | 250 W per card in the final layout |
| Other hardware | ASUS Pro WS WRX90E-SAGE SE, Threadripper PRO 9955WX, 8 × 16 GB ECC DDR5 at 6000 MT/s | Same platform, original AX1600i, no riser or NVLink bridge |

My two November 2024 Founders Editions cost $629.96 and $699.99 before protection plans and tax. On November 6, 2026, I missed an eBay auction for the INNO at $1,606 against my $1,600 bid. I asked the seller if he had another of that exact two-slot model. On November 9 he listed a second unit for $1,600 Buy It Now. I bought it two minutes and 34 seconds after his message. Shipping was $25 and sales tax was $140.16, bringing the upgrade to **$1,765.16 delivered**. The $270.05 premium over both original FEs combined compares card prices before extras. The original ledger records the two-card build at the time it was assembled. [Upgrade ledger](../data/costs.csv) · [Original V2 bill of materials](https://github.com/zacangemi/local-llm-infrastructure-v2/blob/main/data/bill-of-materials.csv)

![Front of the INNO3D GeForce RTX 3090 X3, a two-slot card with three axial fans.](../assets/images/inno3d-x3-front.jpg)

*The INNO3D GeForce RTX 3090 X3. Three fans, two slots.*

![Backplate of the INNO3D GeForce RTX 3090 X3 as it arrived, with the serial number label covered.](../assets/images/inno3d-x3-backplate.jpg)

*The back of the card as it arrived. I covered the serial number.*

## Physical placement

![Side-by-side map of the eleven case rows in the two-FE build and the three-card build. The intake gap moves from row 6 to row 3.](../assets/images/third-3090-slot-layout.png)

| Rear rows from the top | Motherboard slot | Card or cover | Linux index on the commissioning boot |
|---|---|---|---:|
| 1–2 | 1 | INNO3D GeForce RTX 3090 X3 | 2 |
| 3 | — | Vented cover, gap below the INNO | — |
| 4–6 | 4 | Upper RTX 3090 Founders Edition | 0 |
| 7–9 | 7 | Lower RTX 3090 Founders Edition | 1 |
| 10–11 | — | Vented covers, PSU below | — |

Row 3 is internally free behind a perforated cover. The two FE brackets are consecutive. Their coolers combine rear exhaust and flow-through airflow. The INNO uses three axial fans. Its intake got the available gap. Trying the INNO below the motherboard left too little clearance above the PSU to qualify that arrangement. A two-slot blower and a riser-mounted card were purchase alternatives. An October 26 stock check found the Gigabyte RTX 3090 TURBO marked sold out at $1,199. A later overseas offer at $1,349 still lacked a verified unit, landed price and return terms. The eBay follow-up gave me a specific two-slot card and a return window for testing. Only the direct-connect layout above was validated with three cards. The original two-card photograph shows the earlier separation. [Earlier build photo](../assets/images/gpu-slot-gap.jpg) · [Case specifications](https://phanteks.com/product/enthoo-pro-2-server-edition-tg/) · [Motherboard slot map](https://dlcdnets.asus.com/pub/ASUS/mb/SocketsTR5/Pro_WS_WRX90E-SAGE_SE/E23789_Pro_WS_WRX90E-SAGE_SE_EM_V2_WEB.pdf#page=22)

<img src="../assets/images/trial-fit-above-psu.jpg" alt="Trial fit with the two Founders Editions in slots 3 and 7 and the INNO3D resting in the last two case rows above the power supply, not connected." width="520">

*The trial fit. The Founders Editions are in slots 3 and 7, and the INNO is resting in the last two case rows above the PSU. The board has no connector down there, so the card isn’t plugged into anything here. Running it in this spot would have taken a riser.*

![Close-up of the gap between the INNO3D and the power supply shroud during the trial fit.](../assets/images/trial-fit-psu-clearance.jpg)

*How close the INNO sat to the PSU shroud in that trial fit.*

<img src="../assets/images/three-3090s-installed.jpg" alt="Three RTX 3090s installed in the workstation. The INNO3D sits in slot 1 with an open row beneath its fans, above the two Founders Editions in slots 4 and 7." width="520">

*The layout I kept. The INNO in slot 1, an open row under its fans, then the two Founders Editions in slots 4 and 7.*

## Used-card acceptance, November 18

I removed the lower FE from slot 7, installed the INNO there and left the upper FE in slot 3. I wanted a stock 350 W acceptance test before putting the INNO into the denser three-card layout with its 250 W operating limit. Both installed cards retained their 350 W limits throughout this phase. I selected the INNO by GPU UUID and PCI bus ID for single-device tests. The FE also participated in the two inference runs. I used two original Corsair AX1600i PCIe cables marked Type 4 and 34-000477, with one 6+2 plug per INNO eight-pin socket. The FEs used their FE-specific 12-pin harnesses.

**Test order from the run logs** (November 18, local time)

| Start, approx. | Devices doing the work | Test and outcome |
|---|---|---|
| 12:24–12:27 p.m. starts | INNO only | Light CUDA smoke check, two minutes of checked compute, then ten minutes of VRAM pattern testing. All passed. |
| 12:46 p.m. | FE + INNO | Qwen at a 50,000-token context limit. The largest prompt was 49,000 tokens, followed by 512 generated tokens. Text and tool checks passed, and four generated sequences matched the saved two-FE reference outputs exactly. The image answer had the expected content inside a Markdown fence. |
| 2:14 p.m. | FE + INNO | Full-window Qwen replay, 26 requests in 18.9 minutes. The boundary reached 261,873 input + 255 output tokens. Core peaks were 64 °C on the FE and 73 °C on the INNO, with different board loads. |
| 3:07 p.m. | INNO exercised, FE monitored | Alternated light, checked CUDA work with idle intervals and reproduced the INNO counter behavior, including inside one continuously running CUDA process. |
| 3:37 p.m. | INNO only | Ten-minute FurMark run with the FE idle. FurMark recorded 600,000 ms. |
| Before 4:06 p.m. | INNO only | Confirmed GA102 and Ampere capability 8.6 from software, then exercised all 82 SMs with native Ampere instructions. |
| 4:06 p.m. | INNO only | Thirty-minute FurMark run at the stock 350 W limit, with the FE idle. |

| Test | Method | Observation |
|---|---|---|
| Physical inspection | Inspect bracket, PCB edges, contacts, sockets, fins and fans. Observe under power. | The owner’s 17-photo inspection recorded bent fins and discoloration around a few fasteners. All three fans turned freely by hand and spun under power. The driver exposed two fan-controller readings for the three physical fans. |
| Device identity | Compare physical model label, PCI identification, CUDA capability, visible SM IDs, interface width and reported memory. | INNO3D X3 N30903-246X-1880VA44. Linux identified GA102, the driver reported 10,496 CUDA cores and 24,576 MiB, and native sm_86 code ran on SM IDs 0–81. Both CUDA and NVML reported a 384-bit interface. |
| Compute correctness | Run native CUDA integer work and BF16 Tensor Core checks on the selected card. | All 167,936 integer results and 256 BF16 results matched. |
| VRAM correctness | Fill and compare 21.75 GiB using zeros, ones, two alternating-bit patterns and an address/chunk-dependent pattern per cycle. | 598 full cycles in 600.35 s of tester time, zero mismatches. Repeated passes verified 63.508 TiB cumulatively over that same region. Peak allocation including scratch was 22.813 GiB. The supervisor measured 603.74 s including overhead. |
| Sustained graphics load | Geeks3D FurMark 2.11.0.4 Linux, Vulkan, 1920 × 1080, artifact scanner on, 350 W cap. | Vendor duration 1,800,004 ms. Core peak 77 °C, every sample in the last two minutes 75 °C. Median board power over that interval 349.648 W. |
| Errors under FurMark | Check clock-limit flags, counters, driver and PCIe logs against the pre-run snapshot. | No sampled active thermal limiter on the INNO, no increase in its thermal-duration counters, and no new matching Xid, GPU reset or PCIe AER errors. |

Early FurMark startup attempts hit a display error or stopped at a device-selection guard. The timed runs used a temporary headless X server and targeted the INNO, with the other FE idle. The artifact scanner last showed zero at 29:57. The final screenshot did not expose that number. FurMark returned status 1 and the original wrapper expected exactly 1,800,000 ms. The vendor log captured the complete run and clean shutdown four milliseconds past that threshold. The separate cooldown logger returned status 143 after recording 31 samples per card. Its exit reason was unresolved. The reviewed load result uses the vendor timing, scanner images and independent telemetry. [Final readable artifact count](../assets/images/furmark-29m57s.png) · [Timing and test output](../tests/README.md)

At a stable 41 °C core, the INNO software thermal-duration counter advanced 9.997 s in 14.92 s of idle time. It held steady in both 30 s checked CUDA intervals and advanced on returning to idle. In a second trial it followed the low-power P8 state with the same CUDA process still alive. Direct NVML readings agreed with nvidia-smi. Across 1,580 combined samples of both cards, neither showed an active thermal flag in these diagnostic trials. The upper FE separately recorded occasional software-counter increments. Their underlying causes remain open. The available sensors could report core temperature and fan-controller activity. GDDR6X junction, hotspot and VRM temperatures and the physical provenance of individual memory chips remain unknown.

The November 18 firmware audit found the X3 running `94.02.59.00.AF` and the FE records showing `94.02.4B.00.0B`. Three passes found no newer manufacturer-approved update for either exact board. A later INNO image ending in `.DD` belonged to the 370 W iCHILL X4. The manufacturer did not certify firmware currency for this individual serial number. I left the firmware and cooler as received. On November 19, after reviewing the three-card results, I accepted the X3 for normal service at 250 W per card.

## Three-card cooling and cold-boot behavior

After the stock-power tests I shut down, moved the INNO from slot 7 to 1, moved the upper FE from 3 to 4 and reinstalled the removed FE in 7. On the November 18 evening boot I verified all three identities, applied 250 W per card and read back each limit. All three negotiated Gen4 x16 under load. Each provides a separate 24 GiB device. PCIe width describes the host connection, and the 384-bit GDDR6X interface describes the on-card memory connection.

With ten case fans installed, each GPU passed a short CUDA and VRAM check. I then loaded the two adjacent FEs together for 180 seconds with the INNO idle. The upper FE peaked at 61 °C core and the lower at 52 °C, with no calculation mismatches or sampled active thermal limits. Next, all three ran Qwen for 16 minutes, including 29 measured 512-token generations. The separate full-window raw replay followed that evening.

On November 19 I installed the eleventh T30 in the top right-side opening. I left the motherboard power cables in right-side position 2, set the new fan to Advanced and daisy-chained it to the existing intakes in positions 3 and 4. It spun and faced the same way as the other two. The owner observed the matching logo orientation through the glass. The intended direction was intake. The exact motherboard header and airflow rate were unmeasured. The spare came from the earlier fan orders, so installation added $0 to this upgrade’s purchase total. I kept four front intakes, three top exhausts and one rear exhaust. After this shutdown the boot log recorded all three cards starting at 350 W. The boot service reapplied 250 W by UUID and verified each limit. Their combined 750 W budget excludes the CPU, board, fans and PSU losses. No wall-power measurement accompanied these replays.

![The whole workstation with the side panel off, showing all three RTX 3090s and the eleven case fans.](../assets/images/three-3090s-eleven-fans.jpg)

*All three cards and all eleven fans, with the side panel off.*

| Peak sensor reading | Raw Qwen, 10 fans | Qwen DFlash depth 5, 10 fans | Same DFlash replay, 11 fans |
|---|---:|---:|---:|
| INNO GPU core | 75 °C | 72 °C | 72 °C |
| Upper FE GPU core | 62 °C | 60 °C | 61 °C |
| Lower FE GPU core | 45 °C | 43 °C | 44 °C |
| Threadripper CPU | 64.0 °C | 61.875 °C | 60.5 °C |
| Hottest system DIMM | Spot sample only, D1 at 56 °C | D1 at 55 °C | D1 at 54 °C |

The fan comparison uses only the two depth-5 columns. One replay per layout and different starting temperatures limit attribution. No paired ambient-temperature measurements were available. The INNO fan command peaked at 50% with ten fans and 48% with eleven. During decode in the eleven-fan run its median board power was 157.17 W. Upper and lower FE medians were 154.34 W and 129.125 W. These are per-device medians during decode. [All eight DIMMs, per-card peaks and decode board-power summaries (CSV)](../data/third-3090-cooling.csv)

## What the capacity bought in llama.cpp

On November 18 I replayed the same frozen Qwen3.8-Flash-Next conversation using UD-Q4_K_XL, Q8_0 K/V, the BF16 vision sidecar, lazy PLE on the Intel NVMe and speculative decoding disabled. The two-card baseline for this particular comparison was **one FE and the INNO at 350 W**. The three-card run used **both FEs and the INNO at 250 W**, with a 16/16/17 layer allocation and CPU expert placement in blocks 12–15, 28–31 and 44–47. The new placement shifted about 21.1 GiB of main-model weights to GPU memory.

| Actual input depth | Two-card decode | Three-card decode | Change |
|---|---:|---:|---:|
| 4,382–5,281 | 42.61 tok/s | 52.62 tok/s | +23.5% |
| 133,430–134,326 | 27.55 tok/s | 30.40 tok/s | +10.4% |
| 261,873 | 19.49 tok/s | 20.99 tok/s | +7.7% |

Each of the eight regular bands used three fixed-length, 384-token probes. Frozen prior answers advanced the conversation between bands. The separate boundary request generated 255 tokens, reaching 262,128 total, with 247,348 prompt tokens already cached in the three-card run. Rates are engine-reported generation speeds. Card count, placement and cap changed together. With three cards held in place, I ran the same 26 requests once at each cap. At 250, 275, 300 and 350 W, boundary decode was 20.99, 21.05, 21.04 and 21.02 tok/s. At 350 W the INNO, upper FE and lower FE drew median decode board powers of 201.46, 191.70 and 162.62 W and peaked at 77, 64 and 46 °C core over the run. No sampled active thermal or hardware power-brake flags, new GPU/PCIe faults, PCIe replay increase or corrected/uncorrected system-RAM errors were recorded on that run. The strict vision check failed at 300 and 350 W and in the separate DFlash depth-7 run. The model returned the correct colors and shapes in order as objects where the request specified strings. These remain failed output-format checks. The detailed DFlash comparisons belong to the companion Qwen study. [All four raw power caps and nine input depths (CSV)](../data/third-3090-power-sweep.csv) · [All eight raw bands (CSV)](../data/third-3090-raw-decode.csv) · [Qwen architecture](https://huggingface.co/Qwen/Qwen3.8-Flash-Next)

**December 4–5, DeepSeek in AutoLab.** I run DeepSeek-V4.1-Flash-1017 UD-IQ1_M across GPU memory, system RAM and SSD-backed Engram. The five local GGUF shards total 233.2 GiB, including roughly 103 GiB for Engram. AutoLab’s selected **Performance Lab** recipe uses 16 CPU threads, a 1.50 GiB expert-cache budget shared across the three GPUs and DSpark speculative decoding, at 250 W per GPU. One cold 261,872-token request per recipe produced 256 output tokens. The original recipe read the prompt at 171.9 tok/s (25 min 23 s) and generated at 30.8 tok/s. Performance Lab read it at 330.6 tok/s (13 min 12 s) and generated at 32.5 tok/s. In a separate AutoLab coding run, the Performance Lab recipe reached review with 53 of 53 checks passing. Review readiness took 1 h 06 min 58 s. Peak core temperatures were 69 °C on the INNO, 52 °C on the upper FE and 40 °C on the lower FE. The CPU peaked at 80.25 °C and system DIMM D1 at 51 °C. The upper FE (NVIDIA index 0) showed one active software thermal reading at 45 °C. The other cards’ software counters stayed flat, and all three hardware thermal counters stayed flat. The job record establishes a completed agent workload and preserves that exception alongside its passing application checks. [DeepSeek checkpoint](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1017)

The upgrade left me with a third card I could use every day, a repeatable boot-time power setting and a measured thermal baseline for the enclosed layout. A fourth card would require its own placement, power and thermal work.
