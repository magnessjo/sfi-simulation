#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "numpy",
#   "matplotlib",
#   "scipy",
# ]
# ///

"""
Server Farm Inc. (SFI) - Platform Upgrade Cost Simulation
Monte Carlo simulation using triangular distributions to compare
Windows migration vs. Unix continuation options.

ENCE 662 Spring 2026 - Josh Magness
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from scipy import stats

# ─────────────────────────────────────────────
# Configuration
# ─────────────────────────────────────────────
N_SIMULATIONS = 100_000
RNG_SEED = 42

# ─────────────────────────────────────────────
# Triangular distribution parameters
# (low, mode, high) all in USD
# ─────────────────────────────────────────────
WINDOWS = {
    "Hardware":  (130_000, 170_000, 230_000),
    "Software":  (240_000, 300_000, 600_000),
    "Training":  (  5_000,   8_000,  15_000),
}

UNIX = {
    "Hardware":  ( 70_000, 120_000, 275_000),
    "Software":  (225_000, 315_000, 530_000),
    "Training":  (  5_000,  10_000,  18_500),
}


def triangular_sample(low: float, mode: float, high: float,
                       n: int, rng: np.random.Generator) -> np.ndarray:
    """Draw n samples from a triangular distribution."""
    c = (mode - low) / (high - low)          # scipy shape parameter
    return stats.triang.rvs(c, loc=low, scale=high - low, size=n,
                             random_state=rng)


def run_simulation(params: dict, n: int,
                   rng: np.random.Generator) -> np.ndarray:
    """Simulate total costs for one platform option."""
    costs = [
        triangular_sample(*bounds, n, rng)
        for bounds in params.values()
    ]
    return np.add.reduce(costs)


def build_figure(win_totals: np.ndarray,
                 unix_totals: np.ndarray) -> plt.Figure:
    """Build and return the multi-panel summary figure."""
    fig = plt.figure(figsize=(14, 10))
    fig.suptitle("Server Farm Inc. — Platform Upgrade Cost Simulation\n"
                 f"({N_SIMULATIONS:,} Monte Carlo trials)",
                 fontsize=14, fontweight="bold", y=0.98)

    gs = gridspec.GridSpec(2, 2, figure=fig, hspace=0.38, wspace=0.32)

    BLUE  = "#2563EB"
    GREEN = "#16A34A"
    ALPHA = 0.65
    BINS  = 120

    # ── Panel 1: Overlapping total-cost histograms ──────────────────────
    ax1 = fig.add_subplot(gs[0, :])
    ax1.hist(win_totals  / 1e6, bins=BINS, alpha=ALPHA, color=BLUE,
             label="Windows", density=True)
    ax1.hist(unix_totals / 1e6, bins=BINS, alpha=ALPHA, color=GREEN,
             label="Unix",    density=True)

    for totals, color, label in [
            (win_totals,  BLUE,  "Windows mean"),
            (unix_totals, GREEN, "Unix mean")]:
        ax1.axvline(totals.mean() / 1e6, color=color, linewidth=2,
                    linestyle="--", label=f"{label}: ${totals.mean()/1e6:.3f}M")

    ax1.set_xlabel("Total Cost ($ millions)")
    ax1.set_ylabel("Probability Density")
    ax1.set_title("Total Upgrade Cost Distribution")
    ax1.legend(fontsize=9)

    # ── Panel 2: CDF comparison ─────────────────────────────────────────
    ax2 = fig.add_subplot(gs[1, 0])
    for totals, color, label in [
            (win_totals,  BLUE,  "Windows"),
            (unix_totals, GREEN, "Unix")]:
        sorted_v = np.sort(totals) / 1e6
        cdf = np.arange(1, len(sorted_v) + 1) / len(sorted_v)
        ax2.plot(sorted_v, cdf, color=color, linewidth=1.5, label=label)
    ax2.set_xlabel("Total Cost ($ millions)")
    ax2.set_ylabel("Cumulative Probability")
    ax2.set_title("Cumulative Distribution (CDF)")
    ax2.legend(fontsize=9)
    ax2.grid(True, linestyle=":", alpha=0.5)

    # ── Panel 3: Cost-savings distribution (Unix − Windows) ─────────────
    ax3 = fig.add_subplot(gs[1, 1])
    savings = (unix_totals - win_totals) / 1e6      # positive = Windows cheaper
    ax3.hist(savings, bins=BINS, color="#9333EA", alpha=0.75, density=True)
    ax3.axvline(0, color="black", linewidth=1.5, linestyle="-")
    ax3.axvline(savings.mean(), color="#9333EA", linewidth=2,
                linestyle="--", label=f"Mean savings: ${savings.mean():.3f}M")
    ax3.fill_betweenx([0, ax3.get_ylim()[1] or 1],
                      0, savings.max(), alpha=0.07, color=BLUE,
                      label="Windows cheaper →")
    ax3.set_xlabel("Unix − Windows Cost ($ millions)")
    ax3.set_ylabel("Probability Density")
    ax3.set_title("Cost Savings if Windows Chosen\n(positive = Windows cheaper)")
    ax3.legend(fontsize=8)
    ax3.grid(True, linestyle=":", alpha=0.5)

    return fig


# ─────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────
OUTPUT_PATH = "cost_simulation.png"


def main() -> None:
    rng = np.random.default_rng(RNG_SEED)

    win_totals  = run_simulation(WINDOWS, N_SIMULATIONS, rng)
    unix_totals = run_simulation(UNIX,    N_SIMULATIONS, rng)

    fig = build_figure(win_totals, unix_totals)
    fig.savefig(OUTPUT_PATH, dpi=150, bbox_inches="tight")


if __name__ == "__main__":
    main()
