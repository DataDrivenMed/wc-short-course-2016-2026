"""
Generate 8 publication-grade, Clean Editorial Light (NYT Upshot / FiveThirtyEight inspired)
300-DPI PNG charts for the World Short Course Championships (2016-2026) portfolio & Swimming X.
"""

from __future__ import annotations

import json
import os

import matplotlib as mpl
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import pandas as pd

WORKSPACE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(WORKSPACE, "data")
METRIC_DIR = os.path.join(WORKSPACE, "outputs", "metrics")
CHART_DIR = os.path.join(WORKSPACE, "outputs", "charts")
os.makedirs(CHART_DIR, exist_ok=True)

# Clean Editorial Light Palette
BG = "#FAF8F5"
CARD_BG = "#F3EFE9"
NAVY = "#0F2942"
TEAL = "#1F7A8C"
CORAL = "#E05A47"
GOLD = "#C8963E"
SLATE = "#5C6F82"
LIGHT_SLATE = "#9AA8B6"
GRID = "#E5E0D8"
GREEN = "#2E7D5B"

mpl.rcParams.update(
    {
        "figure.facecolor": BG,
        "axes.facecolor": BG,
        "savefig.facecolor": BG,
        "font.family": "sans-serif",
        "font.sans-serif": ["Segoe UI", "DejaVu Sans", "Arial", "Helvetica"],
        "text.color": NAVY,
        "axes.labelcolor": NAVY,
        "xtick.color": SLATE,
        "ytick.color": NAVY,
        "axes.edgecolor": GRID,
        "axes.linewidth": 0.9,
        "grid.color": GRID,
        "grid.linewidth": 0.8,
        "axes.spines.top": False,
        "axes.spines.right": False,
    }
)


def add_header_footer(fig: plt.Figure, title: str, subtitle: str, footer: str) -> None:
    fig.text(0.055, 0.945, title, fontsize=16.5, fontweight="bold", color=NAVY, va="top")
    fig.text(0.055, 0.895, subtitle, fontsize=10.5, color=SLATE, va="top")
    fig.text(0.055, 0.022, footer, fontsize=8.3, color=SLATE, va="bottom")
    # Thin editorial top rule
    line = mpl.lines.Line2D([0.055, 0.945], [0.972, 0.972], transform=fig.transFigure, color=NAVY, lw=2.2)
    fig.add_artist(line)


def save_fig(fig: plt.Figure, filename: str) -> None:
    out = os.path.join(CHART_DIR, filename)
    fig.savefig(out, dpi=300, facecolor=BG)
    plt.close(fig)
    print(f"Saved {filename}")


