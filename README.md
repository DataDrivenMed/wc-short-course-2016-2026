# A Decade at 25 Meters: World Short-Course Swimming Finals (2016–2026)

**[Live Interactive Portfolio → https://datadrivenmed.github.io/wc-short-course-2016-2026/](https://datadrivenmed.github.io/wc-short-course-2016-2026/)**

An end-to-end sports analytics & data journalism case study examining **210 individual championship finals**, **1,674 Top-8 finishes**, and **66 relay finals (2,116 legs)** across six consecutive World Aquatics Short-Course Championships: **Windsor 2016, Hangzhou 2018, Abu Dhabi 2021, Melbourne 2022, Budapest 2024, and Beijing 2026**.

![The Time-Travel Test](outputs/charts/01_speed_inflation_time_travel.png)

## Key Highlights
- **The Time-Travel Test:** Across the 34 individual events contested at all six editions, **33 of 34** Gold times got faster (+2.64% avg). Drop every Windsor 2016 champion into the Beijing 2026 final and **28 of 34 miss the podium**, **7 finish outside the Top 8**, and **only 1 still wins Gold** (Katinka Hosszú's 4:21.67 in the Women's 400m IM).
- **The Compression Paradox:** Standardizing on Top-8 finishers (accounting for Beijing 2026's 10-lane individual finals, where 65 starts from Lanes 0 & 9 produced zero medals), 1st-to-8th spread tightened to **2.92%** in Melbourne 2022 before snapping back open to **3.89%** in Beijing 2026 as generational outliers outran the field.
- **Field-Breaker Z-Scores:** Van Mathias (2026 100m Breast, `Z = 7.32`), Lilly King (2022 100m Breast, `Z = 7.18`), Emma McKeon (2022 50m Free, `Z = 6.56`), and Gretchen Walsh (2026 50m Fly, `Z = 6.16`) lead the decade.
- **The Heartbreak Index:** **26.0%** of bronze medals were decided by ≤0.10s, **8** by `0.01s`, and **16 bronze medals (15.2% in 50m sprints)** were literally lost on the starting block.
- **Bonus Relay Craft:** Flying starts buy **+0.33s (Men)** and **+0.28s (Women)** in 4×50m Free relays, but in 4×200m Free relays flying legs average **0.33–0.36s slower** than Leg 1 due to leadoff stacking.

## Repository Structure
- `index.html` / `portfolio/index.html` — Interactive editorial web portfolio (Plotly.js)
- `portfolio_report.md` — Full Markdown case study
- `outputs/charts/` — 8 publication-grade 300-DPI PNG charts (Clean Editorial Light)
- `outputs/linkedin_carousel.pdf` — 10-slide LinkedIn PDF carousel
- `outputs/metrics/` — Computed metric tables & `summary.json`
- `src/` — Reproducible Python ETL, analytics, charting, and portfolio builder scripts
- `data/` — Parsed CSVs (`individual_finals.csv`, `relay_finals.csv`, `relay_legs.csv`)

## Reproducing the Analysis
```bash
python src/parse_lenex.py
python src/compute_metrics.py
python src/generate_charts.py
python src/build_portfolio_html.py
python src/build_linkedin_carousel.py
```
