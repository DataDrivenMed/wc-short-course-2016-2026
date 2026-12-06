"""
Build a 10-slide, Clean Editorial Light LinkedIn PDF Carousel (outputs/linkedin_carousel.pdf)
combining a Cover Slide, all 8 300-DPI PNG charts framed with punchy takeaways, and a Closing CTA Slide.
"""

from __future__ import annotations

import os
import matplotlib as mpl
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.image as mpimg
from matplotlib.backends.backend_pdf import PdfPages

WORKSPACE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHART_DIR = os.path.join(WORKSPACE, "outputs", "charts")
OUT_PDF = os.path.join(WORKSPACE, "outputs", "linkedin_carousel.pdf")

BG = "#FAF8F5"
CARD = "#F3EFE9"
WHITE = "#FFFFFF"
NAVY = "#0F2942"
TEAL = "#1F7A8C"
CORAL = "#E05A47"
GOLD = "#C8963E"
SLATE = "#5C6F82"
BORDER = "#E5E0D8"

mpl.rcParams.update(
    {
        "figure.facecolor": BG,
        "savefig.facecolor": BG,
        "font.family": "sans-serif",
        "font.sans-serif": ["Segoe UI", "DejaVu Sans", "Arial", "Helvetica"],
    }
)

# 12 x 9 inches (4:3 landscape — maximizes readability of wide data charts on both mobile & desktop LinkedIn)
FIGSIZE = (12, 9)

SLIDES = [
    (
        "01_speed_inflation_time_travel.png",
        "01 / 08  ·  THE TIME-TRAVEL TEST",
        "28 of 34 Windsor 2016 Champions miss the Beijing 2026 podium — only Katinka Hosszú (400 IM) still wins Gold.",
    ),
    (
        "08_stroke_speed_matrix.png",
        "02 / 08  ·  WHERE SPEED EXPLODED",
        "Sprint Freestyle & IM led the decade: Men's 50 Free (+4.64%), Women's 100 Free (+4.52%), Men's 200 IM (+4.26%).",
    ),
    (
        "02_yearly_speed_vs_compression.png",
        "03 / 08  ·  THE COMPRESSION PARADOX",
        "Finals tightened through 2022 (2.92%), then snapped back open in 2024–2026 (3.89%) as Gold outran the field.",
    ),
    (
        "03_field_breaker_zscores.png",
        "04 / 08  ·  FIELD-BREAKER Z-SCORES",
        "Van Mathias (2026 100 Br, Z=7.32) and Lilly King (2022 100 Br, Z=7.18) produced the most field-breaking swims.",
    ),
    (
        "04_heartbreak_index.png",
        "05 / 08  ·  THE HEARTBREAK INDEX (3RD VS. 4TH)",
        "1 in 4 bronze medals was decided by ≤0.10s — and 16 medals (15.2% in 50m sprints) were literally lost on the block.",
    ),
    (
        "05_peak_age_curves.png",
        "06 / 08  ·  THE 3.5-YEAR SPRINT AGE PREMIUM",
        "Men's Sprint Golds average 25.75y vs. 22.22y for Women's Distance — Beijing 2026 saw the lowest teen share (12.2%).",
    ),
    (
        "06_global_concentration_hhi.png",
        "07 / 08  ·  WIDER FINALS, NARROWER PODIUMS",
        "Finalist nations grew from 34 to 39, yet Top-3 medal share crossed 50.9% in 2026 (HHI rose from 904 to 1,241).",
    ),
    (
        "07_relay_flying_start_paradox.png",
        "08 / 08  ·  BONUS: THE 4×200m RELAY PARADOX",
        "Flying starts buy +0.33s in 50s, but in 4×200 Free flying legs are 0.35s slower because coaches stack #1 on Leg 1.",
    ),
]