def chart_01_speed_inflation_time_travel() -> None:
    df = pd.read_csv(os.path.join(METRIC_DIR, "metric1_speed_inflation.csv"))

    # Select top 12 biggest gainers + bottom 2 (including lone holdout) for clean visual punch
    top_df = df.head(11)
    bot_df = df.tail(3)
    show = pd.concat([top_df, bot_df], ignore_index=True).iloc[::-1].reset_index(drop=True)

    fig = plt.figure(figsize=(12.5, 7.6))
    add_header_footer(
        fig,
        "The Time-Travel Test: 28 of 34 Windsor 2016 Champions Miss the 2026 Podium",
        "Gold-medal speed gain (2016 → 2026) across the 34-event matched panel, and where 2016 Gold would place in Beijing 2026",
        "Source: Official World Aquatics LENEX Results (Windsor 2016 vs. Beijing 2026) | 34 matched individual finals (Top-8 standardized)",
    )

    # Top summary bar: where all 34 Windsor 2016 Golds finish in 2026
    ax_bar = fig.add_axes([0.055, 0.765, 0.89, 0.075])
    ax_bar.set_facecolor(BG)
    counts = [
        int((df["t16_gold_place_in_2026"] == 1).sum()),
        int(((df["t16_gold_place_in_2026"] >= 2) & (df["t16_gold_place_in_2026"] <= 3)).sum()),
        int(((df["t16_gold_place_in_2026"] >= 4) & (df["t16_gold_place_in_2026"] <= 8)).sum()),
        int((df["t16_gold_place_in_2026"] >= 9).sum()),
    ]
    labels = [
        f"Still Gold ({counts[0]})",
        f"Silver/Bronze ({counts[1]})",
        f"4th–8th: Misses Podium ({counts[2]})",
        f"Outside Top 8 ({counts[3]})",
    ]
    colors = [GOLD, TEAL, SLATE, CORAL]
    left = 0
    for c, lbl, col in zip(counts, labels, colors):
        ax_bar.barh(0, c, left=left, height=0.58, color=col, edgecolor=BG, linewidth=1.5)
        if c >= 4:
            ax_bar.text(
                left + c / 2,
                0,
                lbl,
                ha="center",
                va="center",
                color="white",
                fontsize=9.3,
                fontweight="bold",
            )
        left += c
    # Callout for the lone 1 Gold
    ax_bar.annotate(
        "1 Still Gold (Hosszú 400 IM)",
        xy=(0.5, 0.30),
        xytext=(2.5, 0.56),
        fontsize=8.5,
        fontweight="bold",
        color=GOLD,
        arrowprops=dict(arrowstyle="->", color=GOLD, lw=1.0),
    )
    ax_bar.set_xlim(0, 34)
    ax_bar.set_ylim(-0.45, 0.75)
    ax_bar.axis("off")

    # Main horizontal lollipop chart
    ax = fig.add_axes([0.23, 0.125, 0.67, 0.605])
    y = np.arange(len(show))
    ax.axvline(0, color=NAVY, lw=1.0, zorder=2)
    ax.grid(axis="x", linestyle="--", alpha=0.6, zorder=0)

    for idx, row in show.iterrows():
        val = row["gold_gain_pct"]
        place26 = int(row["t16_gold_place_in_2026"])
        col = CORAL if place26 >= 9 else (GOLD if place26 == 1 else (TEAL if row["gender_label"] == "Men" else "#3B6E8C"))
        ax.hlines(idx, 0, val, color=col, lw=3.0, zorder=3)
        ax.scatter(val, idx, color=col, s=75, zorder=4, edgecolors="white", linewidth=0.8)

        badge = "OUTSIDE TOP 8" if place26 >= 9 else ("STILL GOLD" if place26 == 1 else f"#{place26} in 2026")
        if val >= 0:
            txt_x = val + 0.09
            ha = "left"
        else:
            # Place negative-bar label cleanly to the right of the zero axis so it never collides with y-labels
            txt_x = 0.12
            ha = "left"
        ax.text(
            txt_x,
            idx,
            f"{val:+.2f}%  ({badge})",
            va="center",
            ha=ha,
            fontsize=8.8,
            fontweight="bold" if (place26 >= 9 or place26 == 1) else "normal",
            color=CORAL if place26 >= 9 else (GOLD if place26 == 1 else NAVY),
        )

    # Separator line between top 11 and bottom 3
    ax.axhline(2.5, color=LIGHT_SLATE, linestyle=":", lw=1.1)
    ax.text(4.85, 2.55, "Slowest-improving / lone holdout ↓", fontsize=8.2, color=SLATE, ha="right", style="italic")

    ax.set_yticks(y)
    ax.set_yticklabels(show["event_name"], fontsize=9.4, fontweight="bold")
    ax.set_xlim(-0.85, 6.2)
    ax.set_xlabel("Gold-Medal Speed Gain from 2016 to 2026 (%)", fontsize=10, fontweight="bold", labelpad=8)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)

    save_fig(fig, "01_speed_inflation_time_travel.png")


