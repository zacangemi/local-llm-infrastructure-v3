# Measurements and sources

The physical card labels stay consistent across these files. **INNO** is the new X3. In the final layout it is the top card. **Upper FE** and **lower FE** refer to the Founders Editions in motherboard slots 4 and 7. Linux assigned these cards indices 2, 0 and 1, respectively, on the commissioning boot. The FurMark **FE control** is the sole installed FE in the earlier two-card arrangement.

| Dataset | What one row represents |
|---|---|
| [Costs](costs.csv) | A historical purchase. Amounts are USD. Sum the last spending column for the incremental upgrade cost. Both FEs and the T30 were already owned. The earlier fan orders left one spare. The April order is the historical add-on price. |
| [Stock-power checks](stock-acceptance.csv) | One supervised CUDA or VRAM stage on the INNO. Elapsed seconds include the test supervisor. Peak temperatures are GPU core readings, and power is sampled board power. |
| [30-minute FurMark trace](furmark-30min.csv) | One NVML sample from one of the two installed cards. Elapsed seconds come from the original running timer. Board power is converted from milliwatts. Fan RPM columns are the two controller readings. A value of 1 in the thermal flag column would indicate a sampled active software or hardware thermal limit. |
| [Cold-boot power limits](cold-boot.csv) | One physical GPU. Before-service values come from the driver's change messages. Enforced values come from the separate readback after startup. All are watts. |
| [Fan comparison](third-3090-cooling.csv) | One sensor metric for the matched ten- and eleven-fan DFlash depth-5 replays. The change column is eleven minus ten. GPU temperatures are core readings and DIMM temperatures are system memory. GPU power rows are medians over decode. |
| [Ten-fan trace](cooling-10-fans.csv) and [eleven-fan trace](cooling-11-fans.csv) | One timestamped sample of CPU, GPU and all eight DIMM temperatures in °C. The original run phase and UTC time are preserved. Board-management DIMM sensors update less frequently and a reading can repeat across rows. |
| [Native DIMM samples](cooling-dimm-samples.csv) | One independent board-management reading for all eight DIMMs, including the edges of the monitoring window. The summary uses these 110 ten-fan and 111 eleven-fan readings. For example, ten-fan DIMM E1 reached 37 °C here and 36 °C in the time-aligned trace. |
| [Two vs. three GPUs](third-3090-raw-decode.csv) | Mean engine-reported decode rate for three probes in each of eight prompt-depth bands. Two GPUs means FE + INNO at 350 W. Three means both FEs + INNO at 250 W. The separate 261,873-token boundary result is in the [case study](../docs/third-rtx-3090.md#what-the-capacity-bought-in-llamacpp). |
| [Four power caps](third-3090-power-sweep.csv) | One depth band or the separate boundary request, in tokens/s, for the 250, 275, 300 and 350 W three-card replays. The 26 request bodies were byte-identical across all four arms. |
| [Per-card thermals at each cap](qwen-power-thermals.csv) | One card in one raw Qwen replay. Per-card peaks are over the full run. The system CPU peak, strict vision outcome and boundary decode rate repeat on all three rows for that run. |
| [DFlash decode](dflash-decode-vs-context.csv) and [elapsed time](dflash-elapsed-vs-context.csv) | Raw and DFlash at 250 W with matched expert placement. Decode is in tokens/s. Elapsed time is minutes from the first request to the recorded completion at that depth, excluding model loading. `d5_old` and `d5` are independent depth-5 runs. `d6` and `d7` are depths 6 and 7. |
| [DeepSeek cold-prompt results](deepseek-cold-prompt.csv) | One recipe reading the same cold input. Each row used 261,872 fresh tokens with zero cache reuse. Rates and clock times are rounded to the precision reported in the lab. |

## Comparison limits

The fan runs used the same engine arguments, Qwen quant, DFlash depth, power caps and frozen inputs. At the first sample the INNO was 32 °C with ten fans and 30 °C with eleven. Room temperature was not matched. The GPU fan controllers also adjusted automatically. These runs establish what happened to each component and provide a baseline for future changes.

The [cooling figure generator](plot_cooling.py) reads the two time-aligned traces. To regenerate the figure, run `python3 data/plot_cooling.py` with Matplotlib installed.

The raw Qwen sweep used one sequence, Q8_0 K/V, the BF16 vision sidecar, Intel NVMe-backed lazy PLE and a 16/16/17 layer split across the three GPUs. DFlash needed an extra block of CPU experts to fit. Its comparison therefore uses its **own** matched raw control. At the final boundary the two depth-5 runs generated at 40.24 and 28.24 tok/s. The spread matters when interpreting apparent differences between draft depths. Three prompt probes per regular band and one boundary output per run leave uncertainty about other workloads.

The thermal traces are sampled. Short excursions can fall between samples. GPU board power omits CPU, memory, fans, drives and conversion losses. None of the published values are wall-meter readings.
