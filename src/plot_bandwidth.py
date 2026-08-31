#!/usr/bin/env python3
"""
Plot bandwidth time series data from booksim simulations.
This script can run in real-time mode to update plots as simulation runs,
or post-process mode to plot completed simulation data.
"""

import pandas as pd
import matplotlib.pyplot as plt
import argparse
import time
import os
from pathlib import Path


def plot_bandwidth(csv_file, output_file=None, realtime=False, update_interval=1.0, frequency_ghz=30.0):
    """
    Plot bandwidth time series from CSV file.

    Args:
        csv_file: Path to bandwidth_timeseries.csv
        output_file: Optional output file to save plot (PNG, PDF, etc.)
        realtime: If True, update plot continuously as file grows
        update_interval: Seconds between plot updates in realtime mode
        frequency_ghz: Clock frequency in GHz for time conversion (default: 30.0)
    """

    if realtime:
        print(f"Monitoring {csv_file} for real-time updates...")
        print("Press Ctrl+C to stop")

        plt.ion()  # Turn on interactive mode
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))

        last_size = 0

        try:
            while True:
                if os.path.exists(csv_file):
                    current_size = os.path.getsize(csv_file)

                    # Only update if file has grown
                    if current_size != last_size:
                        try:
                            df = pd.read_csv(csv_file)

                            if not df.empty:
                                # Clear previous plots
                                ax1.clear()
                                ax2.clear()

                                # Convert time from cycles to nanoseconds
                                time_ns = df['time'] / frequency_ghz

                                # Plot aggregate bandwidth
                                ax1.plot(time_ns, df['aggregate_bandwidth_GBps'],
                                        'b-', linewidth=1.5, label='Aggregate Bandwidth')
                                ax1.set_xlabel('Time (ns)', fontsize=12)
                                ax1.set_ylabel('Aggregate Bandwidth (GB/s)', fontsize=12)
                                ax1.set_title('Network Aggregate Bandwidth vs Time', fontsize=14, fontweight='bold')
                                ax1.grid(True, alpha=0.3)
                                ax1.legend()

                                # Plot bisectional bandwidth
                                ax2.plot(time_ns, df['bisection_bandwidth_GBps'],
                                        'r-', linewidth=1.5, label='Bisectional Bandwidth')
                                ax2.set_xlabel('Time (ns)', fontsize=12)
                                ax2.set_ylabel('Bisectional Bandwidth (GB/s)', fontsize=12)
                                ax2.set_title('Network Bisectional Bandwidth vs Time', fontsize=14, fontweight='bold')
                                ax2.grid(True, alpha=0.3)
                                ax2.legend()

                                plt.tight_layout()
                                plt.draw()
                                plt.pause(0.01)

                                last_size = current_size

                        except Exception as e:
                            print(f"Error reading CSV: {e}")
                            pass

                time.sleep(update_interval)

        except KeyboardInterrupt:
            print("\nStopped real-time monitoring")
            plt.ioff()
            plt.show(block=True)

    else:
        # Post-processing mode - plot completed data
        if not os.path.exists(csv_file):
            print(f"Error: File {csv_file} not found")
            return

        print(f"Loading data from {csv_file}...")
        df = pd.read_csv(csv_file)

        if df.empty:
            print("Error: CSV file is empty")
            return

        print(f"Loaded {len(df)} data points")

        # Convert time from cycles to nanoseconds
        df['time_ns'] = df['time'] / frequency_ghz

        # Create figure with subplots
        fig = plt.figure(figsize=(14, 8))

        # Plot 1: Aggregate Bandwidth (Tbps)
        ax1 = plt.subplot(2, 1, 1)
        # Convert GB/s to Tbps: GB/s * 8 / 1000
        ax1.plot(df['time_ns'], df['aggregate_bandwidth_GBps'] * 8 / 1000,
                'b-', linewidth=1.5, label='Aggregate Bandwidth', alpha=0.8)
        ax1.set_xlabel('Time (ns)', fontsize=12)
        ax1.set_ylabel('Bandwidth (Tbps)', fontsize=12)
        ax1.set_title('Aggregate Bandwidth vs Time', fontsize=14, fontweight='bold')
        ax1.grid(True, alpha=0.3)
        ax1.legend(fontsize=11)

        # Plot 2: Bisectional Bandwidth (Tbps)
        ax2 = plt.subplot(2, 1, 2)
        # Convert GB/s to Tbps: GB/s * 8 / 1000
        ax2.plot(df['time_ns'], df['bisection_bandwidth_GBps'] * 8 / 1000,
                'r-', linewidth=1.5, label='Bisectional Bandwidth', alpha=0.8)
        ax2.set_xlabel('Time (ns)', fontsize=12)
        ax2.set_ylabel('Bandwidth (Tbps)', fontsize=12)
        ax2.set_title('Bisectional Bandwidth vs Time', fontsize=14, fontweight='bold')
        ax2.grid(True, alpha=0.3)
        ax2.legend(fontsize=11, loc='upper right')

        plt.tight_layout()

        # Print statistics
        print("\n=== Bandwidth Statistics ===")
        print(f"Aggregate Bandwidth:")
        print(f"  Mean: {df['aggregate_bandwidth_GBps'].mean():.2f} GB/s = {df['aggregate_bandwidth_GBps'].mean() * 8 / 1000:.2f} Tbps")
        print(f"  Min:  {df['aggregate_bandwidth_GBps'].min():.2f} GB/s = {df['aggregate_bandwidth_GBps'].min() * 8 / 1000:.2f} Tbps")
        print(f"  Max:  {df['aggregate_bandwidth_GBps'].max():.2f} GB/s = {df['aggregate_bandwidth_GBps'].max() * 8 / 1000:.2f} Tbps")
        print(f"\nBisectional Bandwidth:")
        print(f"  Mean: {df['bisection_bandwidth_GBps'].mean():.2f} GB/s = {df['bisection_bandwidth_GBps'].mean() * 8 / 1000:.2f} Tbps")
        print(f"  Min:  {df['bisection_bandwidth_GBps'].min():.2f} GB/s = {df['bisection_bandwidth_GBps'].min() * 8 / 1000:.2f} Tbps")
        print(f"  Max:  {df['bisection_bandwidth_GBps'].max():.2f} GB/s = {df['bisection_bandwidth_GBps'].max() * 8 / 1000:.2f} Tbps")

        # Save figure if output file specified
        if output_file:
            print(f"\nSaving plot to {output_file}...")
            plt.savefig(output_file, dpi=300, bbox_inches='tight')
            print("Done!")

        plt.show()


