#!/usr/bin/env bash
set -euo pipefail

SIM="${SIM:-./booksim2/src/booksim}"
CONFIG="${CONFIG:-booksim2/src/examples/mesh88_lat}"
RESULT_DIR="${RESULT_DIR:-results/packet_size_sweep_2026-08-31}"
OUT_CSV="${OUT_CSV:-$RESULT_DIR/packet_size_bandwidth_summary.csv}"
LOG_FILE="${LOG_FILE:-$RESULT_DIR/packet_size_sweep.log}"

# Sweep packet size while keeping the rest of the config fixed.
# Larger packets inject more flits per packet and usually raise measured bandwidth.
# Use powers of two up to 64 by default so BookSim can finish and print summary statistics.
PACKET_SIZES=(${PACKET_SIZES:-1 2 4 8 16 32 64})

tmpdir="$(mktemp -d)"
trap 'rm -rf "$tmpdir"' EXIT
mkdir -p "$RESULT_DIR"
run_root="$RESULT_DIR/runs"
mkdir -p "$run_root"

summary_csv="$tmpdir/summary.csv"
printf 'packet_size,mean_aggregate,mean_bisection\n' > "$summary_csv"

for p in "${PACKET_SIZES[@]}"; do
  echo "=== packet_size=$p ==="
  log="$tmpdir/run_${p}.log"
  run_dir="$run_root/packet_size_${p}"
  mkdir -p "$run_dir"
  cp "$CONFIG" "$run_dir/config.txt"
  set +e
  "$SIM" "$CONFIG" print_csv_results=1 packet_size="$p" | tee "$log"
  run_status=${PIPESTATUS[0]}
  set -e
  echo "BookSim exit status: $run_status"
  {
    echo "packet_size=$p"
    echo "booksim_exit_status=$run_status"
    echo "config_copy=$run_dir/config.txt"
    echo "log=$log"
  } >> "$LOG_FILE"

  agg_line="$(grep 'Aggregate bandwidth average =' "$log" | tail -n 1 || true)"
  bis_line="$(grep 'Bisectional bandwidth average =' "$log" | tail -n 1 || true)"
  if [[ -z "$agg_line" || -z "$bis_line" ]]; then
    echo "WARN: missing bandwidth summary for packet_size=$p"
    continue
  fi

  agg_val="$(sed -n 's/.*Aggregate bandwidth average = \([^ ]*\).*/\1/p' <<< "$agg_line")"
  bis_val="$(sed -n 's/.*Bisectional bandwidth average = \([^ ]*\).*/\1/p' <<< "$bis_line")"
  if [[ -z "$agg_val" || -z "$bis_val" ]]; then
    echo "WARN: could not parse bandwidth summary for packet_size=$p"
    continue
  fi
  printf '%s,%s,%s\n' "$p" "$agg_val" "$bis_val" >> "$summary_csv"
done

mv "$summary_csv" "$OUT_CSV"
echo "Wrote $OUT_CSV" | tee -a "$LOG_FILE"
echo "Run log: $LOG_FILE" | tee -a "$LOG_FILE"
echo "To plot: python3 plots/plot_bandwidth_vs_packet_size.py" | tee -a "$LOG_FILE"