def chart_02_yearly_speed_vs_compression() -> None:
    ys = pd.read_csv(os.path.join(METRIC_DIR, "metric1_yearly_speed_index.csv"))
    comp = pd.read_csv(os.path.join(METRIC_DIR, "metric2_finals_compression.csv"))

    comp_yr = (
        comp.groupby(["year", "city"])
        .agg(med_fci=("fci_pct", "median"), med_pod=("podium_spread_pct", "median"))
        .reset_index()
    )

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.0, 6.2))
    fig.subplots_adjust(left=0.065, right=0.955, top=0.80, bottom=0.14, wspace=0.22)
    add_header_footer(
        fig,
        "Gold Is Outrunning the Field: Why 2024–2026 Finals Stretched Back Open",
        "Left: Indexed speed gain vs. 2016 baseline (34-event panel)  |  Right: Median 1st-to-8th & 1st-to-3rd % spread (Top-8 standardized)",
        "Source: Official World Aquatics LENEX Results (2016–2026) | Note: Beijing 2026 10-lane finals standardized to Top 8 for parity",
    )

    x = np.arange(len(ys))
    xlabels = [f"{r['year']}\n{r['city']}" for _, r in ys.iterrows()]

    # Panel 1: Speed Inflation
    ax1.grid(axis="y", linestyle="--", alpha=0.65)
    ax1.plot(x, ys["avg_gold_gain_vs_2016_pct"], marker="o", ms=8, lw=3.0, color=GOLD, label="Gold Medalist Avg Gain")
    ax1.plot(x, ys["avg_median_gain_vs_2016_pct"], marker="s", ms=7, lw=2.6, color=NAVY, label="Median Finalist Avg Gain")
    ax1.fill_between(
        x,
        ys["avg_median_gain_vs_2016_pct"],
        ys["avg_gold_gain_vs_2016_pct"],
        color=GOLD,
        alpha=0.14,
    )
    for i, r in ys.iterrows():
        g_off = -0.20 if i == 3 else 0.11
        ax1.text(i, r["avg_gold_gain_vs_2016_pct"] + g_off, f"+{r['avg_gold_gain_vs_2016_pct']:.2f}%", ha="center", fontsize=8.8, fontweight="bold", color=GOLD)
        if i in (0, 2, 4, 5):
            ax1.text(i, r["avg_median_gain_vs_2016_pct"] - 0.19, f"+{r['avg_median_gain_vs_2016_pct']:.2f}%", ha="center", fontsize=8.4, color=NAVY)
    ax1.annotate(
        "Outlier gap widens\n(+0.46 pp in 2026)",
        xy=(5, 2.41),
        xytext=(3.2, 2.82),
        fontsize=8.6,
        fontweight="bold",
        color=NAVY,
        arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.0),
    )
    ax1.set_xticks(x)
    ax1.set_xticklabels(xlabels, fontsize=8.8)
    ax1.set_ylim(-0.3, 3.2)
    ax1.set_ylabel("Speed Gain vs. 2016 Baseline (%)", fontsize=10, fontweight="bold")
    ax1.set_title("A. Speed Inflation (Gold vs. Field Median)", fontsize=11.5, fontweight="bold", loc="left", pad=10)
    ax1.legend(frameon=False, loc="upper left", fontsize=9)

    # Panel 2: Finals Compression Index
    ax2.grid(axis="y", linestyle="--", alpha=0.65)
    ax2.plot(x, comp_yr["med_fci"], marker="o", ms=8, lw=3.0, color=CORAL, label="1st-to-8th Spread (FCI %)")
    ax2.plot(x, comp_yr["med_pod"], marker="D", ms=6.5, lw=2.4, color=TEAL, label="1st-to-3rd Podium Spread (%)")
    for i, r in comp_yr.iterrows():
        ax2.text(i, r["med_fci"] + 0.13, f"{r['med_fci']:.2f}%", ha="center", fontsize=8.8, fontweight="bold", color=CORAL)
        ax2.text(i, r["med_pod"] - 0.23, f"{r['med_pod']:.2f}%", ha="center", fontsize=8.4, fontweight="bold", color=TEAL)

    ax2.annotate(
        "Tightest era\n(2.92% spread)",
        xy=(3, 2.923),
        xytext=(1.75, 2.35),
        fontsize=8.6,
        fontweight="bold",
        color=CORAL,
        arrowprops=dict(arrowstyle="->", color=CORAL, lw=1.0),
    )
    ax2.annotate(
        "Widest finals\nof the decade",
        xy=(5, 3.89),
        xytext=(3.55, 4.18),
        fontsize=8.6,
        fontweight="bold",
        color=CORAL,
        arrowprops=dict(arrowstyle="->", color=CORAL, lw=1.0),
    )
    ax2.set_xticks(x)
    ax2.set_xticklabels(xlabels, fontsize=8.8)
    ax2.set_ylim(0.1, 4.65)
    ax2.set_ylabel("Percentage Spread Over Winning Time (%)", fontsize=10, fontweight="bold")
    ax2.set_title("B. Finals Compression & Podium Spread", fontsize=11.5, fontweight="bold", loc="left", pad=10)
    ax2.legend(frameon=False, loc="lower left", fontsize=9)

    save_fig(fig, "02_yearly_speed_vs_compression.png")


def chart_03_field_breaker_zscores() -> None:
    df = pd.read_csv(os.path.join(METRIC_DIR, "metric4_field_breaker_zscore.csv")).head(10)
    df = df.iloc[::-1].reset_index(drop=True)

    fig = plt.figure(figsize=(12.8, 7.2))
    add_header_footer(
        fig,
        "The Decade's 10 Most Field-Breaking Swims (2016–2026)",
        "Field-Breaker Z-Score = standard deviations separating the winner from places 2–8 in the same final",
        "Source: Official World Aquatics LENEX Results (2016–2026) | Evaluated across all 210 individual finals (Top-8 standardized)",
    )

    ax = fig.add_axes([0.31, 0.11, 0.57, 0.72])
    ax.grid(axis="x", linestyle="--", alpha=0.6, zorder=0)

    y = np.arange(len(df))
    for i, r in df.iterrows():
        col = TEAL if r["gender_label"] == "Men" else CORAL
        z = r["field_breaker_z"]
        ax.barh(i, z, height=0.62, color=col, alpha=0.90, zorder=3)
        ax.text(
            z + 0.10,
            i,
            f"Z = {z:.2f}   |   {r['swimtime_fmt']} (+{r['lead_over_2nd_sec']:.2f}s over 2nd)",
            va="center",
            ha="left",
            fontsize=8.9,
            fontweight="bold",
            color=NAVY,
        )

    ylabels = [f"{r['athlete_name']} ({r['nation']})\n{r['year']} {r['event_name']}" for _, r in df.iterrows()]
    ax.set_yticks(y)
    ax.set_yticklabels(ylabels, fontsize=8.9, fontweight="bold", color=NAVY)
    ax.set_xlim(0, 10.6)
    ax.set_xlabel("Field-Breaker Z-Score (SDs faster than places 2–8 mean)", fontsize=10, fontweight="bold", labelpad=8)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)

    # Legend
    men_p = mpatches.Patch(color=TEAL, label="Men's Final")
    wom_p = mpatches.Patch(color=CORAL, label="Women's Final")
    ax.legend(handles=[men_p, wom_p], frameon=False, loc="lower right", fontsize=9.5)

    save_fig(fig, "03_field_breaker_zscores.png")


