"""
Parse World Aquatics Short Course Swimming Championships LENEX files (2016-2026)
into clean CSV datasets for Individual Finals, Relay Finals, and Relay Legs.
"""

from __future__ import annotations

import os
import glob
import xml.etree.ElementTree as ET
from datetime import date, datetime
from typing import Dict, List, Optional, Tuple

import pandas as pd

WORKSPACE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(WORKSPACE, "data")
os.makedirs(DATA_DIR, exist_ok=True)

MEET_FILES = [
    (2016, "2016.lef", "Windsor"),
    (2018, "2018.xml", "Hangzhou"),
    (2021, "2021.lef", "Abu Dhabi"),
    (2022, "2022.lef", "Melbourne"),
    (2024, "2024.lef", "Budapest"),
    (2026, "2026.xml", "Beijing"),
]

STROKE_LABELS = {
    "FREE": "Freestyle",
    "BACK": "Backstroke",
    "BREAST": "Breaststroke",
    "FLY": "Butterfly",
    "MEDLEY": "IM",
}

GENDER_LABELS = {
    "M": "Men",
    "F": "Women",
    "X": "Mixed",
}


def parse_swimtime(st: Optional[str]) -> Optional[float]:
    if not st or st.strip() in ("", "NT", "DNS", "DSQ", "DNF"):
        return None
    s = st.strip()
    try:
        parts = s.split(":")
        if len(parts) == 3:
            h, m, sec = parts
            return int(h) * 3600 + int(m) * 60 + float(sec)
        elif len(parts) == 2:
            m, sec = parts
            return int(m) * 60 + float(sec)
        else:
            return float(s)
    except ValueError:
        return None


def parse_reactiontime(rt: Optional[str]) -> Optional[float]:
    if rt is None or rt.strip() == "":
        return None
    try:
        # LENEX stores reactiontime in signed hundredths of a second (e.g. "+64" -> 0.64, "-02" -> -0.02)
        val = int(rt.strip())
        return round(val / 100.0, 2)
    except ValueError:
        try:
            return float(rt.strip())
        except ValueError:
            return None


def parse_date(d: Optional[str]) -> Optional[date]:
    if not d:
        return None
    try:
        return datetime.strptime(d.strip()[:10], "%Y-%m-%d").date()
    except ValueError:
        return None


def distance_tier(dist: int) -> str:
    if dist <= 100:
        return "Sprint (50-100m)"
    elif dist == 200:
        return "Middle (200m)"
    else:
        return "Distance (400-1500m)"


