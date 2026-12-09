"""Regenerate the fan-comparison figure from the two archived thermal traces."""

import csv
from datetime import datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator


DATA = Path(__file__).resolve().parent
SERIES = (
    ("inno_c", "INNO core", "#a2391b", "-"),
    ("upper_fe_c", "Upper FE core", "#155d99", "-"),
    ("lower_fe_c", "Lower FE core", "#319183", "-"),
    ("cpu_c", "Threadripper CPU", "#79717d", ":"),
    ("DIMMD1_Temp", "System DIMM D1", "#926900", "--"),
)


def main():
    fig, axes = plt.subplots(1, 2, sharex=True, sharey=True, figsize=(11, 4.7))
    for ax, fans in zip(axes, (10, 11)):
        with (DATA / f"cooling-{fans}-fans.csv").open() as f:
            samples = list(csv.DictReader(f))
        timestamps = [datetime.fromisoformat(row["utc"]) for row in samples]
        minutes = [(t - timestamps[0]).total_seconds() / 60 for t in timestamps]
        for field, label, color, style in SERIES:
            values = [float(r[field]) if r[field] else float("nan") for r in samples]
            ax.plot(minutes, values, label=label, color=color, linestyle=style, linewidth=1.6)
        ax.set_title(f"{fans} case fans", loc="left", fontsize=13, fontweight="bold")
        ax.set_xlabel("Minutes from first sample")
        ax.set_ylim(20, 80)
        ax.xaxis.set_major_locator(MultipleLocator(2))
        ax.grid(axis="y", color="#dddddd", linewidth=0.6)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("Temperature (°C)")
    fig.suptitle("One more side intake during the same Qwen replay", x=0.08,
                 ha="left", fontsize=17, fontweight="bold")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", ncol=5, frameon=False)
    fig.subplots_adjust(left=0.08, right=0.98, bottom=0.23, top=0.80, wspace=0.12)
    fig.savefig(DATA.parent / "assets/images/cooling-replays.png", dpi=155, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