def chart_04_heartbreak_index() -> None:
    df = pd.read_csv(os.path.join(METRIC_DIR, "metric3_heartbreak_index.csv"))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 6.4), gridspec_kw={"width_ratios": [1.15, 1.0]})
    fig.subplots_adjust(left=0.065, right=0.955, top=0.80, bottom=0.14, wspace=0.24)
    add_header_footer(
        fig,
        "The Heartbreak Index: 1 in 4 Bronze Medals Decided by ≤0.10s — 16 Lost on the Block",
        "Margin separating 3rd from 4th place across 204 individual finals (2016–2026) and share where 4th place lost solely on reaction time",
        "Source: Official World Aquatics LENEX Results (2016–2026) | Block-Decided = (T_4th − T_3rd) ≤ (RT_4th − RT_3rd)",
    )

    # Panel 1: Margin distribution (capped at 1.5s for clean visibility)
    sub = df[df["margin_sec"] <= 1.50]
    bins = np.arange(0, 1.55, 0.05)
    n, b, patches = ax1.hist(sub["margin_sec"], bins=bins, color=SLATE, alpha=0.55, edgecolor=BG, linewidth=0.8)
    for patch, left_edge in zip(patches, b[:-1]):
        if left_edge < 0.10:
            patch.set_facecolor(CORAL)
            patch.set_alpha(0.95)
    ax1.axvline(df["margin_sec"].median(), color=NAVY, linestyle="--", lw=1.8)
    ax1.text(
        df["margin_sec"].median() + 0.03,
        max(n) * 0.90,
        f"Median margin:\n{df['margin_sec'].median():.2f}s",
        fontsize=9.2,
        fontweight="bold",
        color=NAVY,
    )
    ax1.annotate(
        "53 finals (26.0%)\nwithin 0.10s\n(8 exact 0.01s ties!)",
        xy=(0.05, max(n) * 0.78),
        xytext=(0.45, max(n) * 0.68),
        fontsize=9.2,
        fontweight="bold",
        color=CORAL,
        arrowprops=dict(arrowstyle="->", color=CORAL, lw=1.2),
    )
    ax1.grid(axis="y", linestyle="--", alpha=0.55)
    ax1.set_xlabel("3rd-to-4th Place Margin (seconds, capped at 1.50s)", fontsize=9.8, fontweight="bold")
    ax1.set_ylabel("Number of World Finals", fontsize=9.8, fontweight="bold")
    ax1.set_title("A. Distribution of Bronze-vs-4th Margins", fontsize=11.5, fontweight="bold", loc="left", pad=10)

    # Panel 2: Block-Decided Rate by Distance
    dist_groups = [
        ("50m Sprints", df[df["distance"] == 50]),
        ("100m Events", df[df["distance"] == 100]),
        ("200m Events", df[df["distance"] == 200]),
        ("400m+ Distance", df[df["distance"] >= 400]),
    ]
    labels = [g[0] for g in dist_groups]
    rates = [g[1]["block_decided"].mean() * 100 for g in dist_groups]
    counts = [int(g[1]["block_decided"].sum()) for g in dist_groups]
    totals = [len(g[1]) for g in dist_groups]

    y = np.arange(len(labels))[::-1]
    cols = [CORAL, TEAL, SLATE, LIGHT_SLATE]
    ax2.grid(axis="x", linestyle="--", alpha=0.55, zorder=0)
    ax2.barh(y, rates, height=0.52, color=cols, zorder=3)
    for yi, r_val, c_val, t_val in zip(y, rates, counts, totals):
        ax2.text(
            r_val + 0.45,
            yi,
            f"{r_val:.1f}%  ({c_val}/{t_val} finals)",
            va="center",
            fontsize=9.3,
            fontweight="bold",
            color=NAVY,
        )
    ax2.set_yticks(y)
    ax2.set_yticklabels(labels, fontsize=9.8, fontweight="bold")
    ax2.set_xlim(0, 24.5)
    ax2.set_xlabel("% of Finals Where 4th Lost Solely on Reaction Time", fontsize=9.5, fontweight="bold")
    ax2.set_title("B. Block-Decided Heartbreak Rate by Distance", fontsize=11.5, fontweight="bold", loc="left", pad=10)
    ax2.spines["left"].set_visible(False)
    ax2.tick_params(axis="y", length=0)

    # Callout box inside Panel 2 bottom right
    box_text = (
        "Notable Block-Decided 4ths:\n"
        "• C. Guiliano (2026 100 Fr): −0.02s, RT −0.03s\n"
        "• M. Andrew (2024 100 IM): −0.02s, RT −0.05s\n"
        "• K. Kolesnikov (2018 50 Bk): −0.01s, RT −0.09s"
    )
    ax2.text(
        0.98,
        0.06,
        box_text,
        transform=ax2.transAxes,
        ha="right",
        va="bottom",
        fontsize=8.2,
        color=NAVY,
        bbox=dict(boxstyle="round,pad=0.5", facecolor=CARD_BG, edgecolor=GRID, lw=1.0),
    )

    save_fig(fig, "04_heartbreak_index.png")


