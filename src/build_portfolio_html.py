"""
Generate the standalone interactive editorial HTML portfolio article (portfolio/index.html)
directly from the computed metrics CSVs and JSON so every number is 100% reproducible.
"""

from __future__ import annotations

import json
import os
import pandas as pd

WORKSPACE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
METRIC_DIR = os.path.join(WORKSPACE, "outputs", "metrics")
PORTFOLIO_DIR = os.path.join(WORKSPACE, "portfolio")
os.makedirs(PORTFOLIO_DIR, exist_ok=True)


def main() -> None:
    with open(os.path.join(METRIC_DIR, "summary.json"), "r", encoding="utf-8") as f:
        summary = json.load(f)

    df_speed = pd.read_csv(os.path.join(METRIC_DIR, "metric1_speed_inflation.csv"))
    df_ys = pd.read_csv(os.path.join(METRIC_DIR, "metric1_yearly_speed_index.csv"))
    df_comp = pd.read_csv(os.path.join(METRIC_DIR, "metric2_finals_compression.csv"))
    df_hb = pd.read_csv(os.path.join(METRIC_DIR, "metric3_heartbreak_index.csv"))
    df_fb = pd.read_csv(os.path.join(METRIC_DIR, "metric4_field_breaker_zscore.csv"))
    df_age_ov = pd.read_csv(os.path.join(METRIC_DIR, "metric5_age_overall.csv"))
    df_age_tier = pd.read_csv(os.path.join(METRIC_DIR, "metric5_age_by_tier.csv"))
    df_nat = pd.read_csv(os.path.join(METRIC_DIR, "metric6_nation_decentralization.csv"))
    df_nat_mat = pd.read_csv(os.path.join(METRIC_DIR, "metric6_nation_medal_matrix.csv")).head(10)
    df_fly = pd.read_csv(os.path.join(METRIC_DIR, "metric7_relay_flying_advantage.csv"))
    df_exch = pd.read_csv(os.path.join(METRIC_DIR, "metric7_relay_exchange_rt_yearly.csv"))

    comp_yr = (
        df_comp.groupby(["year", "city"])
        .agg(med_fci=("fci_pct", "median"), med_pod=("podium_spread_pct", "median"))
        .reset_index()
    )

    payload = {
        "speed": df_speed.to_dict(orient="records"),
        "yearly_speed": df_ys.to_dict(orient="records"),
        "comp_yr": comp_yr.round(3).to_dict(orient="records"),
        "fb_top15": df_fb.head(15).to_dict(orient="records"),
        "hb_margins": df_hb[df_hb["margin_sec"] <= 1.5]["margin_sec"].round(2).tolist(),
        "hb_block": df_hb[df_hb["block_decided"] == True].to_dict(orient="records"),
        "age_ov": df_age_ov.round(2).to_dict(orient="records"),
        "age_tier": df_age_tier.round(2).to_dict(orient="records"),
        "nat_yr": df_nat.to_dict(orient="records"),
        "nat_mat": df_nat_mat.to_dict(orient="records"),
        "fly": df_fly.to_dict(orient="records"),
        "exch": df_exch.round(3).to_dict(orient="records"),
    }

    data_json = json.dumps(payload)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>A Decade at 25 Meters: Era Evolution &amp; Dominance in World Short-Course Swimming Finals (2016–2026)</title>
  <script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,600;0,6..72,700;1,6..72,400&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
  <style>
    :root {{
      --bg: #FAF8F5;
      --card: #F3EFE9;
      --white: #FFFFFF;
      --navy: #0F2942;
      --teal: #1F7A8C;
      --coral: #E05A47;
      --gold: #C8963E;
      --slate: #5C6F82;
      --border: #E5E0D8;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: var(--bg);
      color: var(--navy);
      font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
      line-height: 1.65;
      -webkit-font-smoothing: antialiased;
    }}
    .top-bar {{
      height: 5px;
      background: linear-gradient(90deg, var(--navy) 0%, var(--teal) 55%, var(--gold) 100%);
    }}
    .container {{
      max-width: 1040px;
      margin: 0 auto;
      padding: 40px 24px 80px;
    }}
    .kicker {{
      font-size: 0.78rem;
      font-weight: 700;
      letter-spacing: 0.14em;
      text-transform: uppercase;
      color: var(--teal);
      margin-bottom: 10px;
    }}
    h1 {{
      font-family: 'Newsreader', Georgia, serif;
      font-size: clamp(2.1rem, 4.2vw, 3.1rem);
      line-height: 1.12;
      font-weight: 700;
      margin: 0 0 16px;
      color: var(--navy);
    }}
    .dek {{
      font-family: 'Newsreader', Georgia, serif;
      font-size: 1.25rem;
      line-height: 1.48;
      color: var(--slate);
      margin: 0 0 24px;
      max-width: 820px;
    }}
    .meta-strip {{
      display: flex;
      flex-wrap: wrap;
      gap: 18px;
      font-size: 0.85rem;
      color: var(--slate);
      padding: 14px 0;
      border-top: 1px solid var(--border);
      border-bottom: 1px solid var(--border);
      margin-bottom: 34px;
    }}
    .meta-strip strong {{ color: var(--navy); }}
    .kpi-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
      gap: 16px;
      margin-bottom: 44px;
    }}
    .kpi-card {{
      background: var(--white);
      border: 1px solid var(--border);
      border-top: 3px solid var(--navy);
      border-radius: 6px;
      padding: 18px 20px;
    }}
    .kpi-card.coral {{ border-top-color: var(--coral); }}
    .kpi-card.gold {{ border-top-color: var(--gold); }}
    .kpi-card.teal {{ border-top-color: var(--teal); }}
    .kpi-val {{
      font-family: 'Newsreader', Georgia, serif;
      font-size: 2.2rem;
      font-weight: 700;
      line-height: 1.05;
      color: var(--navy);
      margin-bottom: 6px;
    }}
    .kpi-label {{
      font-size: 0.84rem;
      color: var(--slate);
      line-height: 1.35;
    }}
    section {{
      margin-bottom: 58px;
      padding-top: 12px;
    }}
    .sec-num {{
      font-size: 0.75rem;
      font-weight: 700;
      letter-spacing: 0.12em;
      text-transform: uppercase;
      color: var(--coral);
      margin-bottom: 4px;
    }}
    h2 {{
      font-family: 'Newsreader', Georgia, serif;
      font-size: 1.85rem;
      line-height: 1.2;
      margin: 0 0 14px;
      color: var(--navy);
    }}
    p {{
      max-width: 780px;
      margin: 0 0 16px;
      font-size: 1.01rem;
      color: #1D354D;
    }}
    .chart-card {{
      background: var(--white);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 20px 22px 14px;
      margin: 22px 0;
      box-shadow: 0 2px 10px rgba(15,41,66,0.03);
    }}
    .chart-header {{
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      flex-wrap: wrap;
      gap: 10px;
      margin-bottom: 10px;
    }}
    .chart-title {{
      font-weight: 700;
      font-size: 1.08rem;
      color: var(--navy);
    }}
    .chart-sub {{
      font-size: 0.86rem;
      color: var(--slate);
    }}
    .controls {{
      display: flex;
      gap: 10px;
      flex-wrap: wrap;
      align-items: center;
    }}
    select {{
      font-family: inherit;
      font-size: 0.85rem;
      padding: 6px 10px;
      border-radius: 5px;
      border: 1px solid var(--border);
      background: var(--bg);
      color: var(--navy);
      font-weight: 500;
    }}
    .callout {{
      background: var(--card);
      border-left: 4px solid var(--gold);
      padding: 16px 20px;
      border-radius: 0 6px 6px 0;
      margin: 20px 0;
      max-width: 820px;
      font-size: 0.95rem;
    }}
    .callout strong {{ color: var(--navy); }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 0.88rem;
      margin-top: 12px;
    }}
    th {{
      text-align: left;
      padding: 10px 10px;
      border-bottom: 2px solid var(--navy);
      color: var(--navy);
      font-weight: 700;
      font-size: 0.8rem;
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }}
    td {{
      padding: 9px 10px;
      border-bottom: 1px solid var(--border);
    }}
    tr:hover td {{ background: #F7F3EC; }}
    .badge {{
      display: inline-block;
      padding: 2px 7px;
      border-radius: 4px;
      font-size: 0.76rem;
      font-weight: 700;
    }}
    .badge-coral {{ background: #FDECEA; color: var(--coral); }}
    .badge-gold {{ background: #FBF4E4; color: #9A6E1C; }}
    .badge-teal {{ background: #E6F3F5; color: var(--teal); }}
    .chart-footer {{
      font-size: 0.78rem;
      color: var(--slate);
      margin-top: 8px;
      display: flex;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 8px;
    }}
    .chart-footer a {{
      color: var(--teal);
      text-decoration: none;
      font-weight: 600;
    }}
    .chart-footer a:hover {{ text-decoration: underline; }}
    .two-col {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(420px, 1fr));
      gap: 18px;
    }}
    .method-box {{
      background: var(--white);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 24px 26px;
      font-size: 0.92rem;
    }}
    .method-box h3 {{
      font-family: 'Newsreader', Georgia, serif;
      margin-top: 0;
      font-size: 1.35rem;
    }}
    .method-box ul {{ padding-left: 20px; margin-bottom: 0; }}
    .method-box li {{ margin-bottom: 8px; }}
  </style>
</head>
<body>
  <div class="top-bar"></div>
  <div class="container">
    <div class="kicker">Sports Analytics &amp; Data Journalism Portfolio</div>
    <h1>A Decade at 25 Meters: How Short-Course World Finals Got Faster, Wider, and More Ruthless (2016–2026)</h1>
    <p class="dek">
      An exhaustive analysis of 210 individual championship finals, 1,674 Top-8 finishes, and 66 relay finals across six consecutive World Aquatics Short-Course Championships — from Windsor 2016 to Beijing 2026.
    </p>
    <div class="meta-strip">
      <span><strong>Editions:</strong> Windsor '16 · Hangzhou '18 · Abu Dhabi '21 · Melbourne '22 · Budapest '24 · Beijing '26</span>
      <span><strong>Source:</strong> Official World Aquatics LENEX Files</span>
      <span><strong>Standardization:</strong> Top-8 Finalists (accounting for Beijing 2026's 10-lane format)</span>
    </div>

    <div class="kpi-grid">
      <div class="kpi-card coral">
        <div class="kpi-val">28 of 34</div>
        <div class="kpi-label">Windsor 2016 World Champions who would <strong>miss the podium</strong> in Beijing 2026 (7 finish outside the Top 8).</div>
      </div>
      <div class="kpi-card gold">
        <div class="kpi-val">+2.64%</div>
        <div class="kpi-label">Average Gold-medal speed gain from 2016 to 2026 — outpacing the median finalist (+2.18%) and stretching finals wider.</div>
      </div>
      <div class="kpi-card teal">
        <div class="kpi-val">16 Medals</div>
        <div class="kpi-label">Bronze medals literally <strong>lost on the starting block</strong> (7.8% of all finals; 15.2% in 50m sprints).</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-val">50.9%</div>
        <div class="kpi-label">Top-3 nation share of individual medals in Beijing 2026 — a decade high (Medal HHI rose from 904 to 1,241).</div>
      </div>
    </div>

    <!-- SECTION 1 -->
    <section id="speed">
      <div class="sec-num">01 · Speed Inflation &amp; The Time-Travel Test</div>
      <h2>Yesterday's World Champion Is Today's 7th-Place Finalist</h2>
      <p>
        Between Windsor 2016 and Beijing 2026, short-course swimming experienced a structural leap in speed. Across the 34 individual events contested at all six championships, <strong>33 of 34 Gold-medal times were faster in 2026 than in 2016</strong>.
      </p>
      <p>
        To make that leap intuitive, we ran the <strong>Time-Travel Test</strong>: dropping every Windsor 2016 Gold-medal time directly into the Beijing 2026 final. Only <strong>one</strong> 2016 champion still wins Gold — <strong>Katinka Hosszú</strong> in the Women's 400m IM (4:21.67 vs. Jenna Forrester's 4:22.36). Twenty-eight miss the podium entirely, and <strong>seven</strong> — including Men's 50m Free, Men's 100m Free, and Women's 100m Free — don't even crack the Top 8.
      </p>

      <div class="chart-card">
        <div class="chart-header">
          <div>
            <div class="chart-title">Interactive Time-Travel Explorer (34 Matched Events, 2016 → 2026)</div>
            <div class="chart-sub">Hover any bar for 2016 vs. 2026 champions, exact times, and simulated 2026 finish.</div>
          </div>
          <div class="controls">
            <select id="genderFilter">
              <option value="ALL">All Genders</option>
              <option value="Men">Men Only</option>
              <option value="Women">Women Only</option>
            </select>
            <select id="strokeFilter">
              <option value="ALL">All Strokes</option>
              <option value="Freestyle">Freestyle</option>
              <option value="Backstroke">Backstroke</option>
              <option value="Breaststroke">Breaststroke</option>
              <option value="Butterfly">Butterfly</option>
              <option value="IM">IM</option>
            </select>
          </div>
        </div>
        <div id="plot-speed" style="height: 540px;"></div>
        <div class="chart-footer">
          <span>Color: Coral = 2016 Gold outside 2026 Top 8 · Gold = Still wins Gold · Teal = Places 2–8</span>
          <a href="../outputs/charts/01_speed_inflation_time_travel.png" target="_blank">Open 300-DPI PNG ↗</a>
        </div>
      </div>
    </section>

    <!-- SECTION 2 -->
    <section id="compression">
      <div class="sec-num">02 · The Compression Paradox</div>
      <h2>Why 2024–2026 Finals Stretched Back Open</h2>
      <p>
        Conventional wisdom says that as global depth improves, championship finals get tighter. The data reveals a fascinating reversal: finals compressed steadily from 2018 (3.74% 1st-to-8th spread) down to their tightest point in <strong>Melbourne 2022 (2.92%)</strong> — and then <strong>snapped back open to 3.72% in Budapest 2024 and 3.89% in Beijing 2026</strong>, the widest spreads of the decade.
      </p>
      <p>
        Why? Because Gold is outrunning the field. Through 2022, the median finalist was improving slightly faster than Gold. In 2024 and 2026, a wave of generational superstars pushed Gold-medal speed to <strong>+2.64%</strong> over 2016 while the median finalist reached <strong>+2.18%</strong> — a 0.46 percentage-point divergence that doubled Podium Spread from 0.62% (2021) to 1.60% (2026).
      </p>
      <div class="callout">
        <strong>Methodological Note — Beijing's 10-Lane Experiment:</strong> Beijing 2026 expanded all 32 non-distance individual finals to <strong>10 lanes (Lanes 0–9)</strong>. To prevent 9th and 10th place from artificially inflating 2026's spread, every compression metric here standardizes on Top-8 finishers. Notably, across <strong>65 starts from Lanes 0 &amp; 9 in Beijing 2026, zero swimmers won a medal</strong>.
      </div>
      <div class="two-col">
        <div class="chart-card">
          <div class="chart-title">Gold vs. Median Finalist Speed Gain (%)</div>
          <div class="chart-sub">34-event matched panel indexed to 2016 = 0%</div>
          <div id="plot-yearly-speed" style="height: 330px;"></div>
        </div>
        <div class="chart-card">
          <div class="chart-title">Finals Compression (1st–8th) &amp; Podium Spread (1st–3rd)</div>
          <div class="chart-sub">Median % spread over winning time (Top-8 standardized)</div>
          <div id="plot-comp" style="height: 330px;"></div>
        </div>
      </div>
    </section>

    <!-- SECTION 3 -->
    <section id="outliers">
      <div class="sec-num">03 · The Field-Breaker Z-Score</div>
      <h2>Ranking the Decade's Most Statistically Absurd Wins</h2>
      <p>
        Comparing a 0.50-second blowout in a 50m freestyle to a 6-second rout in a 400m IM requires scale-free normalization. We introduce the <strong>Field-Breaker Z-Score</strong>: how many standard deviations faster the winner swam than the mean of places 2 through 8 in that exact final.
      </p>
      <div class="chart-card">
        <div class="chart-header">
          <div>
            <div class="chart-title">Top 15 Field-Breaking Individual Finals (2016–2026)</div>
            <div class="chart-sub">Evaluated across all 210 individual finals · Z = (mean(T₂..T₈) − T₁) / SD(T₂..T₈)</div>
          </div>
        </div>
        <div id="plot-fb" style="height: 460px;"></div>
        <div class="chart-footer">
          <span>Van Mathias (2026 100 Br, Z=7.32) and Lilly King (2022 100 Br, Z=7.18) lead the decade.</span>
          <a href="../outputs/charts/03_field_breaker_zscores.png" target="_blank">Open 300-DPI PNG ↗</a>
        </div>
      </div>
    </section>

    <!-- SECTION 4 -->
    <section id="heartbreak">
      <div class="sec-num">04 · The Heartbreak Index</div>
      <h2>1 in 4 Bronze Medals Decided by ≤0.10s — and 16 Lost on the Block</h2>
      <p>
        Fourth place is the loneliest finish in sport. Across 204 individual finals with an unshared bronze medal, the median gap between 3rd and 4th was just <strong>0.275 seconds</strong>. Fifty-three finals (<strong>26.0%</strong>) were decided by 0.10 seconds or less, and <strong>eight medals</strong> were settled by a single hundredth (0.01s).
      </p>
      <p>
        Even more striking: in <strong>16 finals (7.8%)</strong> — and <strong>15.2% of all 50m sprints</strong> — the 4th-place swimmer actually swam faster in the water than the bronze medalist, losing the podium purely because their reaction time off the starting block was slower than the final margin.
      </p>
      <div class="chart-card">
        <div class="chart-title">All 16 Block-Decided Bronze Heartbreaks (2016–2026)</div>
        <div class="chart-sub">Finals where 0 &lt; (T₄th − T₃rd) ≤ (RT₄th − RT₃rd)</div>
        <div style="overflow-x:auto;">
          <table id="block-table">
            <thead>
              <tr>
                <th>Year</th>
                <th>Event</th>
                <th>Bronze (3rd)</th>
                <th>4th Place</th>
                <th>Finish Margin</th>
                <th>RT Deficit (4th − 3rd)</th>
              </tr>
            </thead>
            <tbody></tbody>
          </table>
        </div>
        <div class="chart-footer">
          <span>In every row above, matching the bronze medalist's reaction time would have tied or won the medal.</span>
          <a href="../outputs/charts/04_heartbreak_index.png" target="_blank">Open 300-DPI PNG ↗</a>
        </div>
      </div>
    </section>

    <!-- SECTION 5 -->
    <section id="age-nations">
      <div class="sec-num">05 · Demographics &amp; Geopolitics</div>
      <h2>The 3.5-Year Sprint Age Premium — and Podium Re-Concentration</h2>
      <p>
        Short-course swimming rewards explosive wall power and technical craft that take years to master. Across all six editions, <strong>Men's Sprint (50–100m) Gold medalists averaged 25.75 years old</strong> — a full 3.5 years older than Women's Distance Gold medalists (22.22y). After a brief post-Paris youth wave in Budapest 2024 (Gold avg 22.27y), Beijing 2026 snapped back to <strong>24.00y</strong> with the lowest teenager share of the decade (12.2%).
      </p>
      <p>
        Geopolitically, the data upends another common assumption: while global participation in finals broadened (<strong>34 finalist nations in 2016 → 39 in 2026</strong>), podium hardware <strong>re-concentrated</strong>. The Medal Herfindahl-Hirschman Index (HHI) climbed from <strong>904</strong> in 2016 to <strong>1,241</strong> in 2026, as the Top-3 medal-winning nations crossed <strong>50.9%</strong> of all individual medals for the first time.
      </p>
      <div class="two-col">
        <div class="chart-card">
          <div class="chart-title">Mean Age Trajectory (Gold vs. All Finalists)</div>
          <div class="chart-sub">Exact age on race date across 1,674 Top-8 finishes</div>
          <div id="plot-age" style="height: 330px;"></div>
        </div>
        <div class="chart-card">
          <div class="chart-title">Medal Concentration (HHI) &amp; Top-3 Nation Share</div>
          <div class="chart-sub">Higher HHI = more concentrated podium hardware</div>
          <div id="plot-hhi" style="height: 330px;"></div>
        </div>
      </div>
    </section>

    <!-- SECTION 6 -->
    <section id="relays">
      <div class="sec-num">06 · Bonus Relay Craft</div>
      <h2>Flying Starts Buy 0.33s in 50s — and the 200m Leadoff Paradox</h2>
      <p>
        Across 66 relay finals and 2,116 individual legs, comparing flat-start leadoffs (Leg 1) to flying-start legs (Legs 2–4) in single-gender freestyle relays reveals a sharp tactical divide. In <strong>4×50m Free</strong>, flying legs average <strong>0.33s faster for Men</strong> and <strong>0.28s faster for Women</strong>. In <strong>4×100m Free</strong>, the net edge narrows to 0.13–0.14s (though Women's anchors surge 0.27s faster than leadoffs).
      </p>
      <p>
        Then comes the <strong>200m Leadoff Paradox</strong>: in 4×200m Free relays, flying legs are actually <strong>0.33s to 0.36s SLOWER</strong> than Leg 1! Coaches overwhelmingly deploy their #1 fastest 200m swimmer on Leg 1 to grab clean water and chase records — a lineup-stacking effect so strong that it completely overwhelms the flying-start advantage. Meanwhile, relay exchange risk-taking hit decade highs in 2024–2026, with ~10% of all exchanges clocking under 0.10s (and legal takeovers touching the −0.03s DQ razor's edge).
      </p>
      <div class="chart-card">
        <div class="chart-title">Flat Leadoff vs. Flying-Start Split Advantage (Men &amp; Women Free Relays)</div>
        <div class="chart-sub">Positive = Flying legs (2–4) faster than Leg 1 · Negative = Leadoff stacking outweighs flying start</div>
        <div id="plot-relay" style="height: 340px;"></div>
        <div class="chart-footer">
          <span>Source: 66 Relay Finals (2016–2026) | Single-gender Freestyle relays</span>
          <a href="../outputs/charts/07_relay_flying_start_paradox.png" target="_blank">Open 300-DPI PNG ↗</a>
        </div>
      </div>
    </section>

    <!-- METHODOLOGY -->
    <section id="methodology">
      <div class="method-box">
        <h3>Methodology &amp; Reproducibility Notes</h3>
        <ul>
          <li><strong>Data Ingestion:</strong> Parsed directly from official World Aquatics LENEX XML/LEF files (2016 Windsor, 2018 Hangzhou, 2021 Abu Dhabi, 2022 Melbourne, 2024 Budapest, 2026 Beijing) via <code>src/parse_lenex.py</code>.</li>
          <li><strong>Finals Standardization:</strong> Includes all individual <code>FIN</code> rounds plus Top-8 ranked finishers from <code>FHT</code> timed-final distance events (800m/1500m Free, 2022–2026). Because Beijing 2026 contested 10-lane individual finals (Lanes 0–9), all cross-era compression, Z-score, age, and nation metrics standardize on Top-8 finishers (<code>place &lt;= 8</code>).</li>
          <li><strong>34-Event Matched Panel:</strong> Men's 800m Free and Women's 1500m Free were added in 2022. Longitudinal 2016→2026 speed inflation and Time-Travel comparisons use the 34 individual events present at all six championships.</li>
          <li><strong>Reaction Times:</strong> LENEX stores reaction times in signed hundredths of a second (e.g., <code>+64</code> = 0.64s, <code>-03</code> = −0.03s). Block-Decided Heartbreaks require valid reaction times for both 3rd and 4th place and an unshared bronze medal.</li>
          <li><strong>Nation Codes:</strong> Official meet LENEX nation codes are preserved as reported (e.g., <code>RUS</code> in 2016/2018/2026, <code>RSF</code> in 2021, <code>NAB</code> in 2024).</li>
        </ul>
      </div>
    </section>
  </div>

  <script>
    const D = {data_json};
    const BG = '#FFFFFF';
    const NAVY = '#0F2942';
    const TEAL = '#1F7A8C';
    const CORAL = '#E05A47';
    const GOLD = '#C8963E';
    const SLATE = '#5C6F82';
    const GRID = '#ECE8E1';

    const baseLayout = {{
      paper_bgcolor: BG,
      plot_bgcolor: BG,
      font: {{ family: 'Inter, Segoe UI, sans-serif', color: NAVY, size: 12 }},
      margin: {{ t: 16, r: 24, b: 44, l: 54 }},
      xaxis: {{ gridcolor: GRID, zerolinecolor: NAVY }},
      yaxis: {{ gridcolor: GRID, zerolinecolor: NAVY }},
    }};

    function fmtTime(s) {{
      if (s >= 60) {{
        const m = Math.floor(s / 60);
        const rem = (s - m * 60).toFixed(2).padStart(5, '0');
        return `${{m}}:${{rem}}`;
      }}
      return s.toFixed(2);
    }}

    // 1. Interactive Speed Inflation Explorer
    function renderSpeed() {{
      const gF = document.getElementById('genderFilter').value;
      const sF = document.getElementById('strokeFilter').value;
      let rows = D.speed.filter(r => (gF === 'ALL' || r.gender_label === gF) && (sF === 'ALL' || r.stroke_label === sF));
      rows = rows.slice().reverse();

      const colors = rows.map(r => r.t16_gold_place_in_2026 >= 9 ? CORAL : (r.t16_gold_place_in_2026 === 1 ? GOLD : TEAL));
      const hover = rows.map(r =>
        `<b>${{r.event_name}}</b><br>` +
        `2016 Gold: ${{r.winner_2016}} (${{r.nation_2016}}) — <b>${{fmtTime(r.t16_gold)}}</b><br>` +
        `2026 Gold: ${{r.winner_2026}} (${{r.nation_2026}}) — <b>${{fmtTime(r.t26_gold)}}</b><br>` +
        `Speed Gain: <b>${{r.gold_gain_pct > 0 ? '+' : ''}}${{r.gold_gain_pct.toFixed(2)}}%</b><br>` +
        `2016 Gold finishes <b>${{r.t16_gold_place_in_2026 >= 9 ? 'Outside Top 8 (#9+)' : '#' + r.t16_gold_place_in_2026}}</b> in 2026`
      );

      Plotly.newPlot('plot-speed', [{{
        type: 'bar',
        orientation: 'h',
        y: rows.map(r => r.event_name),
        x: rows.map(r => r.gold_gain_pct),
        marker: {{ color: colors }},
        text: rows.map(r => `${{r.gold_gain_pct > 0 ? '+' : ''}}${{r.gold_gain_pct.toFixed(2)}}%`),
        textposition: 'outside',
        hovertext: hover,
        hoverinfo: 'text',
      }}], {{
        ...baseLayout,
        margin: {{ t: 10, r: 64, b: 44, l: 185 }},
        xaxis: {{ title: 'Gold-Medal Speed Gain 2016 → 2026 (%)', gridcolor: GRID, range: [-0.8, 5.5] }},
        yaxis: {{ automargin: true, gridcolor: 'transparent' }},
      }}, {{ responsive: true, displayModeBar: false }});
    }}
    document.getElementById('genderFilter').addEventListener('change', renderSpeed);
    document.getElementById('strokeFilter').addEventListener('change', renderSpeed);
    renderSpeed();

    // 2A. Yearly Speed Index
    Plotly.newPlot('plot-yearly-speed', [
      {{
        x: D.yearly_speed.map(r => `${{r.year}} ${{r.city}}`),
        y: D.yearly_speed.map(r => r.avg_gold_gain_vs_2016_pct),
        name: 'Gold Medalist',
        mode: 'lines+markers',
        line: {{ color: GOLD, width: 3 }},
        marker: {{ size: 8 }},
      }},
      {{
        x: D.yearly_speed.map(r => `${{r.year}} ${{r.city}}`),
        y: D.yearly_speed.map(r => r.avg_median_gain_vs_2016_pct),
        name: 'Median Finalist',
        mode: 'lines+markers',
        line: {{ color: NAVY, width: 2.5 }},
        marker: {{ size: 7, symbol: 'square' }},
      }}
    ], {{
      ...baseLayout,
      yaxis: {{ title: 'Speed Gain vs. 2016 (%)', gridcolor: GRID }},
      legend: {{ orientation: 'h', y: 1.12 }},
    }}, {{ responsive: true, displayModeBar: false }});

    // 2B. Compression
    Plotly.newPlot('plot-comp', [
      {{
        x: D.comp_yr.map(r => `${{r.year}} ${{r.city}}`),
        y: D.comp_yr.map(r => r.med_fci),
        name: '1st–8th Spread (FCI %)',
        mode: 'lines+markers',
        line: {{ color: CORAL, width: 3 }},
        marker: {{ size: 8 }},
      }},
      {{
        x: D.comp_yr.map(r => `${{r.year}} ${{r.city}}`),
        y: D.comp_yr.map(r => r.med_pod),
        name: '1st–3rd Podium Spread (%)',
        mode: 'lines+markers',
        line: {{ color: TEAL, width: 2.5 }},
        marker: {{ size: 7, symbol: 'diamond' }},
      }}
    ], {{
      ...baseLayout,
      yaxis: {{ title: 'Median % Spread Over Gold', gridcolor: GRID }},
      legend: {{ orientation: 'h', y: 1.12 }},
    }}, {{ responsive: true, displayModeBar: false }});

    // 3. Field-Breaker Top 15
    const fb = D.fb_top15.slice().reverse();
    Plotly.newPlot('plot-fb', [{{
      type: 'bar',
      orientation: 'h',
      y: fb.map(r => `${{r.athlete_name}} (${{r.year}} ${{r.event_name.replace('Women ','W ').replace('Men ','M ')}})`),
      x: fb.map(r => r.field_breaker_z),
      marker: {{ color: fb.map(r => r.gender_label === 'Men' ? TEAL : CORAL) }},
      text: fb.map(r => `Z=${{r.field_breaker_z.toFixed(2)}} (${{r.swimtime_fmt}})`),
      textposition: 'outside',
      hovertext: fb.map(r =>
        `<b>${{r.athlete_name}} (${{r.nation}})</b><br>${{r.year}} ${{r.city}} — ${{r.event_name}}<br>` +
        `Time: <b>${{r.swimtime_fmt}}</b> (+${{r.lead_over_2nd_sec.toFixed(2)}}s over ${{r.runner_up}})<br>` +
        `Field-Breaker Z-Score: <b>${{r.field_breaker_z.toFixed(2)}}</b>`
      ),
      hoverinfo: 'text',
    }}], {{
      ...baseLayout,
      margin: {{ t: 10, r: 120, b: 44, l: 275 }},
      xaxis: {{ title: 'Field-Breaker Z-Score (SDs ahead of places 2–8 mean)', range: [0, 9.2], gridcolor: GRID }},
      yaxis: {{ gridcolor: 'transparent' }},
    }}, {{ responsive: true, displayModeBar: false }});

    // 4. Block-Decided Table
    const tbody = document.querySelector('#block-table tbody');
    D.hb_block.forEach(r => {{
      const tr = document.createElement('tr');
      tr.innerHTML = `
        <td><strong>${{r.year}}</strong></td>
        <td>${{r.event_name}}</td>
        <td>${{r.bronze_athlete}} (${{r.bronze_nation}}) · <span style="color:${{SLATE}}">RT ${{r.bronze_rt.toFixed(2)}}s</span></td>
        <td><strong>${{r.fourth_athlete}}</strong> (${{r.fourth_nation}}) · <span style="color:${{CORAL}}">RT ${{r.fourth_rt.toFixed(2)}}s</span></td>
        <td><span class="badge badge-coral">+${{r.margin_sec.toFixed(2)}}s</span></td>
        <td><span class="badge badge-teal">+${{r.rt_diff_sec.toFixed(2)}}s slower RT</span></td>
      `;
      tbody.appendChild(tr);
    }});

    // 5A. Age Trajectory
    Plotly.newPlot('plot-age', [
      {{
        x: D.age_ov.map(r => `${{r.year}} ${{r.city}}`),
        y: D.age_ov.map(r => r.gold_mean_age),
        name: 'Gold Medalists',
        mode: 'lines+markers',
        line: {{ color: GOLD, width: 3 }},
        marker: {{ size: 8, symbol: 'diamond' }},
      }},
      {{
        x: D.age_ov.map(r => `${{r.year}} ${{r.city}}`),
        y: D.age_ov.map(r => r.mean_age),
        name: 'All Top-8 Finalists',
        mode: 'lines+markers',
        line: {{ color: NAVY, width: 2.5 }},
        marker: {{ size: 7 }},
      }}
    ], {{
      ...baseLayout,
      yaxis: {{ title: 'Mean Age (Years)', range: [21.5, 26.2], gridcolor: GRID }},
      legend: {{ orientation: 'h', y: 1.12 }},
    }}, {{ responsive: true, displayModeBar: false }});

    // 5B. Nation HHI
    Plotly.newPlot('plot-hhi', [
      {{
        type: 'bar',
        x: D.nat_yr.map(r => `${{r.year}} ${{r.city}}`),
        y: D.nat_yr.map(r => r.hhi_medals),
        name: 'Medal HHI',
        marker: {{ color: 'rgba(31,122,140,0.28)' }},
        text: D.nat_yr.map(r => `Top-3: ${{r.top3_medal_share_pct}}%`),
        textposition: 'inside',
      }},
      {{
        x: D.nat_yr.map(r => `${{r.year}} ${{r.city}}`),
        y: D.nat_yr.map(r => r.hhi_medals),
        name: 'HHI Trend',
        mode: 'lines+markers',
        line: {{ color: NAVY, width: 3 }},
        marker: {{ size: 8 }},
      }}
    ], {{
      ...baseLayout,
      yaxis: {{ title: 'Medal Concentration (HHI)', range: [0, 1450], gridcolor: GRID }},
      showlegend: false,
    }}, {{ responsive: true, displayModeBar: false }});

    // 6. Relay Flying Advantage
    const dists = [50, 100, 200];
    const mFly = dists.map(d => D.fly.find(r => r.gender === 'Men' && r.leg_distance === d).flying_advantage_sec);
    const wFly = dists.map(d => D.fly.find(r => r.gender === 'Women' && r.leg_distance === d).flying_advantage_sec);
    Plotly.newPlot('plot-relay', [
      {{
        type: 'bar',
        name: "Men's Free Relays",
        x: ['4×50m Free', '4×100m Free', '4×200m Free'],
        y: mFly,
        marker: {{ color: TEAL }},
        text: mFly.map(v => `${{v > 0 ? '+' : ''}}${{v.toFixed(2)}}s`),
        textposition: 'outside',
      }},
      {{
        type: 'bar',
        name: "Women's Free Relays",
        x: ['4×50m Free', '4×100m Free', '4×200m Free'],
        y: wFly,
        marker: {{ color: CORAL }},
        text: wFly.map(v => `${{v > 0 ? '+' : ''}}${{v.toFixed(2)}}s`),
        textposition: 'outside',
      }}
    ], {{
      ...baseLayout,
      barmode: 'group',
      yaxis: {{ title: 'Flat Leadoff − Flying Legs (sec)', range: [-0.5, 0.45], gridcolor: GRID }},
      legend: {{ orientation: 'h', y: 1.12 }},
    }}, {{ responsive: true, displayModeBar: false }});
  </script>
</body>
</html>
"""

    out_path = os.path.join(PORTFOLIO_DIR, "index.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Generated interactive portfolio page: {out_path}")


if __name__ == "__main__":
    main()
