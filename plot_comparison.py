import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# Read the data files
baseline_path = 'scale-sim_v3_data/results_transformer_fwd_os/GoogleTPU_v1_os/TIME_REPORT.csv'
crater_path = 'scale-sim_v3_data/results_transformer_fwd_os_crater_no_skew/GoogleTPU_v1_os/TIME_REPORT.csv'

baseline_df = pd.read_csv(baseline_path)
crater_df = pd.read_csv(crater_path)

# Clean column names (remove spaces)
baseline_df.columns = baseline_df.columns.str.strip()
crater_df.columns = crater_df.columns.str.strip()

# Create bar plot comparison with log scale
fig, ax = plt.subplots(figsize=(18, 7))

x = np.arange(len(baseline_df['LayerID']))
width = 0.35

bars1 = ax.bar(x - width/2, baseline_df['Time (us)'], width, label='Baseline Proxy', alpha=0.8, color='steelblue')
bars2 = ax.bar(x + width/2, crater_df['Time (us)'], width, label='Crater (No Skew)', alpha=0.8, color='coral')

ax.set_xlabel('Layer', fontsize=13, fontweight='bold')
ax.set_ylabel('Cycles (μs) - Log Scale', fontsize=13, fontweight='bold')
ax.set_title('Crater vs Baseline Proxy - Time per Layer Comparison (Normalized)', fontsize=15, fontweight='bold', pad=20)
ax.set_xticks(x)
ax.set_xticklabels(baseline_df['LayerID'])
ax.legend(fontsize=12, loc='upper right')
ax.grid(True, alpha=0.3, axis='y', which='both', linestyle='-', linewidth=0.5)
ax.set_yscale('log')

# Rotate x-labels for better readability
plt.xticks(rotation=90, fontsize=8)
plt.yticks(fontsize=10)

plt.tight_layout()
plt.savefig('comparison_barplot.png', dpi=300, bbox_inches='tight')
print("Saved bar plot comparison as 'comparison_barplot.png'")

# Print summary statistics
print("\n=== Summary Statistics ===")
print(f"\nBaseline Proxy:")
print(f"  Total time: {baseline_df['Time (us)'].sum():,} us")
print(f"  Mean time per layer: {baseline_df['Time (us)'].mean():.2f} us")
print(f"  Max time: {baseline_df['Time (us)'].max():,} us (Layer {baseline_df.loc[baseline_df['Time (us)'].idxmax(), 'LayerID']})")

print(f"\nCrater (No Skew):")
print(f"  Total time: {crater_df['Time (us)'].sum():,} us")
print(f"  Mean time per layer: {crater_df['Time (us)'].mean():.2f} us")
print(f"  Max time: {crater_df['Time (us)'].max():,} us (Layer {crater_df.loc[crater_df['Time (us)'].idxmax(), 'LayerID']})")

print(f"\nSpeedup: {baseline_df['Time (us)'].sum() / crater_df['Time (us)'].sum():.2f}x")

plt.show()