def chart_05_peak_age_curves() -> None:
    tier = pd.read_csv(os.path.join(METRIC_DIR, "metric5_age_by_tier.csv"))
    ov = pd.read_csv(os.path.join(METRIC_DIR, "metric5_age_overall.csv"))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 6.2))
    fig.subplots_adjust(left=0.145, right=0.955, top=0.80, bottom=0.14, wspace=0.22)
    add_header_footer(
        fig,
        "The Short-Course Age Premium: Sprinters Peak 3.5 Years Older Than Distance Swimmers",
        "Left: Mean Finalist vs. Gold-Medalist age by distance tier & gender (2016–2026)  |  Right: Championship-by-championship age trajectory",
        "Source: Official World Aquatics LENEX Results (2016–2026) | Exact age on race date across 1,674 Top-8 individual finishes",
    )

    # Panel 1: Dumbbell of Finalist Mean vs Gold Mean Age by Tier & Gender
    order = [
        ("Sprint (50-100m)", "Men"),
        ("Sprint (50-100m)", "Women"),
        ("Middle (200m)", "Men"),
        ("Middle (200m)", "Women"),
        ("Distance (400-1500m)", "Men"),
        ("Distance (400-1500m)", "Women"),
    ]
    rows = []
    for dt, g in order:
        r = tier[(tier["distance_tier"] == dt) & (tier["gender_label"] == g)].iloc[0]
        rows.append(r)
    tdf = pd.DataFrame(rows).iloc[::-1].reset_index(drop=True)

    y = np.arange(len(tdf))
    ax1.grid(axis="x", linestyle="--", alpha=0.6, zorder=0)
    for i, r in tdf.iterrows():
        ax1.hlines(i, r["mean_age"], r["gold_mean_age"], color=SLATE, lw=2.2, zorder=2)
        ax1.scatter(r["mean_age"], i, color=NAVY, s=75, zorder=4, label="All Top-8 Finalists" if i == 0 else "")
        ax1.scatter(r["gold_mean_age"], i, color=GOLD, s=95, marker="D", zorder=5, label="Gold Medalists" if i == 0 else "")
        hi = max(r["mean_age"], r["gold_mean_age"])
        ax1.text(hi + 0.14, i, f"Gold {r['gold_mean_age']:.2f}y", va="center", fontsize=8.7, fontweight="bold", color=GOLD)

    ax1.set_yticks(y)
    ax1.set_yticklabels([f"{r['gender_label']} — {r['distance_tier'].split(' ')[0]}" for _, r in tdf.iterrows()], fontsize=9.5, fontweight="bold")
    ax1.set_xlim(21.5, 27.2)
    ax1.set_xlabel("Mean Age on Race Date (Years)", fontsize=9.8, fontweight="bold")
    ax1.set_title("A. Peak Age by Distance Tier & Gender", fontsize=11.5, fontweight="bold", loc="left", pad=10)
    ax1.spines["left"].set_visible(False)
    ax1.tick_params(axis="y", length=0)
    ax1.legend(frameon=False, loc="lower right", fontsize=9)

    # Panel 2: Yearly Gold Mean Age & Finalist Mean Age + 25+ Share
    x = np.arange(len(ov))
    xlabels = [f"{r['year']}\n{r['city']}" for _, r in ov.iterrows()]
    ax2.grid(axis="y", linestyle="--", alpha=0.6)
    ax2.plot(x, ov["gold_mean_age"], marker="D", ms=7.5, lw=2.8, color=GOLD, label="Gold Medalist Mean Age")
    ax2.plot(x, ov["mean_age"], marker="o", ms=7.5, lw=2.6, color=NAVY, label="All Finalists Mean Age")

    for i, r in ov.iterrows():
        off_g = 0.22 if (r["gold_mean_age"] > r["mean_age"]) else -0.34
        if i == 5:
            ax2.text(i - 0.08, r["gold_mean_age"] - 0.34, f"{r['gold_mean_age']:.2f}y", ha="center", fontsize=8.6, fontweight="bold", color=GOLD)
        else:
            ax2.text(i, r["gold_mean_age"] + off_g, f"{r['gold_mean_age']:.2f}y", ha="center", fontsize=8.6, fontweight="bold", color=GOLD)

    ax2.annotate(
        "Post-Paris youth wave\n(22.27y Gold avg)",
        xy=(4, 22.27),
        xytext=(2.15, 21.85),
        fontsize=8.6,
        fontweight="bold",
        color=CORAL,
        arrowprops=dict(arrowstyle="->", color=CORAL, lw=1.1),
    )
    ax2.annotate(
        "Veteran rebound:\n37.2% aged 25+\n(lowest teen share: 12.2%)",
        xy=(5, 24.0),
        xytext=(3.2, 25.45),
        fontsize=8.4,
        fontweight="bold",
        color=NAVY,
        arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.0),
    )
    ax2.set_xticks(x)
    ax2.set_xticklabels(xlabels, fontsize=8.8)
    ax2.set_ylim(21.4, 26.3)
    ax2.set_ylabel("Mean Age (Years)", fontsize=9.8, fontweight="bold")
    ax2.set_title("B. Era Age Trajectory (2016–2026)", fontsize=11.5, fontweight="bold", loc="left", pad=10)
    ax2.legend(frameon=False, loc="lower left", fontsize=9)

    save_fig(fig, "05_peak_age_curves.png")


