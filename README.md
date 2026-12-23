# Adding a Third RTX 3090 to My AI Cluster

[![Repository validation](https://github.com/zacangemi/local-llm-infrastructure-v3/actions/workflows/validate.yml/badge.svg)](https://github.com/zacangemi/local-llm-infrastructure-v3/actions/workflows/validate.yml)

My third RTX 3090 cost more than my first two combined. The feature I paid for was its two-slot cooler. It gave me 72 GiB of aggregate GPU memory and left an intake gap for the top card, all inside the Phanteks case I already owned.

**The upgrade cost $1,765.16 delivered.** I accepted the used INNO3D for daily inference after testing it at its stock 350 W limit, then testing the three cards together at 250 W each. On a subsequent DeepSeek AutoLab coding job, the three GPU cores peaked at **69, 52 and 40 °C** from top to bottom.

[Read the published blog post](https://blog.zacharycangemi.com/2026/12/08/what-it-took-to-fit-a-third-rtx-3090-in-my-ai-workstation/) · [Full engineering write-up](docs/third-rtx-3090.md) · [Test methods and results](tests/README.md) · [Download the measurements](data/README.md)

<img src="assets/images/three-3090s-installed.jpg" alt="Three RTX 3090s installed in the workstation. The INNO3D sits in slot 1 with an open row beneath its fans, above the two Founders Editions in slots 4 and 7." width="520">

*The layout I kept. The INNO in slot 1, an open row under its fans, then the two Founders Editions in slots 4 and 7.*

![Rear expansion rows before and after the upgrade. The intake gap moves from row 6 between the two Founders Editions to row 3 below the INNO.](assets/images/third-3090-slot-layout.png)

## Buying the card

On November 6, 2026, I bid $1,600 on an INNO3D RTX 3090 X3. The winning bid displayed was $1,606. I asked the seller about a second unit of the same model. On November 9, I bought it for $1,600 Buy It Now, plus $25 shipping and $140.16 tax. My original FEs had cost $629.96 and $699.99 before extras. I already owned the PSU, both GPU power cables for the INNO and the spare case fan. [Itemized costs](data/costs.csv)

![Front of the INNO3D GeForce RTX 3090 X3, a two-slot card with three axial fans.](assets/images/inno3d-x3-front.jpg)

*The INNO3D GeForce RTX 3090 X3. Three fans, two slots.*

## The three configurations I actually tested

| Stage | Motherboard connectors | What I wanted to learn |
|---|---|---|
| Used-card acceptance, November 18 | FE in 3, INNO in 7. Both at 350 W. | Could the used card compute correctly, retain VRAM patterns and sustain its stock load? The FE stayed idle during FurMark and joined the INNO for inference. |
| Three-card commissioning, November 18 | INNO in 1, upper FE in 4, lower FE in 7. Ten case fans. | Could the adjacent FEs breathe, and could all three finish a full-window inference replay? I started at 250 W per card and tested four power settings. |
| Final cooling check, November 19 | Same slots, 250 W per card. Eleven case fans. | Did the top-right intake change temperatures on a matched run? Did the power limits survive shutdown? |

The case has eleven rear expansion rows. A three-slot FE in motherboard connector 7 extends into rows 8–9. The spare row sits **between the INNO and the upper FE**. All three cards reached PCIe 4.0 ×16 under load. They connect directly to the ASUS Pro WS WRX90E-SAGE SE, without a riser or NVLink bridge. The Threadripper PRO 9955WX, 128 GB of ECC DDR5 at 6000 MT/s and Corsair AX1600i carried over from V2. [Original two-card workstation](https://github.com/zacangemi/local-llm-infrastructure-v2)

## What the tests showed

| Question | Measured result |
|---|---|
| Is this consistent with a 24 GiB Ampere 3090? | The driver reported 24,576 MiB and a 384-bit interface. Native Ampere code ran on **82 of 82 SMs**. All 167,936 integer and 256 BF16 results matched. [CUDA output](tests/results/ampere-check.json) |
| How much memory was actually checked? | Five patterns exercised **21.75 GiB** through **598 complete cycles**, with zero mismatches. That is 63.508 TiB of cumulative comparisons over the same allocation. [VRAM log](tests/results/vram-patterns.txt) |
| Did the used card sustain stock power? | During 30 minutes of Vulkan FurMark the INNO peaked at **77 °C core** and held **75 °C** through the final two minutes at a median **349.648 W**. The scanner showed zero artifacts at 29:57. [Scanner screenshot](assets/images/furmark-29m57s.png) · [Vendor finish log](tests/results/furmark-vendor-finish.txt) |
| Did the eleventh fan help? | On matched Qwen depth-5 replays the INNO peaked at **72 → 72 °C**, with peak fan command **50 → 48%**. The upper and lower FEs each rose 1 °C. CPU peak fell from 61.875 to 60.5 °C and the hottest DIMM from 55 to 54 °C. One run per layout and different starting temperatures limit the inference. [10 vs. 11 fans](data/third-3090-cooling.csv) |
| Did the caps survive a cold boot? | All three reverted to 350 W. The startup service reapplied 250 W by UUID and verified the enforced limit on each card. [Boot readback](data/cold-boot.csv) |
| What did the third GPU buy in Qwen? | About 21.1 GiB more main-model weights on GPU. Raw decode rose from **42.61 to 52.62 tok/s** near the start and **19.49 to 20.99 tok/s** at 261,873 input tokens. The two-card and three-card configurations also differed in placement and power caps. [Run conditions and results](docs/third-rtx-3090.md#what-the-capacity-bought-in-llamacpp) |

The eleventh Phanteks T30 was already on the shelf. Routing motherboard power cables through the highest opening pulled them too tight. I left the cables in right-side position 2 and daisy-chained the new intake in position 1 to the fans in positions 3 and 4. That gave me four front and three side intakes, plus three top and one rear exhaust. The Noctua CPU cooler is separate.

![The whole workstation with the side panel off, showing all three RTX 3090s and the eleven case fans.](assets/images/three-3090s-eleven-fans.jpg)

*All three cards and all eleven fans, with the side panel off.*

![GPU core, CPU and hottest system DIMM temperatures over both matched full-context replays, one chart per fan layout.](assets/images/cooling-replays.png)

## What runs on it

AutoLab runs DeepSeek-V4.1-Flash-1017 UD-IQ1_M with llama.cpp across the three GPUs, system RAM and SSD-backed Engram. On the same cold 261,872-token input, tuning the recipe on this hardware cut prompt processing from **25 min 23 s to 13 min 12 s**. Generation went from 30.8 to 32.5 tok/s. A separate coding job using that recipe reached review in **1 h 06 min 58 s** with **53/53 checks passing**. [Cold-prompt comparison](data/deepseek-cold-prompt.csv)

The remaining hardware uncertainty is temperature inside the card. Linux exposed GPU core readings and fan controllers. It did not expose GDDR6X junction or hotspot temperatures on this setup. I also reproduced a software thermal counter advancing at cool idle. The recorded behavior and the decision to keep the cooler and firmware as received are in the [acceptance record](docs/third-rtx-3090.md#used-card-acceptance-november-18).
