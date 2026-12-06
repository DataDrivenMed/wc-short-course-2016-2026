# World Aquatics Swimming Championships (25m) — 2016–2026 Finals Analysis Plan

## 1. Project Vision & Positioning
**Theme:** *Era Evolution & Dominance in Short-Course World Finals (2016–2026)*  
**Dataset:** Complete official LENEX meet files from six consecutive Short-Course World Championships:
- **2016** — Windsor, Canada (13th FINA World Championships 25m, Dec 6–11, 2016)
- **2018** — Hangzhou, China (14th FINA World Championships 25m, Dec 11–16, 2018)
- **2021** — Abu Dhabi, UAE (15th FINA World Championships 25m, Dec 16–21, 2021)
- **2022** — Melbourne, Australia (16th FINA World Championships 25m, Dec 13–18, 2022)
- **2024** — Budapest, Hungary (World Aquatics Championships 25m, Dec 10–15, 2024)
- **2026** — Beijing, China (World Aquatics Championships 25m, Dec 1–6, 2026)

**Deliverables:**
1. Reproducible Python ETL & analytics pipeline (`src/parse_lenex.py`, `src/compute_metrics.py`, `src/generate_charts.py`).
2. Clean, structured datasets (`data/individual_finals.csv`, `data/relay_finals.csv`, `data/relay_legs.csv`) and computed metric tables (`outputs/metrics/`).
3. Eight publication-grade, Clean Editorial Light 300-DPI PNG charts (`outputs/charts/`) optimized for both web portfolios and X (Twitter).
4. Publication-grade Markdown case study (`portfolio_report.md`) + interactive standalone HTML portfolio article (`portfolio/index.html`).
5. Swimming X content package (`x_content_pack.md`): 1 flagship mega-thread (8–9 posts paired with charts) + 3 standalone viral-chart follow-up posts.

---

## 2. Data Scope & Cleaning Rules
1. **Individual Finals Cohort:**
   - Include all individual events (`relaycount == 1`) with `round == 'FIN'`.
   - For timed-final distance events (`800m` and `1500m` Free in 2022–2026, stored under `round == 'FHT'`), retain the **Top 8 finishers** (`place <= 8`) so every final is apples-to-apples with an 8-lane championship final.
   - Retain `DSQ`/`DNS` flags in raw metadata for completeness, but exclude non-finishes (`status in ('DSQ', 'DNS', 'DNF')` or missing `swimtime`) from time/compression calculations.
   - Handle ties explicitly using official `place` (e.g., two 3rd-place finishers mean no 4th-place heartbreak gap, or rank-ordered unique times where appropriate).
   - **Common-Event Panel (2016–2026):** Note that Men's 800m Free and Women's 1500m Free were added in 2022 (and 2016–2021 had 34 individual events vs. 36 in 2022–2026). Longitudinal 2016-vs-2026 speed-inflation comparisons use the matched **34-event panel** present across all six editions, while full-meet metrics report all contested finals.
2. **Bonus Relay Finals Cohort:**
   - Include all relay finals (`relaycount == 4`, `round == 'FIN'`), extracting team `swimtime`, `place`, `nation`, and all 4 `RELAYPOSITION` entries (`leg`, `athleteid`, `reactiontime`) plus cumulative splits to derive exact leg splits (`leg 1` flat start vs. `legs 2–4` flying starts, and `leg 4` anchor speed).
3. **Unit Standardization:**
   - Convert `swimtime` (`HH:MM:SS.cc`) to float seconds (`swimtime_sec`).
   - Convert LENEX `reactiontime` (signed hundredths of a second, e.g., `+64`, `-02`) to float seconds (`rt_sec = val / 100.0`).
   - Compute exact `age_years` as `(race_date - birthdate).days / 365.2425`.
   - Standardize nation codes (e.g., mapping `NAB`/`NAA`/`RSF`/`RUS` neutral athlete codes transparently while preserving official meet codes).

---