def parse_meet(year: int, filename: str, city_label: str) -> Tuple[List[dict], List[dict], List[dict]]:
    filepath = os.path.join(WORKSPACE, filename)
    root = ET.parse(filepath).getroot()

    meet_el = root.find(".//MEET")
    meet_name = meet_el.attrib.get("name", f"WC {year}") if meet_el is not None else f"WC {year}"

    # Map eventid -> event metadata + session date
    events: Dict[str, dict] = {}
    session_dates: List[date] = []
    for sess in root.findall(".//SESSION"):
        s_date = parse_date(sess.attrib.get("date"))
        if s_date:
            session_dates.append(s_date)
        for ev in sess.findall(".//EVENT"):
            eid = ev.attrib.get("eventid")
            ss = ev.find("SWIMSTYLE")
            if not eid or ss is None:
                continue
            dist = int(ss.attrib.get("distance", "0"))
            rc = int(ss.attrib.get("relaycount", "1"))
            stroke = ss.attrib.get("stroke", "")
            gender = ev.attrib.get("gender", "")
            rnd = ev.attrib.get("round", "")
            events[eid] = {
                "eventid": eid,
                "round": rnd,
                "gender": gender,
                "gender_label": GENDER_LABELS.get(gender, gender),
                "distance": dist,
                "relaycount": rc,
                "stroke": stroke,
                "stroke_label": STROKE_LABELS.get(stroke, stroke),
                "session_date": s_date,
                "event_name": (
                    f"{GENDER_LABELS.get(gender, gender)} {dist}m {STROKE_LABELS.get(stroke, stroke)}"
                    if rc == 1
                    else f"{GENDER_LABELS.get(gender, gender)} {rc}x{dist}m {STROKE_LABELS.get(stroke, stroke)}"
                ),
            }

    default_meet_date = min(session_dates) if session_dates else date(year, 12, 10)

    # First pass: index all athletes by athleteid for relay lookups
    athlete_index: Dict[str, dict] = {}
    ind_rows: List[dict] = []
    relay_rows: List[dict] = []
    relay_leg_rows: List[dict] = []

    for club in root.findall(".//CLUB"):
        nation = club.attrib.get("nation", club.attrib.get("code", ""))
        club_name = club.attrib.get("name", "")

        # Individual athletes
        for ath in club.findall("./ATHLETES/ATHLETE"):
            aid = ath.attrib.get("athleteid", "")
            fname = ath.attrib.get("firstname", "").strip()
            lname = ath.attrib.get("lastname", "").strip()
            full_name = f"{fname} {lname}".strip()
            bdate = parse_date(ath.attrib.get("birthdate"))
            agender = ath.attrib.get("gender", "")

            athlete_index[aid] = {
                "athleteid": aid,
                "athlete_name": full_name,
                "firstname": fname,
                "lastname": lname,
                "birthdate": bdate.isoformat() if bdate else None,
                "gender": agender,
                "nation": nation,
            }

            for res in ath.findall("./RESULTS/RESULT"):
                eid = res.attrib.get("eventid")
                ev = events.get(eid)
                if not ev or ev["relaycount"] != 1:
                    continue
                if ev["round"] not in ("FIN", "FHT"):
                    continue

                place_raw = res.attrib.get("place")
                place = int(place_raw) if place_raw and place_raw.isdigit() else None
                status = res.attrib.get("status", "OK") or "OK"
                swimtime_str = res.attrib.get("swimtime")
                swimtime_sec = parse_swimtime(swimtime_str)
                rt_sec = parse_reactiontime(res.attrib.get("reactiontime"))
                pts_raw = res.attrib.get("points")
                points = int(pts_raw) if pts_raw and pts_raw.isdigit() else None
                lane_raw = res.attrib.get("lane")
                lane = int(lane_raw) if lane_raw and lane_raw.isdigit() else None

                race_date = ev["session_date"] or default_meet_date
                age_years = round((race_date - bdate).days / 365.2425, 3) if bdate else None

                # Extract splits (cumulative)
                splits_dict: Dict[int, float] = {}
                for sp in res.findall("./SPLITS/SPLIT"):
                    sd = sp.attrib.get("distance")
                    st = parse_swimtime(sp.attrib.get("swimtime"))
                    if sd and sd.isdigit() and st is not None:
                        splits_dict[int(sd)] = st

                # Key derived split metrics (50m first half / second half for >=100m)
                first_50 = splits_dict.get(50)
                half_dist = ev["distance"] // 2
                half_split = splits_dict.get(half_dist) if ev["distance"] >= 100 else None
                back_half = (
                    round(swimtime_sec - half_split, 2)
                    if (swimtime_sec is not None and half_split is not None)
                    else None
                )
                last_50 = (
                    round(swimtime_sec - splits_dict[ev["distance"] - 50], 2)
                    if (swimtime_sec is not None and (ev["distance"] - 50) in splits_dict)
                    else None
                )

                ind_rows.append(
                    {
                        "year": year,
                        "city": city_label,
                        "meet_name": meet_name,
                        "race_date": race_date.isoformat(),
                        "eventid": eid,
                        "round": ev["round"],
                        "event_name": ev["event_name"],
                        "gender": ev["gender"],
                        "gender_label": ev["gender_label"],
                        "distance": ev["distance"],
                        "distance_tier": distance_tier(ev["distance"]),
                        "stroke": ev["stroke"],
                        "stroke_label": ev["stroke_label"],
                        "athleteid": aid,
                        "athlete_name": full_name,
                        "nation": nation,
                        "birthdate": bdate.isoformat() if bdate else None,
                        "age_years": age_years,
                        "place": place,
                        "lane": lane,
                        "status": status,
                        "swimtime_str": swimtime_str,
                        "swimtime_sec": swimtime_sec,
                        "rt_sec": rt_sec,
                        "points": points,
                        "first_50_sec": first_50,
                        "half_split_sec": half_split,
                        "back_half_sec": back_half,
                        "last_50_sec": last_50,
                        "has_25m_splits": 25 in splits_dict,
                    }
                )

    # Second pass: Relays (after athlete_index is fully populated)
    for club in root.findall(".//CLUB"):
        nation = club.attrib.get("nation", club.attrib.get("code", ""))
        for rel in club.findall("./RELAYS/RELAY"):
            for res in rel.findall("./RESULTS/RESULT"):
                eid = res.attrib.get("eventid")
                ev = events.get(eid)
                if not ev or ev["relaycount"] != 4 or ev["round"] != "FIN":
                    continue

                place_raw = res.attrib.get("place")
                place = int(place_raw) if place_raw and place_raw.isdigit() else None
                status = res.attrib.get("status", "OK") or "OK"
                swimtime_str = res.attrib.get("swimtime")
                swimtime_sec = parse_swimtime(swimtime_str)
                pts_raw = res.attrib.get("points")
                points = int(pts_raw) if pts_raw and pts_raw.isdigit() else None
                lane_raw = res.attrib.get("lane")
                lane = int(lane_raw) if lane_raw and lane_raw.isdigit() else None
                race_date = ev["session_date"] or default_meet_date

                # Cumulative splits
                splits_dict: Dict[int, float] = {}
                for sp in res.findall("./SPLITS/SPLIT"):
                    sd = sp.attrib.get("distance")
                    st = parse_swimtime(sp.attrib.get("swimtime"))
                    if sd and sd.isdigit() and st is not None:
                        splits_dict[int(sd)] = st

                leg_dist = ev["distance"]  # e.g., 50, 100, 200
                relay_rows.append(
                    {
                        "year": year,
                        "city": city_label,
                        "race_date": race_date.isoformat(),
                        "eventid": eid,
                        "event_name": ev["event_name"],
                        "gender": ev["gender"],
                        "gender_label": ev["gender_label"],
                        "leg_distance": leg_dist,
                        "total_distance": leg_dist * 4,
                        "stroke": ev["stroke"],
                        "stroke_label": ev["stroke_label"],
                        "nation": nation,
                        "place": place,
                        "lane": lane,
                        "status": status,
                        "swimtime_str": swimtime_str,
                        "swimtime_sec": swimtime_sec,
                        "points": points,
                    }
                )

                # Relay legs
                medley_strokes = ["BACK", "BREAST", "FLY", "FREE"]
                for rpos in res.findall("./RELAYPOSITIONS/RELAYPOSITION"):
                    leg_num_raw = rpos.attrib.get("number")
                    if not leg_num_raw or not leg_num_raw.isdigit():
                        continue
                    leg_num = int(leg_num_raw)
                    aid = rpos.attrib.get("athleteid", "")
                    rt_sec = parse_reactiontime(rpos.attrib.get("reactiontime"))
                    ath_info = athlete_index.get(aid, {})

                    cum_end = splits_dict.get(leg_num * leg_dist)
                    if leg_num == 4 and cum_end is None:
                        cum_end = swimtime_sec
                    cum_start = 0.0 if leg_num == 1 else splits_dict.get((leg_num - 1) * leg_dist)
                    leg_split_sec = (
                        round(cum_end - cum_start, 2)
                        if (cum_end is not None and cum_start is not None)
                        else None
                    )

                    leg_stroke = (
                        medley_strokes[leg_num - 1]
                        if ev["stroke"] == "MEDLEY" and 1 <= leg_num <= 4
                        else ev["stroke"]
                    )

                    relay_leg_rows.append(
                        {
                            "year": year,
                            "city": city_label,
                            "event_name": ev["event_name"],
                            "relay_gender": ev["gender"],
                            "relay_stroke": ev["stroke"],
                            "leg_distance": leg_dist,
                            "leg_num": leg_num,
                            "leg_stroke": leg_stroke,
                            "is_flying_start": leg_num > 1,
                            "is_anchor": leg_num == 4,
                            "nation": nation,
                            "team_place": place,
                            "team_status": status,
                            "athleteid": aid,
                            "athlete_name": ath_info.get("athlete_name", ""),
                            "athlete_gender": ath_info.get("gender", ev["gender"]),
                            "rt_sec": rt_sec,
                            "leg_split_sec": leg_split_sec,
                        }
                    )

    return ind_rows, relay_rows, relay_leg_rows


