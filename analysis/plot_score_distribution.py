"""
plot_score_distribution.py — AMR Fleet Analytics, Phase 2A

Histogram of Isolation Forest scores for the 234 Mar5 missions the model
scores: the 208-mission training baseline vs the 26 held-out Mar5 missions,
with the Normal/Warning and Warning/Critical thresholds marked.

Reads anomaly_pipeline/anomaly_scores_294.csv (from batch_score.py), the
baseline ID list, and the thresholds from backend/ml/model_metadata.json.
Writes docs/images/score_distribution.png. Run from any directory:
    python analysis/plot_score_distribution.py

Requires: pandas, numpy, matplotlib (see requirements-analysis.txt)
"""

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SCORES_FILE = ROOT / "anomaly_pipeline" / "anomaly_scores_294.csv"
BASELINE_FILE = ROOT / "anomaly_pipeline" / "baseline_208_mission_ids.csv"
METADATA_FILE = ROOT / "backend" / "ml" / "model_metadata.json"
OUTPUT_FILE = ROOT / "docs" / "images" / "score_distribution.png"

# Validated categorical pair (light surface): blue, orange.
SURFACE = "#fcfcfb"
TEXT_PRIMARY = "#0b0b0b"
TEXT_SECONDARY = "#52514e"
GRID = "#e4e3df"
BASELINE_COLOR = "#2a78d6"
HELD_OUT_COLOR = "#eb6834"
BIN_WIDTH = 0.02


def main():
    scores = pd.read_csv(SCORES_FILE)
    baseline_ids = set(pd.read_csv(BASELINE_FILE)["mission_id"])
    with open(METADATA_FILE) as f:
        thresholds = json.load(f)["if_thresholds"]

    mar5 = scores[(scores["mission_name"] == "Mar5") & scores["if_score"].notna()]
    in_baseline = mar5["mission_id"].isin(baseline_ids)
    baseline = mar5.loc[in_baseline, "if_score"]
    held_out = mar5.loc[~in_baseline, "if_score"]
    print(f"Mar5 scored: {len(mar5)} (baseline {len(baseline)}, held-out {len(held_out)})")

    # Bin edges anchored on the Normal/Warning threshold, so no bar straddles a
    # threshold (0.75 - 0.55 is a whole number of bins).
    anchor = thresholds["normal_max"]
    lo = anchor + np.floor((mar5["if_score"].min() - anchor) / BIN_WIDTH) * BIN_WIDTH
    hi = anchor + np.ceil((mar5["if_score"].max() - anchor) / BIN_WIDTH) * BIN_WIDTH
    bins = np.round(np.arange(lo, hi + BIN_WIDTH / 2, BIN_WIDTH), 6)

    fig, ax = plt.subplots(figsize=(10, 5), dpi=150)
    fig.patch.set_facecolor(SURFACE)
    ax.set_facecolor(SURFACE)

    ax.hist(
        [baseline, held_out], bins=bins, stacked=True,
        color=[BASELINE_COLOR, HELD_OUT_COLOR],
        edgecolor=SURFACE, linewidth=1.5,
        label=[f"Training baseline (n={len(baseline)})", f"Held-out Mar5 (n={len(held_out)})"],
        zorder=2,
    )

    ymax = ax.get_ylim()[1]
    for value, name in [(thresholds["normal_max"], "Warning"), (thresholds["warning_max"], "Critical")]:
        ax.axvline(value, color=TEXT_SECONDARY, linestyle="--", linewidth=1.2, zorder=3)
        ax.text(value + 0.004, ymax * 0.97, f"{name} ≥ {value}", color=TEXT_SECONDARY,
                fontsize=10, va="top", ha="left")

    ax.set_title("Isolation Forest scores, 234 Mar5 missions", color=TEXT_PRIMARY,
                 fontsize=14, loc="left", pad=34)
    ax.set_xlabel("if_score (higher = more anomalous)", color=TEXT_PRIMARY, fontsize=11)
    ax.set_ylabel("Number of missions", color=TEXT_PRIMARY, fontsize=11)
    ax.tick_params(colors=TEXT_SECONDARY, labelsize=10)
    ax.grid(axis="y", color=GRID, linewidth=0.8, zorder=0)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GRID)

    legend = ax.legend(loc="lower left", bbox_to_anchor=(0.0, 1.0), ncol=2, frameon=False,
                       fontsize=10, borderaxespad=0.3, handlelength=1.2)
    for text in legend.get_texts():
        text.set_color(TEXT_PRIMARY)

    fig.tight_layout()
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUTPUT_FILE, facecolor=SURFACE)
    print(f"Saved {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
