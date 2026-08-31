import csv
from pathlib import Path

import matplotlib.pyplot as plt


BASE = Path("/home/kartik/toolbox/SCD")
RESULT_DIR = BASE / "results" / "packet_size_sweep_2026-08-31"
CSV_PATH = RESULT_DIR / "packet_size_bandwidth_summary.csv"
PNG_PATH = RESULT_DIR / "packet_size_bandwidth_summary.png"
PNG_TBPS_PATH = RESULT_DIR / "packet_size_bandwidth_summary_tbps.png"

OPERATING_FREQUENCY_GHZ = 30.0
CHANNEL_WIDTH_BITS = 32.0


def to_tbps(flits_per_cycle: float) -> float:
    return flits_per_cycle * OPERATING_FREQUENCY_GHZ * CHANNEL_WIDTH_BITS / 8.0 / 1000.0


def main() -> None:
    packet_size = []
    mean_agg = []
    mean_bis = []

    with CSV_PATH.open(newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            packet_size.append(float(row["packet_size"]))
            mean_agg.append(float(row["mean_aggregate"]))
            mean_bis.append(float(row["mean_bisection"]))

    fig, ax = plt.subplots(figsize=(7.5, 5.0))
    ax.plot(packet_size, mean_agg, marker="o", linewidth=2, label="Mean aggregate bandwidth")
    ax.plot(packet_size, mean_bis, marker="s", linewidth=2, label="Mean bisection bandwidth")
    ax.set_xlabel("Packet size (flits)")
    ax.set_ylabel("Mean bandwidth (flits/cycle)")
    ax.set_title("Packet size vs mean bandwidth")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(PNG_PATH, dpi=200)
    print(f"Wrote {PNG_PATH}")

    mean_agg_tbps = [to_tbps(v) for v in mean_agg]
    mean_bis_tbps = [to_tbps(v) for v in mean_bis]

    fig, ax = plt.subplots(figsize=(7.5, 5.0))
    ax.plot(packet_size, mean_agg_tbps, marker="o", linewidth=2, label="Mean aggregate bandwidth")
    ax.plot(packet_size, mean_bis_tbps, marker="s", linewidth=2, label="Mean bisection bandwidth")
    ax.set_xlabel("Packet size (flits)")
    ax.set_ylabel("Mean bandwidth (Tbps)")
    ax.set_title("Packet size vs mean bandwidth")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(PNG_TBPS_PATH, dpi=200)
    print(f"Wrote {PNG_TBPS_PATH}")


if __name__ == "__main__":
    main()