def chart_06_global_concentration_hhi() -> None:
    ny = pd.read_csv(os.path.join(METRIC_DIR, "metric6_nation_decentralization.csv"))
    mat = pd.read_csv(os.path.join(METRIC_DIR, "metric6_nation_medal_matrix.csv"))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 6.3), gridspec_kw={"width_ratios": [1.05, 1.1]})
    fig.subplots_adjust(left=0.065, right=0.955, top=0.80, bottom=0.14, wspace=0.25)
    add_header_footer(
        fig,
        "More Nations in Finals, Fewer on the Podium: The Re-Concentration of Medals",
        "Left: Medal Concentration (HHI) & Top-3 Nation Share vs. Unique Finalist Nations  |  Right: Individual Medal Heatmap (Top 8 Nations)",
        "Source: Official World Aquatics LENEX Results (2016–2026) | Individual finals only; official meet nation codes preserved",
    )

    x = np.arange(len(ny))
    xlabels = [f"{r['year']}\n{r['city']}" for _, r in ny.iterrows()]

    # Panel 1: HHI (left axis) & Top-3 Medal Share (annotated)
    ax1.grid(axis="y", linestyle="--", alpha=0.6)
    ax1.bar(x, ny["hhi_medals"], width=0.52, color=TEAL, alpha=0.22, zorder=2, label="Medal HHI (Left Axis)")
    ax1.plot(x, ny["hhi_medals"], marker="o", ms=8, lw=2.8, color=NAVY, zorder=4)
    for i, r in ny.iterrows():
        ax1.text(i, r["hhi_medals"] + 28, f"{int(round(r['hhi_medals']))}", ha="center", fontsize=8.8, fontweight="bold", color=NAVY)
        ax1.text(
            i,
            r["hhi_medals"] - 95,
            f"Top-3:\n{r['top3_medal_share_pct']:.1f}%",
            ha="center",
            fontsize=8.0,
            fontweight="bold",
            color=CORAL if r["top3_medal_share_pct"] >= 50 else SLATE,
        )
    ax1.set_xticks(x)
    ax1.set_xticklabels(xlabels, fontsize=8.8)
    ax1.set_ylim(0, 1480)
    ax1.set_ylabel("Medal Concentration (Herfindahl-Hirschman Index)", fontsize=9.6, fontweight="bold")
    ax1.set_title("A. Podium Concentration Reached a Decade High in 2026", fontsize=11.0, fontweight="bold", loc="left", pad=10)
    ax1.annotate(
        "Top-3 share crosses\n50.9% for the 1st time",
        xy=(5, 1241),
        xytext=(2.6, 1345),
        fontsize=8.6,
        fontweight="bold",
        color=CORAL,
        arrowprops=dict(arrowstyle="->", color=CORAL, lw=1.1),
    )

    # Panel 2: Top 8 Nations Individual Medal Heatmap
    top8_nat = mat.head(8).copy()
    years_cols = ["2016", "2018", "2021", "2022", "2024", "2026"]
    vals = top8_nat[years_cols].values
    im = ax2.imshow(vals, cmap="YlGnBu", aspect="auto", vmin=0, vmax=32)

    ax2.set_xticks(np.arange(len(years_cols)))
    ax2.set_xticklabels(years_cols, fontsize=9.5, fontweight="bold", color=NAVY)
    ax2.set_yticks(np.arange(len(top8_nat)))
    ax2.set_yticklabels([f"{r['nation']} ({int(r['Total'])})" for _, r in top8_nat.iterrows()], fontsize=9.5, fontweight="bold", color=NAVY)

    for r_i in range(vals.shape[0]):
        for c_i in range(vals.shape[1]):
            v = int(vals[r_i, c_i])
            txt_col = "white" if v >= 15 else NAVY
            ax2.text(c_i, r_i, str(v), ha="center", va="center", fontsize=9.5, fontweight="bold", color=txt_col)

    ax2.set_title("B. Top 8 Nations — Individual Medals by Edition (Total)", fontsize=11.0, fontweight="bold", loc="left", pad=10)
    for sp in ax2.spines.values():
        sp.set_visible(False)
    ax2.tick_params(length=0)

    save_fig(fig, "06_global_concentration_hhi.png")