def draw_cover(pdf: PdfPages) -> None:
    fig = plt.figure(figsize=FIGSIZE, facecolor=BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Top accent bar
    ax.add_patch(mpatches.Rectangle((0, 0.975), 1, 0.025, facecolor=NAVY, edgecolor="none"))
    ax.add_patch(mpatches.Rectangle((0.62, 0.975), 0.25, 0.025, facecolor=TEAL, edgecolor="none"))
    ax.add_patch(mpatches.Rectangle((0.87, 0.975), 0.13, 0.025, facecolor=GOLD, edgecolor="none"))

    # Kicker
    ax.text(0.07, 0.87, "SPORTS ANALYTICS & DATA JOURNALISM  ·  2016–2026", fontsize=11.5, fontweight="bold", color=TEAL)

    # Main Title
    ax.text(
        0.07,
        0.79,
        "A Decade at 25 Meters:\nHow World Short-Course\nSwimming Finals Evolved",
        fontsize=34,
        fontweight="bold",
        color=NAVY,
        va="top",
        linespacing=1.18,
    )

    # Subtitle
    ax.text(
        0.07,
        0.47,
        "An analysis of 210 individual finals, 1,674 Top-8 finishes, and 66 relay finals\n"
        "across six consecutive World Aquatics Championships (Windsor 2016 → Beijing 2026).",
        fontsize=14,
        color=SLATE,
        va="top",
        linespacing=1.45,
    )

    # 4 KPI Cards
    kpis = [
        ("28 of 34", "2016 Champions who\nmiss the 2026 podium", CORAL),
        ("+2.64%", "Avg Gold-medal speed\ngain (2016 → 2026)", GOLD),
        ("16 Medals", "Bronze medals literally\nlost on the block", TEAL),
        ("50.9%", "Top-3 nation medal\nshare in Beijing 2026", NAVY),
    ]
    x0 = 0.07
    card_w = 0.195
    gap = 0.026
    for idx, (val, desc, col) in enumerate(kpis):
        cx = x0 + idx * (card_w + gap)
        ax.add_patch(mpatches.FancyBboxPatch((cx, 0.17), card_w, 0.19, boxstyle="round,pad=0.012", facecolor=WHITE, edgecolor=BORDER, lw=1.2))
        ax.add_patch(mpatches.Rectangle((cx - 0.012, 0.355), card_w + 0.024, 0.014, facecolor=col, edgecolor="none"))
        ax.text(cx + 0.008, 0.315, val, fontsize=21, fontweight="bold", color=NAVY, va="top")
        ax.text(cx + 0.008, 0.245, desc, fontsize=10.5, color=SLATE, va="top", linespacing=1.3)

    # Bottom footer + swipe pill
    ax.text(0.07, 0.065, "Source: Official World Aquatics LENEX Files (Windsor '16 · Hangzhou '18 · Abu Dhabi '21 · Melbourne '22 · Budapest '24 · Beijing '26)", fontsize=9.8, color=SLATE)
    ax.add_patch(mpatches.FancyBboxPatch((0.77, 0.048), 0.16, 0.048, boxstyle="round,pad=0.008", facecolor=NAVY, edgecolor="none"))
    ax.text(0.85, 0.072, "Swipe to explore  →", fontsize=11, fontweight="bold", color=WHITE, ha="center", va="center")

    pdf.savefig(fig, dpi=220)
    plt.close(fig)


def draw_chart_slide(pdf: PdfPages, img_name: str, badge: str, takeaway: str) -> None:
    fig = plt.figure(figsize=FIGSIZE, facecolor=BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Top thin rule
    ax.add_patch(mpatches.Rectangle((0, 0.985), 1, 0.015, facecolor=NAVY, edgecolor="none"))

    # Badge + takeaway banner
    ax.text(0.045, 0.945, badge, fontsize=10.5, fontweight="bold", color=CORAL, va="top")
    ax.text(0.045, 0.905, takeaway, fontsize=13.0, fontweight="bold", color=NAVY, va="top")

    # Chart card frame
    ax.add_patch(mpatches.FancyBboxPatch((0.035, 0.075), 0.93, 0.77, boxstyle="round,pad=0.008", facecolor=WHITE, edgecolor=BORDER, lw=1.2))

    # Place PNG inside card preserving aspect ratio
    img = mpimg.imread(os.path.join(CHART_DIR, img_name))
    ax_img = fig.add_axes([0.045, 0.085, 0.91, 0.75])
    ax_img.imshow(img)
    ax_img.axis("off")

    # Footer
    ax.text(0.045, 0.032, "World Short-Course Swimming Championships (2016–2026)  ·  Official LENEX Finals Analysis", fontsize=9.2, color=SLATE, va="center")
    ax.text(0.955, 0.032, "Swipe →", fontsize=9.5, fontweight="bold", color=TEAL, ha="right", va="center")

    pdf.savefig(fig, dpi=220)
    plt.close(fig)


def draw_closing(pdf: PdfPages) -> None:
    fig = plt.figure(figsize=FIGSIZE, facecolor=BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.add_patch(mpatches.Rectangle((0, 0.975), 1, 0.025, facecolor=NAVY, edgecolor="none"))
    ax.add_patch(mpatches.Rectangle((0.62, 0.975), 0.25, 0.025, facecolor=TEAL, edgecolor="none"))
    ax.add_patch(mpatches.Rectangle((0.87, 0.975), 0.13, 0.025, facecolor=GOLD, edgecolor="none"))

    ax.text(0.08, 0.85, "READ THE FULL INTERACTIVE CASE STUDY", fontsize=11.5, fontweight="bold", color=TEAL)
    ax.text(
        0.08,
        0.77,
        "Want to explore all 34 events,\n16 block-decided heartbreaks,\nand the Python pipeline?",
        fontsize=30,
        fontweight="bold",
        color=NAVY,
        va="top",
        linespacing=1.2,
    )

    # Box with 3 highlights
    ax.add_patch(mpatches.FancyBboxPatch((0.08, 0.26), 0.84, 0.24, boxstyle="round,pad=0.018", facecolor=WHITE, edgecolor=BORDER, lw=1.3))
    ax.add_patch(mpatches.Rectangle((0.062, 0.242), 0.012, 0.276, facecolor=GOLD, edgecolor="none"))
    bullets = [
        "1. Full Substack deep-dive + interactive charts → link in the first comment below",
        "2. Methodological rigor: Beijing 2026's 10-lane finals standardized to Top-8 parity (65 starts from Lanes 0 & 9 → 0 medals)",
        "3. Built end-to-end in Python directly from official World Aquatics LENEX XML/LEF files",
    ]
    for i, b in enumerate(bullets):
        ax.text(0.105, 0.445 - i * 0.072, b, fontsize=12.2, color=NAVY, va="top", fontweight="medium")

    ax.text(
        0.08,
        0.14,
        "Which finding surprised you most — Katinka's lone holdout, the 16 block-decided\nbronzes, or the 4×200m relay leadoff paradox? Drop your take in the comments.",
        fontsize=13.5,
        fontweight="bold",
        color=CORAL,
        va="top",
        linespacing=1.4,
    )

    pdf.savefig(fig, dpi=220)
    plt.close(fig)


def main() -> None:
    with PdfPages(OUT_PDF) as pdf:
        draw_cover(pdf)
        for img_name, badge, takeaway in SLIDES:
            draw_chart_slide(pdf, img_name, badge, takeaway)
        draw_closing(pdf)
    print(f"Generated 10-slide LinkedIn PDF Carousel: {OUT_PDF}")


if __name__ == "__main__":
    main()
