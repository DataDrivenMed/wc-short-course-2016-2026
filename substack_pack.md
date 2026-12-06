# Substack Publishing Pack — Article + 3 Substack Notes

---

## PART 1: Ready-to-Paste Substack Article

**Title:** A Decade at 25 Meters: How World Short-Course Swimming Finals Got Faster, Wider, and More Ruthless (2016–2026)  
**Subtitle:** I parsed the official LENEX files from 210 World Championship finals (Windsor 2016 → Beijing 2026). Twenty-eight of 34 Windsor champions wouldn't even medal today—and 16 bronze medals were literally lost on the starting block.  
**Tags:** Swimming, Sports Analytics, Data Journalism, World Aquatics, Short Course

---

*(Copy everything below the line directly into Substack's editor, uploading each PNG where indicated.)*

---

Beijing 2026 just wrapped up—the sixth World Aquatics Short-Course (25m) Championships since Windsor 2016. Over that ten-year stretch, short-course swimming has transformed from a niche off-season meet into an ultra-fast, technically ruthless showcase of underwater power, sprint speed, and razor-thin margins.

To measure *how* the sport actually changed—beyond just counting world records—I parsed the official World Aquatics LENEX XML/LEF result files from all six editions (**Windsor 2016, Hangzhou 2018, Abu Dhabi 2021, Melbourne 2022, Budapest 2024, and Beijing 2026**). That gave me every single official swim time, reaction time, split, lane, birthdate, and relay leg across **210 individual finals, 1,674 Top-8 finishes, and 66 relay finals**.

Here are the six biggest discoveries—plus one unexpected quirk from Beijing 2026's historic 10-lane experiment.

---

### 1. The Time-Travel Test: 28 of 34 Windsor 2016 Champions Miss the 2026 Podium

Across the 34 individual events contested at all six championships, **33 of 34 Gold-medal times were faster in Beijing 2026 than in Windsor 2016**, with an average Gold-medal speed gain of **+2.64%**.

To make that leap concrete, I ran a simple **Time-Travel Test**: drop every Windsor 2016 Gold-medal time directly into the Beijing 2026 final and see where it finishes.

- **Only 1 of 34** still wins Gold: **Katinka Hosszú's** 4:21.67 in the Women's 400m IM (ahead of Jenna Forrester's 4:22.36).
- **28 of 34 (82.4%)** miss the podium entirely.
- **7 of 34 (20.6%)** don't even finish in the Top 8—including Men's 50m Free (Jesse Puts' 21.10 vs. Cameron McEvoy's 20.12), Men's 100m Free (Simonas Bilis' 46.58 vs. Egor Kornev's 44.66), and Women's 100m Free (Brittany Elmslie's 51.81 vs. Kate Douglass' 49.47).

**[INSERT IMAGE: `outputs/charts/01_speed_inflation_time_travel.png`]**

Looking across the full stroke-by-distance grid, sprint freestyle and individual medley drove the biggest leap of the decade—with Men's 50m Free (+4.64%), Women's 100m Free (+4.52%), Women's 50m Free (+4.36%), and Men's 200m IM (+4.26%, Léon Marchand's 1:46.98 vs. Shun Wang's 1:51.74) leading the charge.

**[INSERT IMAGE: `outputs/charts/08_stroke_speed_matrix.png`]**

---

### 2. The Compression Paradox: Why 2024–2026 Finals Stretched Back Open

Conventional wisdom says that as global depth improves, championship finals get tighter. The data reveals a surprising reversal.

First, a crucial methodological catch: **Beijing 2026 expanded all 32 non-distance individual finals to 10 lanes (Lanes 0–9)**. If you naively compare 1st-to-last across years, 2026 looks artificially wide because of 9th and 10th place. So I standardized every edition on **Top-8 finishers** (and side note: across **65 starts from Lanes 0 and 9 in Beijing 2026, zero swimmers won a medal**).

Even with strict Top-8 parity, look at what happened to the **Finals Compression Index** (the percentage gap from 1st to 8th):
- Finals tightened steadily from **3.74%** in Hangzhou 2018 down to **2.92%** in **Melbourne 2022**—the tightest era of the decade.
- Then they **snapped back open** to **3.72%** in Budapest 2024 and **3.89%** in Beijing 2026—the widest spreads of the decade.

Why? Because **Gold is outrunning the field**. Through 2022, the median finalist was improving slightly faster than Gold. In 2024 and 2026, generational outliers pushed Gold speed to **+2.64%** over 2016 while the median finalist reached **+2.18%**, doubling the 1st-to-3rd Podium Spread from **0.62%** (2021) to **1.60%** (2026).

**[INSERT IMAGE: `outputs/charts/02_yearly_speed_vs_compression.png`]**

---

### 3. The Field-Breaker Z-Score: Ranking the Decade's Most Dominant Swims

How do you compare a 0.51-second blowout in a 50m freestyle to a 6.31-second rout in a 400m IM?

I created the **Field-Breaker Z-Score**: how many standard deviations faster the winner swam than the mean of places 2 through 8 in that exact final. Across all 210 individual finals from 2016 to 2026, here are the top five field-breaking performances:

1. **Van Mathias (USA)** — 2026 Men's 100m Breaststroke (`55.00`, +0.78s over 2nd, **Z = 7.32**)
2. **Lilly King (USA)** — 2022 Women's 100m Breaststroke (`1:02.67`, +1.23s over 2nd, **Z = 7.18**)
3. **Emma McKeon (AUS)** — 2022 Women's 50m Freestyle (`23.04`, +0.51s over 2nd, **Z = 6.56**)
4. **Gretchen Walsh (USA)** — 2026 Women's 50m Butterfly (`24.01`, +0.60s over 2nd, **Z = 6.16**)
5. **Kelsi Dahlia (USA)** — 2018 Women's 100m Butterfly (`55.01`, +1.21s over 2nd, **Z = 5.72**)

**[INSERT IMAGE: `outputs/charts/03_field_breaker_zscores.png`]**

---

### 4. The Heartbreak Index: 1 in 4 Bronze Medals Decided by ≤0.10s — and 16 Lost on the Block

Fourth place is the loneliest finish in sport. Across 204 individual finals with an unshared bronze medal:
- The median gap between 3rd and 4th was just **0.275 seconds**.
- **53 finals (26.0%)** were decided by **0.10 seconds or less**, and **8 medals** were settled by a single hundredth (**0.01s**).
- Most brutally, in **16 finals (7.8%)**—and **15.2% of all 50m sprints**—the 4th-place swimmer actually swam faster in the water than the bronze medalist, losing the podium purely because their reaction time off the starting block was slower than the final margin.

Recent examples from the data: **Chris Guiliano** in the 2026 Men's 100m Free (missed bronze by `0.02s`, reacted `0.03s` slower than Flynn Southam), **Michael Andrew** in the 2024 Men's 100m IM (missed by `0.02s`, reacted `0.05s` slower), and **Kliment Kolesnikov** in the 2018 Men's 50m Back (missed by `0.01s`, reacted `0.09s` slower).

**[INSERT IMAGE: `outputs/charts/04_heartbreak_index.png`]**

---

### 5. The 3.5-Year Sprint Age Premium — and Podium Re-Concentration

Two structural trends stood out in the demographics and medal tables:

- **Sprinters peak much older in short course:** Across all six editions, **Men's Sprint (50–100m) Gold medalists averaged 25.75 years old**—a full **3.5 years older** than Women's Distance (400–1500m) champions (**22.22y**). After a post-Paris youth wave in Budapest 2024 (Gold avg **22.27y**), Beijing 2026 snapped back to **24.00y**, with **37.2%** of finalists aged 25+ and the lowest teenager share of the decade (**12.2%**).

**[INSERT IMAGE: `outputs/charts/05_peak_age_curves.png`]**

- **Wider finals, narrower podiums:** Even though unique finalist nations rose from **34 (2016)** to **39 (2026)**, individual medal concentration (measured by the Herfindahl-Hirschman Index) climbed steadily from **904 (2016)** to **1,241 (2026)**. In Beijing 2026, the **Top-3 nations captured 50.9%** of all individual medals for the first time in the decade (USA 30, China 13, Australia 12).

**[INSERT IMAGE: `outputs/charts/06_global_concentration_hhi.png`]**

---

### 6. Bonus: The Relay Flying-Start Advantage & The 4×200m Leadoff Paradox

Finally, I analyzed **66 relay finals (2,116 legs)** to measure how much speed a flying start actually buys in single-gender freestyle relays:
- **4×50m Free:** Flying legs (Legs 2–4) average **+0.33s faster (Men)** and **+0.28s faster (Women)** than flat-start leadoffs.
- **4×100m Free:** The net edge narrows to **+0.14s (Men)** and **+0.13s (Women)**—though Women's anchors surge **+0.27s** faster than leadoffs.
- **4×200m Free:** Flying legs are actually **0.36s SLOWER (Men)** and **0.33s SLOWER (Women)** than Leg 1! Why? Coaches overwhelmingly stack their #1 fastest 200m swimmer on Leg 1 to grab clean water and chase records—an effect so strong that it completely overwhelms the biomechanical flying-start advantage.

Meanwhile, relay exchange risk-taking hit decade highs in 2024–2026, with roughly **10%** of all exchanges clocking under 0.10 seconds and legal takeovers touching the exact **−0.03s** DQ threshold.

**[INSERT IMAGE: `outputs/charts/07_relay_flying_start_paradox.png`]**

---

*Methodology note: All results were parsed directly from official World Aquatics LENEX XML/LEF files (2016–2026). Longitudinal 2016→2026 speed comparisons use the 34 individual events contested at all six editions; cross-era compression, Z-score, age, and nation metrics standardize on Top-8 finishers (`place <= 8`) to account for Beijing 2026's 10-lane format and 2022–2026 timed-final distance events.*

*If you enjoyed this deep dive, subscribe for more sports analytics breakdowns—and let me know in the comments which stat surprised you most.*

---

## PART 2: Three Ready-to-Post Substack Notes

### Note 1 (Publish right after the article goes live)
**Attach:** `outputs/charts/01_speed_inflation_time_travel.png`

> Drop every Windsor 2016 World Short-Course Swimming Champion into the Beijing 2026 final:
>
> • 28 of 34 miss the podium
> • 7 don't even make the Top 8
> • Only ONE still wins Gold (Katinka Hosszú's 4:21.67 in the 400m IM)
>
> I parsed 10 years of official World Aquatics LENEX files (210 finals, 1,674 Top-8 swims) to map how 25-meter swimming transformed from 2016 to 2026. Full breakdown + 8 charts here: [LINK TO SUBSTACK POST]

### Note 2 (Publish 2 days later)
**Attach:** `outputs/charts/04_heartbreak_index.png`

> Fourth place is the cruelest spot in swimming.
>
> Across 204 World Short-Course finals (2016–2026), 1 in 4 bronze medals was decided by ≤0.10s—and 16 bronze medals (15.2% in 50m sprints) were literally lost on the starting block, where 4th place swam faster in the water but gave away more than the finish margin in reaction time.
>
> Full interactive breakdown in my latest post: [LINK TO SUBSTACK POST]

### Note 3 (Publish 4 days later)
**Attach:** `outputs/charts/07_relay_flying_start_paradox.png`

> My favorite quirk from analyzing 2,116 World Short-Course relay legs (2016–2026):
>
> In 4×50m Free relays, a flying start buys +0.33s for men and +0.28s for women.
> In 4×200m Free relays, flying legs are 0.35s SLOWER than Leg 1.
>
> Why? Coaches front-load their #1 star on Leg 1 for clean water—and that lineup-stacking effect completely outweighs the flying-start boost. Full post: [LINK TO SUBSTACK POST]