def chart_07_relay_flying_start_paradox() -> None:
    fly = pd.read_csv(os.path.join(METRIC_DIR, "metric7_relay_flying_advantage.csv"))
    exch = pd.read_csv(os.path.join(METRIC_DIR, "metric7_relay_exchange_rt_yearly.csv"))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 6.2))
    fig.subplots_adjust(left=0.07, right=0.955, top=0.80, bottom=0.14, wspace=0.24)
    add_header_footer(
        fig,
        "Bonus Relay Craft: Flying Starts Buy 0.33s in 50s — and the 200m Leadoff Paradox",
        "Left: Avg split advantage of Flying Legs (2–4) vs. Flat Leadoff (Leg 1)  |  Right: Relay Exchange Reaction Time & Sub-0.10s 'Gamblers'",
        "Source: Official World Aquatics LENEX Results (2016–2026) | 66 relay finals, 2,116 relay legs (positive = flying legs faster than leadoff)",
    )

    # Panel 1: Flying Advantage by Distance & Gender
    dists = [50, 100, 200]
    x = np.arange(len(dists))
    w = 0.34
    men_vals = [fly[(fly["gender"] == "Men") & (fly["leg_distance"] == d)].iloc[0]["flying_advantage_sec"] for d in dists]
    wom_vals = [fly[(fly["gender"] == "Women") & (fly["leg_distance"] == d)].iloc[0]["flying_advantage_sec"] for d in dists]

    ax1.grid(axis="y", linestyle="--", alpha=0.6, zorder=0)
    ax1.axhline(0, color=NAVY, lw=1.2, zorder=2)
    b1 = ax1.bar(x - w / 2, men_vals, width=w, color=TEAL, label="Men's Free Relays", zorder=3)
    b2 = ax1.bar(x + w / 2, wom_vals, width=w, color=CORAL, label="Women's Free Relays", zorder=3)

    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            off = 0.025 if h >= 0 else -0.055
            ax1.text(bar.get_x() + bar.get_width() / 2, h + off, f"{h:+.2f}s", ha="center", fontsize=9.0, fontweight="bold", color=NAVY)

    ax1.annotate(
        "The 200m Paradox:\nCoaches stack #1 star on Leg 1\nfor clean water, outweighing\nthe flying-start boost!",
        xy=(2, -0.35),
        xytext=(0.75, -0.43),
        fontsize=8.4,
        fontweight="bold",
        color=NAVY,
        bbox=dict(boxstyle="round,pad=0.4", facecolor=CARD_BG, edgecolor=GRID),
        arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.0),
    )
    ax1.set_xticks(x)
    ax1.set_xticklabels(["4×50m Free\n(50m legs)", "4×100m Free\n(100m legs)", "4×200m Free\n(200m legs)"], fontsize=9.3, fontweight="bold")
    ax1.set_ylim(-0.52, 0.48)
    ax1.set_ylabel("Flat Leadoff − Flying Legs (Seconds)", fontsize=9.8, fontweight="bold")
    ax1.set_title("A. Flying-Start Advantage vs. Leadoff Stacking", fontsize=11.3, fontweight="bold", loc="left", pad=10)
    ax1.legend(frameon=False, loc="upper right", fontsize=9)

    # Panel 2: Exchange Gambler Share (<0.10s) & Mean Exchange RT
    xe = np.arange(len(exch))
    xl = [f"{r['year']}\n{r['city']}" for _, r in exch.iterrows()]
    ax2.grid(axis="y", linestyle="--", alpha=0.6, zorder=0)
    bars = ax2.bar(xe, exch["pct_gambler_under_010"], width=0.52, color=GOLD, alpha=0.88, zorder=3, label="Sub-0.10s 'Gambler' Exchanges (%)")
    for i, r in exch.iterrows():
        ax2.text(i, r["pct_gambler_under_010"] + 0.35, f"{r['pct_gambler_under_010']:.1f}%", ha="center", fontsize=9.0, fontweight="bold", color=NAVY)
        ax2.text(i, 0.7, f"avg\n{r['mean_rt']:.2f}s", ha="center", va="bottom", fontsize=7.8, color="white", fontweight="bold")

    ax2.annotate(
        "Legal razor's edge:\n−0.03s takeovers recorded\nin 2021 & 2026",
        xy=(5, 9.39),
        xytext=(2.1, 11.4),
        fontsize=8.5,
        fontweight="bold",
        color=CORAL,
        arrowprops=dict(arrowstyle="->", color=CORAL, lw=1.0),
    )
    ax2.set_xticks(xe)
    ax2.set_xticklabels(xl, fontsize=8.8)
    ax2.set_ylim(0, 13.5)
    ax2.set_ylabel("Share of Relay Exchanges < 0.10s (%)", fontsize=9.8, fontweight="bold")
    ax2.set_title("B. Relay Exchange Risk-Taking (Legs 2–4)", fontsize=11.3, fontweight="bold", loc="left", pad=10)

    save_fig(fig, "07_relay_flying_start_paradox.png")