## 3. Innovative Metric Suite (Era Evolution & Dominance + Relay Bonus)

| # | Metric Name | Mathematical Definition | Why It Stands Out (Portfolio & Swimming X) |
|---|---|---|---|
| **1** | **Speed Inflation & "Time-Travel" Test** | Event speed gain: $\Delta v = \frac{T_{2016} - T_{2026}}{T_{2016}} \times 100\%$. Cross-era placement: simulate where every **2016 Gold time** would finish inside the **2026 Final**. | Instantly intuitive storytelling: *"Would a 2016 World Champion even medal—or make the top 5—in Beijing 2026?"* |
| **2** | **Finals Compression Index (FCI)** | $\text{FCI} = \frac{T_{8\text{th}} - T_{1\text{st}}}{T_{1\text{st}}} \times 100\%$ (plus Podium Spread $\frac{T_{3\text{rd}} - T_{1\text{st}}}{T_{1\text{st}}} \times 100\%$). | Measures whether world finals are getting tighter (deeper parity) or stretched by generational outliers. |
| **3** | **Heartbreak Index (3rd vs. 4th) & Block-Decided Medals** | $\Delta_{\text{HB}} = T_{4\text{th}} - T_{3\text{rd}}$ (seconds and % of winning time). **Block-Decided Heartbreak:** $0 < (T_{4\text{th}} - T_{3\text{rd}}) \le (RT_{4\text{th}} - RT_{3\text{rd}})$. | Quantifies the cruelest margin in swimming—and flags exact medals literally lost on the starting block. |
| **4** | **Field-Breaker Z-Score (Generational Outlier Index)** | For each final's winner vs. places 2–8: $Z_{\text{FB}} = \frac{\mu_{2..8} - T_{1\text{st}}}{\sigma_{2..8}}$, paired with percentage lead over 2nd ($\frac{T_{2\text{nd}} - T_{1\text{st}}}{T_{1\text{st}}} \times 100\%$). | Objectively ranks the most statistically absurd, field-breaking wins of the entire 2016–2026 decade across all strokes and distances. |
| **5** | **Peak-Age Curve & Longevity Shift** | Distribution of exact finalist & gold-medalist `age_years` across 2016–2026, segmented by gender, stroke, and distance tier (Sprint 50–100m, Mid 200m, Distance 400–1500m). | Tests whether elite short-course swimming is aging up (better recovery/longevity/ISL-style professionalism) or skewing younger. |
| **6** | **Global Decentralization (Nation HHI & Podium Breadth)** | Herfindahl-Hirschman Index on medal shares: $\text{HHI} = \sum_{i} s_i^2 \times 10{,}000$, plus unique finalist/medalist nations and Top-3 nation share. | Tracks whether short-course dominance is concentrating in superpowers or decentralizing globally. |
| **7** | **Bonus: Relay Flying-Start Advantage & Exchange Risk** | Flying-start gain: $\Delta_{\text{fly}} = \overline{T}_{\text{flat}} - \overline{T}_{\text{flying}}$ matched by event/meet/gender; Exchange RT distribution (`leg 2–4` reaction times, sub-0.10s "gamblers", anchor surge). | Catches pure short-course craft: how much speed a relay takeover actually buys and who takes the boldest exchanges. |

---

## 4. Visual Identity (Clean Editorial Light)
- **Canvas:** Warm editorial off-white `#FAF8F5`, subtle gridlines `#E5E0D8`
- **Primary Ink:** Deep pool-navy `#0F2942`
- **Accent Palette:** Coral `#E05A47` (highlights/heartbreak/women), Championship Gold `#C8963E` (records/outliers/gold), Teal `#1F7A8C` (men/secondary), Muted Slate `#5C6F82` (annotations/context)
- **Typography:** Clean sans-serif hierarchy, bold headline takeaways, italicized subtitles with exact sample sizes, and crisp source footers (`Source: Official World Aquatics LENEX Results (2016–2026) | Individual Finals`).
