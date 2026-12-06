# A Decade at 25 Meters: Era Evolution & Dominance in World Short-Course Swimming Finals (2016–2026)

*An end-to-end sports analytics case study of 210 individual championship finals, 1,674 Top-8 finishes, and 66 relay finals across six consecutive World Aquatics Short-Course Championships (Windsor 2016 → Beijing 2026).*

---

## Executive Summary

Short-course (25m) world championship swimming underwent a seismic transformation between **Windsor 2016** and **Beijing 2026**. By parsing the official World Aquatics LENEX XML/LEF meet files across all six editions (`2016`, `2018`, `2021`, `2022`, `2024`, `2026`), we built six original era-evolution metrics—plus a bonus relay-craft module—to quantify how the sport has changed:

1. **The Time-Travel Test (Speed Inflation):** Across the 34 individual events contested at all six editions, **33 of 34 Gold-medal times were faster in Beijing 2026 than in Windsor 2016** (+2.64% average Gold speed gain). Drop every 2016 World Champion into the 2026 final and **28 of 34 (82.4%) miss the podium**, **7 finish outside the Top 8**, and **only 1 still wins Gold** — Katinka Hosszú's 4:21.67 in the Women's 400m IM.
2. **The Compression Paradox:** Finals tightened through **Melbourne 2022** (2.92% median 1st-to-8th spread), then **snapped back open** in **Budapest 2024 (3.72%)** and **Beijing 2026 (3.89%)**—the widest spreads of the decade. Generational outliers are outrunning the field (+2.64% Gold gain vs. +2.18% median finalist gain).
3. **The Field-Breaker Z-Score:** Normalizing every winning swim against places 2–8 in its own final ranks **Van Mathias' 2026 Men's 100m Breaststroke (55.00, Z = 7.32)** and **Lilly King's 2022 Women's 100m Breaststroke (1:02.67, Z = 7.18)** as the most statistically field-breaking performances of the decade.
4. **The Heartbreak Index (3rd vs. 4th):** Across 204 evaluated finals, the median bronze-vs-4th margin was **0.275s**, **53 finals (26.0%)** were decided by ≤0.10s, **8 medals** were settled by **0.01s**, and **16 bronze medals (7.8%; 15.2% in 50m sprints)** were literally **lost on the starting block**.
5. **Peak-Age & Global Re-Concentration:** Men's Sprint (50–100m) Gold medalists average **25.75 years old**—a **3.5-year premium** over Women's Distance champions (22.22y). Meanwhile, even as finalist nations grew from **34 to 39**, podium hardware **re-concentrated**: Medal HHI climbed from **904 (2016)** to **1,241 (2026)**, with Top-3 nations claiming **50.9%** of individual medals in Beijing.
6. **Bonus — Relay Craft & Beijing's 10-Lane Experiment:** Flying starts buy **0.33s (Men)** and **0.28s (Women)** in 4×50m Free relays, but in 4×200m Free relays flying legs are **0.33–0.36s slower** than Leg 1 because coaches stack their #1 star on leadoff for clean water. Separately, in Beijing 2026's historic 10-lane individual finals, **65 starts from Lanes 0 & 9 produced zero medals**.

---

## 1. Speed Inflation & The Time-Travel Test (2016 → 2026)

![The Time-Travel Test](outputs/charts/01_speed_inflation_time_travel.png)

Across the 34-event matched panel, Gold-medal speed improved by an average of **+2.64%**, while the median finalist improved by **+2.18%**. Sprint freestyle and individual medley drove the biggest gains of the decade:

| Event | 2016 Champion (Windsor) | 2016 Time | 2026 Champion (Beijing) | 2026 Time | Gold Gain | 2016 Gold Place in 2026 |
|---|---|---:|---|---:|---:|---:|
| Men 50m Freestyle | Jesse Puts (NED) | 21.10 | Cameron McEvoy (AUS) | 20.12 | **+4.64%** | **Outside Top 8 (#9)** |
| Women 100m Freestyle | Brittany Elmslie (AUS) | 51.81 | Kate Douglass (USA) | 49.47 | **+4.52%** | **Outside Top 8 (#9)** |
| Women 50m Freestyle | Ranomi Kromowidjojo (NED) | 23.60 | Kate Douglass (USA) | 22.57 | **+4.36%** | #6 |
| Men 200m IM | Shun Wang (CHN) | 1:51.74 | Léon Marchand (FRA) | 1:46.98 | **+4.26%** | #7 |
| Men 100m Freestyle | Simonas Bilis (LTU) | 46.58 | Egor Kornev (RUS) | 44.66 | **+4.12%** | **Outside Top 8 (#9)** |
| *Women 400m IM (Lone Holdout)* | *Katinka Hosszú (HUN)* | *4:21.67* | *Jenna Forrester (AUS)* | *4:22.36* | *−0.26%* | ***Still Gold (#1)*** |

![Stroke Speed Matrix](outputs/charts/08_stroke_speed_matrix.png)

---

## 2. The Compression Paradox: Why Finals Stretched Back Open

![Speed Inflation vs Finals Compression](outputs/charts/02_yearly_speed_vs_compression.png)

We define the **Finals Compression Index (FCI)** as the percentage gap from 1st to 8th place:

$$\text{FCI} = \frac{T_{8\text{th}} - T_{1\text{st}}}{T_{1\text{st}}} \times 100\%$$

Crucially, **Beijing 2026 expanded all 32 non-distance individual finals to 10 lanes (Lanes 0–9)**. Standardizing all six editions to **Top-8 finishers (`place <= 8`)** prevents 9th and 10th place from artificially distorting 2026. Even with strict Top-8 parity, the pattern is unmistakable:
- **2016–2022:** Median FCI tightened from **3.45%** (2016) and **3.74%** (2018) down to **2.92%** in Melbourne 2022, as the field caught up to the leaders.
- **2024–2026:** Median FCI snapped back open to **3.72%** (Budapest 2024) and **3.89%** (Beijing 2026), while Podium Spread (1st-to-3rd) jumped from **0.62%** in 2021 to **1.60%** in 2026. Rather than fields getting weaker, the top of the sport broke away.

---

## 3. Field-Breaker Z-Scores: The Decade's Most Dominant Swims

![Field-Breaker Z-Scores](outputs/charts/03_field_breaker_zscores.png)

To compare dominance across a 20-second sprint and a 4-minute IM on one scale, we compute the **Field-Breaker Z-Score**:

$$Z_{\text{FB}} = \frac{\mu_{2..8} - T_{1\text{st}}}{\sigma_{2..8}}$$

| Rank | Year | Event | Champion | Time | Lead Over 2nd | Field-Breaker Z |
|---:|---:|---|---|---:|---:|---:|
| 1 | 2026 | Men 100m Breaststroke | Van Mathias (USA) | 55.00 | +0.78s (1.42%) | **7.32** |
| 2 | 2022 | Women 100m Breaststroke | Lilly King (USA) | 1:02.67 | +1.23s (1.96%) | **7.18** |
| 3 | 2022 | Women 50m Freestyle | Emma McKeon (AUS) | 23.04 | +0.51s (2.21%) | **6.56** |
| 4 | 2026 | Women 50m Butterfly | Gretchen Walsh (USA) | 24.01 | +0.60s (2.50%) | **6.16** |
| 5 | 2018 | Women 100m Butterfly | Kelsi Dahlia (USA) | 55.01 | +1.21s (2.20%) | **5.72** |
| 6 | 2024 | Men 200m Backstroke | Hubert Kos (HUN) | 1:45.65 | +3.31s (3.13%) | **5.20** |
| 7 | 2018 | Men 400m IM | Daiya Seto (JPN) | 3:56.43 | +6.31s (2.67%) | **4.94** |
| 8 | 2021 | Men 50m Backstroke | Kliment Kolesnikov (RSF) | 22.66 | +0.24s (1.06%) | **4.72** |
| 9 | 2018 | Women 50m Freestyle | Ranomi Kromowidjojo (NED) | 23.19 | +0.48s (2.07%) | **4.50** |
| 10 | 2024 | Men 100m Butterfly | Noè Ponti (SUI) | 47.71 | +0.86s (1.80%) | **4.45** |

---

## 4. The Heartbreak Index & Block-Decided Bronze Medals

![Heartbreak Index](outputs/charts/04_heartbreak_index.png)

Across 204 individual finals with an unshared 3rd place:
- **Median 3rd-vs-4th margin:** `0.275s`
- **Margins ≤ 0.10s:** `53 finals (26.0%)`
- **Exact 0.01s heartbreaks:** `8 finals` (including 2026 Women's 50m Fly where Claire Curzan missed bronze by 0.01s behind Alexandria Perkins, and 2026 Men's 100m Breast where Kirill Prigoda missed by 0.01s behind Ilya Shymanovich)
- **Block-Decided Heartbreaks** (`0 < T_4th - T_3rd <= RT_4th - RT_3rd`): **`16 finals (7.8%)`**, surging to **`15.2%` (7/46)** in 50m sprints and **`13.8%` (8/58)** in 100m events, vs. **`0.0%` (0/41)** in 400m+ distance races.

Standout block-decided 4th-place finishes include **Chris Guiliano** (2026 Men 100m Free: lost bronze by `0.02s` with a `0.03s` slower RT), **Michael Andrew** (2024 Men 100m IM: lost by `0.02s` with a `0.05s` slower RT), and **Kliment Kolesnikov** (2018 Men 50m Back: lost by `0.01s` with a `0.09s` slower RT).

---

## 5. Peak-Age Curves & Global Podium Re-Concentration

![Peak Age Curves](outputs/charts/05_peak_age_curves.png)

![Global Concentration HHI](outputs/charts/06_global_concentration_hhi.png)

- **The 3.5-Year Sprint Age Premium:** Men's Sprint (50–100m) Gold medalists average **25.75 years old** vs. **22.22 years old** for Women's Distance (400–1500m) champions. After a brief post-Paris youth wave in Budapest 2024 (Gold mean age **22.27y**), Beijing 2026 rebounded to **24.00y**, with **37.2%** of finalists aged 25+ and only **12.2%** teenagers (the lowest teen share of the decade).
- **Wider Finals, Narrower Podiums:** Unique finalist nations rose from **34 (2016)** to **39 (2026)**, yet individual medal concentration (HHI) rose steadily from **903.5 (2016)** and **890.0 (2021)** to **1,191.7 (2024)** and **1,241.4 (2026)**. In Beijing 2026, the **Top-3 nations captured 50.9%** of all individual medals for the first time in the decade (led by USA with 30, China with 13, and Australia with 12).

---

## 6. Bonus: Relay Flying-Start Advantage & The 200m Paradox

![Relay Flying-Start Paradox](outputs/charts/07_relay_flying_start_paradox.png)

Across **66 relay finals (2,116 legs)**:
- **4×50m Free:** Flying starts (Legs 2–4) average **+0.33s faster (Men)** and **+0.28s faster (Women)** than flat-start leadoffs.
- **4×100m Free:** Net flying advantage narrows to **+0.14s (Men)** and **+0.13s (Women)**, while Women's anchors surge **+0.27s** faster than leadoffs.
- **The 4×200m Free Paradox:** Flying legs average **0.36s SLOWER (Men)** and **0.33s SLOWER (Women)** than Leg 1! Because coaches routinely stack their #1 fastest 200m freestyler on Leg 1 to secure clean water and lead-leg records, roster talent completely overwhelms the biomechanical flying-start boost.
- **Exchange Risk:** Sub-0.10s "gambler" exchanges rose from **5.7%** (2021) to **10.6%** (2024) and **9.4%** (2026), with legal takeovers touching the exact **−0.03s** DQ threshold.

---

## Reproducibility

```bash
python src/parse_lenex.py          # Parse 2016.lef..2026.xml -> data/*.csv
python src/compute_metrics.py      # Compute all 7 metric pillars -> outputs/metrics/*
python src/generate_charts.py      # Render 8 editorial 300-DPI PNGs -> outputs/charts/*
python src/build_portfolio_html.py # Build interactive HTML portfolio -> portfolio/index.html
```
