"""
Compute all Era Evolution & Dominance metrics + Bonus Relay Exchange & Anchor Speed
across World Aquatics Short Course Championships Finals (2016-2026).
"""

from __future__ import annotations

import json
import os
from typing import Dict, List

import numpy as np
import pandas as pd

WORKSPACE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(WORKSPACE, "data")
OUT_DIR = os.path.join(WORKSPACE, "outputs", "metrics")
os.makedirs(OUT_DIR, exist_ok=True)


def fmt_time(sec: float) -> str:
    if pd.isna(sec):
        return ""
    if sec >= 60:
        m = int(sec // 60)
        rem = sec - m * 60
        return f"{m}:{rem:05.2f}"
    return f"{sec:.2f}"


def main() -> None:
    df = pd.read_csv(os.path.join(DATA_DIR, "individual_finals.csv"))
    rel = pd.read_csv(os.path.join(DATA_DIR, "relay_finals.csv"))
    legs = pd.read_csv(os.path.join(DATA_DIR, "relay_legs.csv"))

    # Standardize clean OK finishes and Top-8 cohort (apples-to-apples across 8-lane 2016-2024 and 10-lane 2026)
    ok = df[(df["status"] == "OK") & (df["swimtime_sec"].notna()) & (df["place"].notna())].copy()
    ok["place"] = ok["place"].astype(int)
    top8 = ok[ok["place"] <= 8].copy()
    panel = top8[top8["in_6meet_panel"] == True].copy()

    # Check Beijing 2026 10-lane outside-lane (Lane 0 / Lane 9) performance
    lane09_2026 = ok[(ok["year"] == 2026) & (ok["lane"].isin([0, 9]))]
    lane09_medals = lane09_2026[lane09_2026["place"] <= 3]

    # =========================================================================
    # METRIC 1: SPEED INFLATION (2016 -> 2026) & "TIME-TRAVEL" TEST
    # =========================================================================
    # For each of the 34 matched events, compare 2016 vs 2026 Gold time and Top-8 median time
    speed_rows = []
    for ev, g in panel.groupby("event_name"):
        g16 = g[g["year"] == 2016].sort_values("swimtime_sec")
        g26 = g[g["year"] == 2026].sort_values("swimtime_sec")
        if g16.empty or g26.empty:
            continue
        t16_gold = g16.iloc[0]["swimtime_sec"]
        t26_gold = g26.iloc[0]["swimtime_sec"]
        t16_med = g16["swimtime_sec"].median()
        t26_med = g26["swimtime_sec"].median()
        t16_8th = g16.iloc[-1]["swimtime_sec"]
        t26_8th = g26.iloc[-1]["swimtime_sec"]

        # Time-travel: where would 2016 Gold finish in the 2026 Top-8 final?
        # Count how many 2026 finalists were strictly faster than 2016 Gold
        faster_26 = int((g26["swimtime_sec"] < t16_gold).sum())
        tt_place = faster_26 + 1  # 1 = still wins gold, 4 = misses podium, 9 = outside top 8!

        speed_rows.append(
            {
                "event_name": ev,
                "gender_label": g16.iloc[0]["gender_label"],
                "distance": int(g16.iloc[0]["distance"]),
                "distance_tier": g16.iloc[0]["distance_tier"],
                "stroke_label": g16.iloc[0]["stroke_label"],
                "winner_2016": g16.iloc[0]["athlete_name"],
                "nation_2016": g16.iloc[0]["nation"],
                "t16_gold": t16_gold,
                "winner_2026": g26.iloc[0]["athlete_name"],
                "nation_2026": g26.iloc[0]["nation"],
                "t26_gold": t26_gold,
                "gold_gain_pct": round((t16_gold - t26_gold) / t16_gold * 100, 3),
                "median_gain_pct": round((t16_med - t26_med) / t16_med * 100, 3),
                "eighth_gain_pct": round((t16_8th - t26_8th) / t16_8th * 100, 3),
                "t16_gold_place_in_2026": tt_place,
                "still_wins_gold": tt_place == 1,
                "still_medals": tt_place <= 3,
                "misses_podium": tt_place >= 4,
                "outside_top8": tt_place >= 9,
            }
        )
    df_speed = pd.DataFrame(speed_rows).sort_values("gold_gain_pct", ascending=False)
    df_speed.to_csv(os.path.join(OUT_DIR, "metric1_speed_inflation.csv"), index=False)

    # Also compute year-by-year indexed speed vs 2016 baseline across the 34-event panel
    base16 = panel[panel["year"] == 2016].groupby("event_name")["swimtime_sec"].agg(
        base_gold="min", base_med="median"
    )
    panel_idx = panel.merge(base16, on="event_name")
    yearly_speed_rows = []
    for yr, g in panel_idx.groupby("year"):
        ev_golds = g.groupby("event_name").agg(
            gold=("swimtime_sec", "min"),
            med=("swimtime_sec", "median"),
            base_gold=("base_gold", "first"),
            base_med=("base_med", "first"),
            mean_pts=("points", "mean"),
            gold_pts=("points", "max"),
        )
        gold_gain = ((ev_golds["base_gold"] - ev_golds["gold"]) / ev_golds["base_gold"] * 100).mean()
        med_gain = ((ev_golds["base_med"] - ev_golds["med"]) / ev_golds["base_med"] * 100).mean()
        yearly_speed_rows.append(
            {
                "year": int(yr),
                "city": g.iloc[0]["city"],
                "avg_gold_gain_vs_2016_pct": round(gold_gain, 3),
                "avg_median_gain_vs_2016_pct": round(med_gain, 3),
                "avg_finalist_points": round(g["points"].mean(), 1),
                "avg_gold_points": round(ev_golds["gold_pts"].mean(), 1),
            }
        )
    df_yearly_speed = pd.DataFrame(yearly_speed_rows)
    df_yearly_speed.to_csv(os.path.join(OUT_DIR, "metric1_yearly_speed_index.csv"), index=False)

    # =========================================================================
    # METRIC 2: FINALS COMPRESSION INDEX (FCI) & PODIUM SPREAD
    # =========================================================================
    comp_rows = []
    for (yr, ev), g in top8.groupby(["year", "event_name"]):
        gs = g.sort_values("swimtime_sec")
        if len(gs) < 6:
            continue
        t1 = gs.iloc[0]["swimtime_sec"]
        t3 = gs.iloc[2]["swimtime_sec"] if len(gs) >= 3 else np.nan
        t_last = gs.iloc[-1]["swimtime_sec"]  # 8th place (or 7th if 1 DSQ)
        fci_pct = (t_last - t1) / t1 * 100.0
        podium_pct = (t3 - t1) / t1 * 100.0
        comp_rows.append(
            {
                "year": int(yr),
                "city": gs.iloc[0]["city"],
                "event_name": ev,
                "gender_label": gs.iloc[0]["gender_label"],
                "distance": int(gs.iloc[0]["distance"]),
                "distance_tier": gs.iloc[0]["distance_tier"],
                "stroke_label": gs.iloc[0]["stroke_label"],
                "n_finishers_top8": len(gs),
                "t1": t1,
                "t3": t3,
                "t8": t_last,
                "spread_1_8_sec": round(t_last - t1, 2),
                "fci_pct": round(fci_pct, 3),
                "podium_spread_pct": round(podium_pct, 3),
                "in_6meet_panel": bool(gs.iloc[0]["in_6meet_panel"]),
            }
        )
    df_comp = pd.DataFrame(comp_rows)
    df_comp.to_csv(os.path.join(OUT_DIR, "metric2_finals_compression.csv"), index=False)

    # =========================================================================
    # METRIC 3: HEARTBREAK INDEX (3rd vs 4th) & BLOCK-DECIDED MEDALS
    # =========================================================================
    hb_rows = []
    for (yr, ev), g in top8.groupby(["year", "event_name"]):
        gs = g.sort_values(["place", "swimtime_sec"])
        p3 = gs[gs["place"] == 3]
        p4 = gs[gs["place"] == 4]
        # Note: if there was a tie for 3rd, there is no place==4 (next is 5th)
        if p3.empty or p4.empty:
            continue
        r3 = p3.iloc[-1]
        r4 = p4.iloc[0]
        margin_sec = round(r4["swimtime_sec"] - r3["swimtime_sec"], 2)
        t1 = gs.iloc[0]["swimtime_sec"]
        margin_pct = round(margin_sec / t1 * 100.0, 4)

        rt3 = r3["rt_sec"]
        rt4 = r4["rt_sec"]
        rt_diff = round(rt4 - rt3, 2) if (pd.notna(rt3) and pd.notna(rt4)) else np.nan
        # Block-decided: 4th place finished behind 3rd by <= their slower reaction time!
        block_decided = bool(pd.notna(rt_diff) and margin_sec > 0 and rt_diff >= margin_sec)

        hb_rows.append(
            {
                "year": int(yr),
                "city": r3["city"],
                "event_name": ev,
                "gender_label": r3["gender_label"],
                "distance": int(r3["distance"]),
                "distance_tier": r3["distance_tier"],
                "stroke_label": r3["stroke_label"],
                "bronze_athlete": r3["athlete_name"],
                "bronze_nation": r3["nation"],
                "bronze_time": r3["swimtime_sec"],
                "bronze_rt": rt3,
                "fourth_athlete": r4["athlete_name"],
                "fourth_nation": r4["nation"],
                "fourth_time": r4["swimtime_sec"],
                "fourth_rt": rt4,
                "margin_sec": margin_sec,
                "margin_pct": margin_pct,
                "rt_diff_sec": rt_diff,
                "block_decided": block_decided,
            }
        )
    df_hb = pd.DataFrame(hb_rows).sort_values("margin_sec")
    df_hb.to_csv(os.path.join(OUT_DIR, "metric3_heartbreak_index.csv"), index=False)

    # =========================================================================
    # METRIC 4: FIELD-BREAKER Z-SCORE (GENERATIONAL OUTLIERS)
    # =========================================================================
    fb_rows = []
    for (yr, ev), g in top8.groupby(["year", "event_name"]):
        gs = g.sort_values("swimtime_sec")
        if len(gs) < 6:
            continue
        winner = gs.iloc[0]
        rest = gs.iloc[1:]  # places 2..8
        t1 = winner["swimtime_sec"]
        t2 = gs.iloc[1]["swimtime_sec"]
        rest_mean = rest["swimtime_sec"].mean()
        rest_std = rest["swimtime_sec"].std(ddof=1)
        if rest_std == 0 or pd.isna(rest_std):
            continue
        z_fb = (rest_mean - t1) / rest_std
        lead_sec = round(t2 - t1, 2)
        lead_pct = round((t2 - t1) / t1 * 100.0, 3)

        fb_rows.append(
            {
                "year": int(yr),
                "city": winner["city"],
                "event_name": ev,
                "gender_label": winner["gender_label"],
                "distance": int(winner["distance"]),
                "stroke_label": winner["stroke_label"],
                "athlete_name": winner["athlete_name"],
                "nation": winner["nation"],
                "swimtime_sec": t1,
                "swimtime_fmt": fmt_time(t1),
                "points": winner["points"],
                "runner_up": gs.iloc[1]["athlete_name"],
                "runner_up_time": t2,
                "lead_over_2nd_sec": lead_sec,
                "lead_over_2nd_pct": lead_pct,
                "rest_mean_sec": round(rest_mean, 2),
                "rest_std_sec": round(rest_std, 3),
                "field_breaker_z": round(z_fb, 3),
            }
        )
    df_fb = pd.DataFrame(fb_rows).sort_values("field_breaker_z", ascending=False)
    df_fb.to_csv(os.path.join(OUT_DIR, "metric4_field_breaker_zscore.csv"), index=False)

    # =========================================================================
    # METRIC 5: PEAK-AGE CURVES & LONGEVITY SHIFT
    # =========================================================================
    age_df = top8[top8["age_years"].notna()].copy()
    age_yearly = (
        age_df.groupby(["year", "city", "gender_label"])
        .agg(
            n_finalists=("age_years", "size"),
            mean_age=("age_years", "mean"),
            median_age=("age_years", "median"),
            pct_under_20=("age_years", lambda s: (s < 20).mean() * 100),
            pct_25_plus=("age_years", lambda s: (s >= 25).mean() * 100),
            pct_28_plus=("age_years", lambda s: (s >= 28).mean() * 100),
        )
        .reset_index()
    )
    age_yearly.to_csv(os.path.join(OUT_DIR, "metric5_age_yearly_gender.csv"), index=False)

    age_overall = (
        age_df.groupby(["year", "city"])
        .agg(
            n_finalists=("age_years", "size"),
            mean_age=("age_years", "mean"),
            median_age=("age_years", "median"),
            gold_mean_age=("age_years", lambda s: s[age_df.loc[s.index, "place"] == 1].mean()),
            pct_under_20=("age_years", lambda s: (s < 20).mean() * 100),
            pct_25_plus=("age_years", lambda s: (s >= 25).mean() * 100),
        )
        .reset_index()
    )
    age_overall.to_csv(os.path.join(OUT_DIR, "metric5_age_overall.csv"), index=False)

    age_by_tier = (
        age_df.groupby(["distance_tier", "gender_label"])
        .agg(
            n=("age_years", "size"),
            mean_age=("age_years", "mean"),
            median_age=("age_years", "median"),
            gold_mean_age=("age_years", lambda s: s[age_df.loc[s.index, "place"] == 1].mean()),
        )
        .reset_index()
    )
    age_by_tier.to_csv(os.path.join(OUT_DIR, "metric5_age_by_tier.csv"), index=False)

    # =========================================================================
    # METRIC 6: GLOBAL DECENTRALIZATION (NATION HHI & PODIUM BREADTH)
    # =========================================================================
    # Standardize neutral athlete codes for transparent reporting while keeping raw nation too
    # Note: NAB (2024 Budapest), NAA (2026 Beijing?), RSF (2021), RUS (2016/2018)
    medals = top8[top8["place"] <= 3].copy()
    nat_yearly_rows = []
    for yr, g_all in top8.groupby("year"):
        g_med = medals[medals["year"] == yr]
        g_gold = top8[(top8["year"] == yr) & (top8["place"] == 1)]

        # Medal shares & HHI
        m_counts = g_med["nation"].value_counts()
        m_shares = m_counts / m_counts.sum()
        hhi_medals = float((m_shares ** 2).sum() * 10000)

        # Finalist shares & HHI
        f_counts = g_all["nation"].value_counts()
        f_shares = f_counts / f_counts.sum()
        hhi_finalists = float((f_shares ** 2).sum() * 10000)

        top3_medal_share = float(m_shares.iloc[:3].sum() * 100)
        top1_nation = m_counts.index[0]
        top1_medals = int(m_counts.iloc[0])

        nat_yearly_rows.append(
            {
                "year": int(yr),
                "city": g_all.iloc[0]["city"],
                "unique_finalist_nations": int(f_counts.size),
                "unique_medalist_nations": int(m_counts.size),
                "unique_gold_nations": int(g_gold["nation"].nunique()),
                "hhi_medals": round(hhi_medals, 1),
                "hhi_finalists": round(hhi_finalists, 1),
                "top3_medal_share_pct": round(top3_medal_share, 1),
                "top_nation": top1_nation,
                "top_nation_medals": top1_medals,
                "total_medals": int(m_counts.sum()),
            }
        )
    df_nat_yearly = pd.DataFrame(nat_yearly_rows)
    df_nat_yearly.to_csv(os.path.join(OUT_DIR, "metric6_nation_decentralization.csv"), index=False)

    # Nation medal matrix across years (top 12 nations overall)
    nat_med_piv = (
        medals.pivot_table(index="nation", columns="year", values="place", aggfunc="count", fill_value=0)
    )
    nat_med_piv["Total"] = nat_med_piv.sum(axis=1)
    nat_med_piv = nat_med_piv.sort_values("Total", ascending=False)
    nat_med_piv.to_csv(os.path.join(OUT_DIR, "metric6_nation_medal_matrix.csv"))

    # =========================================================================
    # METRIC 7 (BONUS): RELAY FLYING-START ADVANTAGE & EXCHANGE RISK
    # =========================================================================
    rel_ok = rel[(rel["status"] == "OK") & (rel["swimtime_sec"].notna())].copy()
    legs_ok = legs[(legs["team_status"] == "OK") & (legs["leg_split_sec"].notna())].copy()

    # Flying-start advantage: compare leg 1 (flat) vs legs 2-4 (flying) in same relay event & year
    # Restrict to single-gender Freestyle relays (4x50, 4x100, 4x200) where all 4 legs swim the same stroke & gender!
    free_legs = legs_ok[
        (legs_ok["relay_stroke"] == "FREE") & (legs_ok["relay_gender"].isin(["M", "F"]))
    ].copy()

    fly_rows = []
    for (g_lbl, dist), grp in free_legs.groupby(["relay_gender", "leg_distance"]):
        flat = grp[grp["leg_num"] == 1]["leg_split_sec"]
        flying = grp[grp["leg_num"] > 1]["leg_split_sec"]
        anchor = grp[grp["leg_num"] == 4]["leg_split_sec"]
        fly_rows.append(
            {
                "gender": "Men" if g_lbl == "M" else "Women",
                "leg_distance": int(dist),
                "n_flat": int(len(flat)),
                "n_flying": int(len(flying)),
                "mean_flat_sec": round(flat.mean(), 3),
                "mean_flying_sec": round(flying.mean(), 3),
                "mean_anchor_sec": round(anchor.mean(), 3),
                "flying_advantage_sec": round(flat.mean() - flying.mean(), 3),
                "anchor_advantage_sec": round(flat.mean() - anchor.mean(), 3),
            }
        )
    df_fly = pd.DataFrame(fly_rows)
    df_fly.to_csv(os.path.join(OUT_DIR, "metric7_relay_flying_advantage.csv"), index=False)

    # Relay exchange reaction times (legs 2-4, all OK relays)
    exch = legs_ok[(legs_ok["is_flying_start"] == True) & (legs_ok["rt_sec"].notna())].copy()
    exch_yearly = (
        exch.groupby(["year", "city"])
        .agg(
            n_exchanges=("rt_sec", "size"),
            mean_rt=("rt_sec", "mean"),
            median_rt=("rt_sec", "median"),
            pct_gambler_under_010=("rt_sec", lambda s: (s < 0.10).mean() * 100),
            pct_negative_legal=("rt_sec", lambda s: (s < 0.00).mean() * 100),
            min_rt=("rt_sec", "min"),
        )
        .reset_index()
    )
    exch_yearly.to_csv(os.path.join(OUT_DIR, "metric7_relay_exchange_rt_yearly.csv"), index=False)

    # Relay DSQ count by year
    rel_dsq = rel[rel["status"] == "DSQ"].groupby("year").size().to_dict()

    # Fastest Men's & Women's 50m & 100m Freestyle flying splits in finals (2016-2026)
    fastest_splits = {}
    for g_code, g_name in [("M", "Men"), ("F", "Women")]:
        for dist in [50, 100]:
            sub = legs_ok[
                (legs_ok["leg_stroke"] == "FREE")
                & (legs_ok["athlete_gender"] == g_code)
                & (legs_ok["leg_distance"] == dist)
                & (legs_ok["is_flying_start"] == True)
            ].sort_values("leg_split_sec")
            if not sub.empty:
                top3 = sub.head(3)[
                    ["year", "city", "athlete_name", "nation", "event_name", "leg_num", "leg_split_sec", "rt_sec"]
                ].to_dict(orient="records")
                fastest_splits[f"{g_name}_{dist}m_Free_Flying"] = top3

    # =========================================================================
    # SAVE MASTER SUMMARY JSON FOR HTML PORTFOLIO & AUDITING
    # =========================================================================
    summary = {
        "dataset": {
            "total_individual_rows": int(len(df)),
            "total_ok_top8_finishes": int(len(top8)),
            "total_individual_finals": int(top8.groupby(["year", "event_name"]).ngroups),
            "panel_events_count": 34,
            "total_relay_finals": int(rel.groupby(["year", "event_name"]).ngroups),
            "total_relay_legs": int(len(legs)),
            "beijing_2026_lane09_starts": int(len(lane09_2026)),
            "beijing_2026_lane09_medals": int(len(lane09_medals)),
            "beijing_2026_lane09_medalists": lane09_medals[
                ["event_name", "athlete_name", "nation", "lane", "place", "swimtime_str"]
            ].to_dict(orient="records"),
        },
        "metric1_speed": {
            "avg_gold_gain_pct_2016_2026": round(float(df_speed["gold_gain_pct"].mean()), 3),
            "avg_median_gain_pct_2016_2026": round(float(df_speed["median_gain_pct"].mean()), 3),
            "events_faster_gold_2026": int((df_speed["gold_gain_pct"] > 0).sum()),
            "total_panel_events": int(len(df_speed)),
            "gold_2016_still_wins_2026": int(df_speed["still_wins_gold"].sum()),
            "gold_2016_still_medals_2026": int(df_speed["still_medals"].sum()),
            "gold_2016_misses_podium_2026": int(df_speed["misses_podium"].sum()),
            "gold_2016_outside_top8_2026": int(df_speed["outside_top8"].sum()),
            "biggest_gains": df_speed.head(5).to_dict(orient="records"),
            "yearly_index": yearly_speed_rows,
        },
        "metric2_compression": {
            "yearly_median_fci": df_comp.groupby("year")["fci_pct"].median().round(3).to_dict(),
            "yearly_mean_fci": df_comp.groupby("year")["fci_pct"].mean().round(3).to_dict(),
            "yearly_median_podium_spread": df_comp.groupby("year")["podium_spread_pct"].median().round(3).to_dict(),
            "tightest_finals": df_comp.sort_values("fci_pct").head(5).to_dict(orient="records"),
            "widest_finals": df_comp.sort_values("fci_pct", ascending=False).head(5).to_dict(orient="records"),
        },
        "metric3_heartbreak": {
            "total_finals_evaluated": int(len(df_hb)),
            "median_margin_sec": round(float(df_hb["margin_sec"].median()), 3),
            "under_010_sec_count": int((df_hb["margin_sec"] <= 0.10).sum()),
            "under_010_sec_pct": round(float((df_hb["margin_sec"] <= 0.10).mean() * 100), 1),
            "exact_001_sec_count": int((df_hb["margin_sec"] == 0.01).sum()),
            "block_decided_count": int(df_hb["block_decided"].sum()),
            "block_decided_pct": round(float(df_hb["block_decided"].mean() * 100), 1),
            "block_decided_50m_pct": round(
                float(df_hb[df_hb["distance"] == 50]["block_decided"].mean() * 100), 1
            ),
            "closest_heartbreaks": df_hb.head(8).to_dict(orient="records"),
        },
        "metric4_field_breakers": {
            "top10": df_fb.head(10).to_dict(orient="records"),
        },
        "metric5_age": {
            "overall_yearly": age_overall.round(2).to_dict(orient="records"),
            "by_tier": age_by_tier.round(2).to_dict(orient="records"),
        },
        "metric6_nations": {
            "yearly": nat_yearly_rows,
            "top10_nations_total_medals": nat_med_piv["Total"].head(10).to_dict(),
        },
        "metric7_relays": {
            "flying_advantage": fly_rows,
            "exchange_rt_yearly": exch_yearly.round(3).to_dict(orient="records"),
            "relay_dsq_by_year": rel_dsq,
            "fastest_flying_splits": fastest_splits,
        },
    }

    with open(os.path.join(OUT_DIR, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    # Print key findings to stdout for immediate review
    print("=== KEY FINDINGS SUMMARY ===")
    print(f"Dataset: {summary['dataset']['total_individual_finals']} individual finals, {summary['dataset']['total_ok_top8_finishes']} Top-8 finishes, {summary['dataset']['total_relay_finals']} relay finals")
    print(f"Beijing 2026 Lanes 0 & 9: {summary['dataset']['beijing_2026_lane09_starts']} starts, {summary['dataset']['beijing_2026_lane09_medals']} medals!")
    for m in summary["dataset"]["beijing_2026_lane09_medalists"]:
        print(f"   Lane {m['lane']} medalist: {m['athlete_name']} ({m['nation']}) - {m['event_name']} Place {m['place']} ({m['swimtime_str']})")

    print("\n1) SPEED INFLATION (34-event matched panel, 2016 -> 2026):")
    print(f"   Avg Gold Speed Gain: +{summary['metric1_speed']['avg_gold_gain_pct_2016_2026']}% | Avg Median Finalist Gain: +{summary['metric1_speed']['avg_median_gain_pct_2016_2026']}%")
    print(f"   Events where 2026 Gold beat 2016 Gold: {summary['metric1_speed']['events_faster_gold_2026']}/34")
    print(f"   TIME-TRAVEL TEST (2016 Gold placed in 2026 Final):")
    print(f"     Still wins Gold: {summary['metric1_speed']['gold_2016_still_wins_2026']}/34")
    print(f"     Still Medals (1-3): {summary['metric1_speed']['gold_2016_still_medals_2026']}/34")
    print(f"     Misses Podium (4+): {summary['metric1_speed']['gold_2016_misses_podium_2026']}/34")
    print(f"     Outside Top 8 (9th+): {summary['metric1_speed']['gold_2016_outside_top8_2026']}/34")
    print("   Top 5 biggest Gold speed gains:")
    for r in summary["metric1_speed"]["biggest_gains"]:
        print(f"     {r['event_name']}: +{r['gold_gain_pct']}% ({r['winner_2016']} {fmt_time(r['t16_gold'])} -> {r['winner_2026']} {fmt_time(r['t26_gold'])}, 2016 Gold finishes #{r['t16_gold_place_in_2026']} in 2026)")

    print("\n2) FINALS COMPRESSION (1st-to-8th % spread):")
    print("   Yearly Median FCI (%):", summary["metric2_compression"]["yearly_median_fci"])
    print("   Yearly Median Podium Spread (%):", summary["metric2_compression"]["yearly_median_podium_spread"])

    print("\n3) HEARTBREAK INDEX (3rd vs 4th):")
    print(f"   Evaluated finals: {summary['metric3_heartbreak']['total_finals_evaluated']} | Median margin: {summary['metric3_heartbreak']['median_margin_sec']}s")
    print(f"   <=0.10s margins: {summary['metric3_heartbreak']['under_010_sec_count']} ({summary['metric3_heartbreak']['under_010_sec_pct']}%) | Exact 0.01s margins: {summary['metric3_heartbreak']['exact_001_sec_count']}")
    print(f"   BLOCK-DECIDED HEARTBREAKS: {summary['metric3_heartbreak']['block_decided_count']} ({summary['metric3_heartbreak']['block_decided_pct']}%) | In 50m sprints: {summary['metric3_heartbreak']['block_decided_50m_pct']}%")

    print("\n4) TOP 10 FIELD-BREAKER Z-SCORES (2016-2026):")
    for i, r in enumerate(summary["metric4_field_breakers"]["top10"], 1):
        print(f"   #{i} {r['year']} {r['event_name']}: {r['athlete_name']} ({r['nation']}) {r['swimtime_fmt']} | Z={r['field_breaker_z']} | +{r['lead_over_2nd_sec']}s ({r['lead_over_2nd_pct']}%) over {r['runner_up']}")

    print("\n5) PEAK-AGE SHIFT (Overall Finalists):")
    for r in summary["metric5_age"]["overall_yearly"]:
        print(f"   {r['year']} {r['city']}: mean={r['mean_age']}y, median={r['median_age']}y, gold_mean={r['gold_mean_age']}y, <20={r['pct_under_20']}%, 25+={r['pct_25_plus']}%")

    print("\n6) GLOBAL DECENTRALIZATION (Nation HHI & Breadth):")
    for r in summary["metric6_nations"]["yearly"]:
        print(f"   {r['year']} {r['city']}: HHI_medals={r['hhi_medals']}, Medalist Nations={r['unique_medalist_nations']}, Finalist Nations={r['unique_finalist_nations']}, Top-3 Share={r['top3_medal_share_pct']}%, #1={r['top_nation']} ({r['top_nation_medals']})")

    print("\n7) BONUS RELAY FLYING-START ADVANTAGE:")
    for r in summary["metric7_relays"]["flying_advantage"]:
        print(f"   {r['gender']} {r['leg_distance']}m Free: Flat={r['mean_flat_sec']}s vs Flying={r['mean_flying_sec']}s (Gain={r['flying_advantage_sec']}s, Anchor Gain={r['anchor_advantage_sec']}s)")
    print("   Exchange RT yearly (legs 2-4):")
    for r in summary["metric7_relays"]["exchange_rt_yearly"]:
        print(f"     {r['year']}: mean={r['mean_rt']}s, <0.10s gamblers={r['pct_gambler_under_010']}%, min={r['min_rt']}s")


if __name__ == "__main__":
    main()
