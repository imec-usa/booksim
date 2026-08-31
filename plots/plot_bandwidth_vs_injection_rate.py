import csv
import re
from pathlib import Path

import matplotlib.pyplot as plt


BASE = Path("/home/kartik/toolbox/SCD")
INPUT_CSV = BASE / "bandwidth_file_averages.csv"
OUTPUT_CSV = BASE / "bandwidth_by_injection_rate.csv"
OUTPUT_PNG = BASE / "bandwidth_vs_injection_rate.png"


def main() -> None:
    rows = []
    with INPUT_CSV.open(newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            file_name = row["file"]
            match = re.search(r"_(0\.[0-9]+)\.csv$", file_name)
            if not match:
                continue
            injection_rate = float(match.group(1))
            rows.append(
                (
                    injection_rate,
                    file_name,
                    float(row["mean_aggregate"]),
                    float(row["mean_bisection"]),
                )
            )

    rows.sort(key=lambda item: item[0])

    with OUTPUT_CSV.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["injection_rate", "file", "mean_aggregate", "mean_bisection"])
        writer.writerows(rows)

    inj = [row[0] for row in rows]
    agg = [row[2] for row in rows]
    bis = [row[3] for row in rows]

    fig, ax = plt.subplots(figsize=(7.5, 5.0))
    ax.plot(inj, bis, marker="o", linewidth=2, label="Mean bisection")
    ax.plot(inj, agg, marker="s", linewidth=2, label="Mean aggregate")
    ax.set_xlabel("Injection rate")
    ax.set_ylabel("Mean bandwidth (as stored in source files)")
    ax.set_title("Injection rate vs mean bandwidth")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(OUTPUT_PNG, dpi=200)


if __name__ == "__main__":
    main()