def main() -> None:
    all_ind: List[dict] = []
    all_rel: List[dict] = []
    all_legs: List[dict] = []

    for year, fname, city in MEET_FILES:
        ind, rel, legs = parse_meet(year, fname, city)
        all_ind.extend(ind)
        all_rel.extend(rel)
        all_legs.extend(legs)
        print(f"Parsed {year} {city}: {len(ind)} ind rows, {len(rel)} relay rows, {len(legs)} relay legs")

    df_ind = pd.DataFrame(all_ind)

    # For FHT (800m/1500m timed finals in 2022-2026), keep Top 8 ranked finishers to match 8-lane finals
    # Keep all FIN rows (including DSQ in finals for completeness), and for FHT keep place <= 8
    mask_keep = (df_ind["round"] == "FIN") | (
        (df_ind["round"] == "FHT") & (df_ind["place"].notna()) & (df_ind["place"] <= 8)
    )
    df_ind = df_ind[mask_keep].copy()
    df_ind.sort_values(["year", "event_name", "place", "swimtime_sec"], inplace=True)

    # Flag the matched 34-event panel present in all 6 championships (2016-2026)
    event_year_counts = df_ind.groupby("event_name")["year"].nunique()
    panel_events = set(event_year_counts[event_year_counts == 6].index)
    df_ind["in_6meet_panel"] = df_ind["event_name"].isin(panel_events)

    df_rel = pd.DataFrame(all_rel)
    df_rel.sort_values(["year", "event_name", "place"], inplace=True)

    df_legs = pd.DataFrame(all_legs)
    df_legs.sort_values(["year", "event_name", "team_place", "leg_num"], inplace=True)

    df_ind.to_csv(os.path.join(DATA_DIR, "individual_finals.csv"), index=False)
    df_rel.to_csv(os.path.join(DATA_DIR, "relay_finals.csv"), index=False)
    df_legs.to_csv(os.path.join(DATA_DIR, "relay_legs.csv"), index=False)

    print("\n=== SUMMARY ===")
    print(f"Individual finals rows saved: {len(df_ind)}")
    print(f"Unique individual events: {df_ind['event_name'].nunique()} (6-meet panel: {len(panel_events)})")
    print("Individual events per year:")
    print(df_ind.groupby("year")["event_name"].nunique().to_dict())
    print("OK finishes per year:")
    print(df_ind[df_ind["status"] == "OK"].groupby("year").size().to_dict())
    print(f"Relay finals rows saved: {len(df_rel)} | Relay legs saved: {len(df_legs)}")
    print("Relay events per year:")
    print(df_rel.groupby("year")["event_name"].nunique().to_dict())


if __name__ == "__main__":
    main()
