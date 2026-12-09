"""Cross-check the published results using the included data and Python 3."""

import csv
import json
import re
from decimal import Decimal
from pathlib import Path
from statistics import median


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RESULTS = ROOT / "tests" / "results"


def rows(name):
    with (DATA / name).open(newline="") as stream:
        return list(csv.DictReader(stream))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_costs():
    ledger = rows("costs.csv")
    for row in ledger:
        parts = ("usd_item", "usd_protection", "usd_shipping", "usd_tax")
        require(sum(Decimal(row[k]) for k in parts) == Decimal(row["usd_delivered"]), row["item"])
    added = sum(Decimal(row["usd_spent_on_this_upgrade"]) for row in ledger)
    require(added == Decimal("1765.16"), "incremental cost")


def check_acceptance():
    identity = json.loads((RESULTS / "ampere-check.json").read_text())
    require(identity["observed_sm_ids"] == list(range(82)), "SM coverage")
    require(identity["integer_mismatches"] == identity["bf16_tensor_mismatches"] == 0, "CUDA mismatches")
    log = (RESULTS / "vram-patterns.txt").read_text()
    gib = Decimal(re.search(r"^target_vram_gib=([\d.]+)", log, re.M)[1])
    cycles = int(re.search(r"completed (\d+) full verified pattern cycles", log)[1])
    tib = Decimal(re.search(r"^verified_tib=([\d.]+)", log, re.M)[1])
    require(round(gib * 5 * cycles / 1024, 3) == tib, "cumulative VRAM coverage")

    furmark = json.loads((RESULTS / "furmark-30min.json").read_text())
    vendor_log = (RESULTS / "furmark-vendor-finish.txt").read_text()
    require(f"{furmark['vendor_duration_ms']} ms" in vendor_log, "vendor duration")
    trace = [r for r in rows("furmark-30min.csv") if r["card"] == "INNO"]
    final = [r for r in trace if float(r["elapsed_s"]) >= furmark["requested_seconds"] - 120]
    require(max(int(r["core_c"]) for r in trace) == furmark["inno_peak_core_c"], "core peak")
    require({int(r["core_c"]) for r in final} == {furmark["inno_final_120s_core_c"]}, "settled core")
    require(median(float(r["board_power_w"]) for r in final) == furmark["inno_final_120s_median_power_w"], "settled power")
    require(sum(int(r["active_thermal_flag"]) for r in trace) == furmark["active_thermal_samples"], "thermal flags")


def check_cooling():
    paired = {r["metric"]: r for r in rows("third-3090-cooling.csv")}
    fields = {"upper_fe_c": "Upper FE peak core C", "lower_fe_c": "Lower FE peak core C",
              "inno_c": "INNO peak core C", "cpu_c": "CPU peak C"}
    dimm_samples = rows("cooling-dimm-samples.csv")
    for fans, column in [(10, "ten_fans"), (11, "eleven_fans")]:
        trace = rows(f"cooling-{fans}-fans.csv")
        for field, metric in fields.items():
            peak = max(Decimal(r[field]) for r in trace if r[field])
            require(peak == Decimal(paired[metric][column]), f"{fans} fans / {metric}")
        dimms = [r for r in dimm_samples if int(r["case_fans"]) == fans]
        for slot in "ABCDEFGH":
            field = f"DIMM{slot}1_Temp"
            peak = max(Decimal(r[field]) for r in dimms)
            require(peak == Decimal(paired[f"{field} peak C"][column]), f"{fans} fans / {field}")
    for metric, r in paired.items():
        require(Decimal(r["eleven_fans"]) - Decimal(r["ten_fans"]) == Decimal(r["change_eleven_minus_ten"]), metric)
    boot = rows("cold-boot.csv")
    require({r["card"] for r in boot} == {"Upper FE", "Lower FE", "INNO"}, "boot inventory")
    require(all((r["before_service_w"], r["limit_after_service_w"], r["enforced_limit_after_service_w"])
                == ("350", "250", "250") for r in boot), "boot readback")


def check_power_sweep():
    boundary = next(r for r in rows("third-3090-power-sweep.csv") if r["band"] == "boundary")
    observations = rows("qwen-power-thermals.csv")
    for cap in (250, 275, 300, 350):
        cards = [r for r in observations if int(r["cap_w_per_gpu"]) == cap]
        require({r["card"] for r in cards} == {"INNO", "Upper FE", "Lower FE"}, f"inventory at {cap} W")
        expected = Decimal(boundary[f"tps_{cap}w"])
        require(all(Decimal(r["system_boundary_decode_tps"]) == expected for r in cards), f"{cap} W decode")


if __name__ == "__main__":
    check_costs()
    check_acceptance()
    check_cooling()
    check_power_sweep()
    print("Verified purchase arithmetic, GPU acceptance, cooling, cold-boot limits and four-cap boundary results.")