def main():
    parser = argparse.ArgumentParser(
        description='Plot bandwidth time series from booksim simulations',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Plot a completed simulation
  python plot_bandwidth.py bandwidth_timeseries.csv

  # Real-time monitoring (updates as simulation runs)
  python plot_bandwidth.py bandwidth_timeseries.csv --realtime

  # Save plot to file
  python plot_bandwidth.py bandwidth_timeseries.csv -o bandwidth_plot.png

  # Real-time with faster updates
  python plot_bandwidth.py bandwidth_timeseries.csv --realtime --interval 0.5
        """
    )

    parser.add_argument('csv_file',
                       help='Path to bandwidth_timeseries.csv file')
    parser.add_argument('-o', '--output',
                       help='Save plot to file (e.g., plot.png, plot.pdf)')
    parser.add_argument('-r', '--realtime',
                       action='store_true',
                       help='Monitor file in real-time and update plot')
    parser.add_argument('-i', '--interval',
                       type=float,
                       default=1.0,
                       help='Update interval in seconds for real-time mode (default: 1.0)')
    parser.add_argument('-f', '--frequency',
                       type=float,
                       default=30.0,
                       help='Clock frequency in GHz for time conversion (default: 30.0)')

    args = parser.parse_args()

    plot_bandwidth(args.csv_file, args.output, args.realtime, args.interval, args.frequency)


if __name__ == '__main__':
    main()