def chart_08_stroke_speed_matrix() -> None:
    df = pd.read_csv(os.path.join(METRIC_DIR, "metric1_speed_inflation.csv"))

    # Pivot Gold Speed Gain (%) by Stroke x Distance for Men and Women
    strokes = ["Freestyle", "Backstroke", "Breaststroke", "Butterfly", "IM"]
    dists = [50, 100, 200, 400]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 6.0))
    fig.subplots_adjust(left=0.11, right=0.955, top=0.79, bottom=0.14, wspace=0.16)
    add_header_footer(
        fig,
        "Where Short-Course Swimming Got Fastest (2016 → 2026)",
        "Gold-medal speed gain (%) by stroke and distance across the 34-event matched panel (blank = not contested in 2016–2026 panel)",
        "Source: Official World Aquatics LENEX Results (Windsor 2016 vs. Beijing 2026) | 800m/1500m Free omitted from 400m grid for alignment",
    )

    for ax, gender, title in [(ax1, "Men", "A. Men's Finals — Gold Speed Gain (%)"), (ax2, "Women", "B. Women's Finals — Gold Speed Gain (%)")]:
        sub = df[(df["gender_label"] == gender) & (df["distance"].isin(dists))]
        grid = np.full((len(strokes), len(dists)), np.nan)
        for i, st in enumerate(strokes):
            for j, d in enumerate(dists):
                m = sub[(sub["stroke_label"] == st) & (sub["distance"] == d)]
                if not m.empty:
                    grid[i, j] = m.iloc[0]["gold_gain_pct"]

        cmap = plt.cm.YlOrRd.copy()
        cmap.set_bad(color=CARD_BG)
        im = ax.imshow(grid, cmap=cmap, vmin=-0.3, vmax=4.8, aspect="auto")

        ax.set_xticks(np.arange(len(dists)))
        ax.set_xticklabels([f"{d}m" for d in dists], fontsize=10, fontweight="bold", color=NAVY)
        ax.set_yticks(np.arange(len(strokes)))
        if gender == "Men":
            ax.set_yticklabels(strokes, fontsize=10, fontweight="bold", color=NAVY)
        else:
            ax.set_yticklabels([])

        for i in range(len(strokes)):
            for j in range(len(dists)):
                v = grid[i, j]
                if not np.isnan(v):
                    txt_col = "white" if v >= 3.2 else NAVY
                    ax.text(j, i, f"{v:+.2f}%", ha="center", va="center", fontsize=10, fontweight="bold", color=txt_col)
                else:
                    ax.text(j, i, "—", ha="center", va="center", fontsize=10, color=LIGHT_SLATE)

        ax.set_title(title, fontsize=11.3, fontweight="bold", loc="left", pad=10)
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.tick_params(length=0)

    save_fig(fig, "08_stroke_speed_matrix.png")


def main() -> None:
    chart_01_speed_inflation_time_travel()
    chart_02_yearly_speed_vs_compression()
    chart_03_field_breaker_zscores()
    chart_04_heartbreak_index()
    chart_05_peak_age_curves()
    chart_06_global_concentration_hhi()
    chart_07_relay_flying_start_paradox()
    chart_08_stroke_speed_matrix()
    print("All 8 charts generated successfully!")


if __name__ == "__main__":
    main()
