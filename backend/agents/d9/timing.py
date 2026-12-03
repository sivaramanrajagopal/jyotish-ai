"""Dasha windows that light partnership houses, from age 18. Jupiter–Saturn double transit."""

from __future__ import annotations

import datetime

from agents.bhavat_bhavam.core import whole_sign_house
from agents.d7.timing import _age_years, _nth
from agents.house_connections.core import houses_owned_by
from agents.natal_agent import SIGNS
from agents.transit_score_agent import _planet_aspects, score_all_houses
from dasha_core import generate_bhuktis, generate_dashas
from time_utils import today_ist

AGE_FROM = 18.0

ABOUT = {
    "Partnership (7th)": "partnership",
    "D9 lagna (inner dharma)": "the inner union",
    "Karaka Venus": "Venus",
    "Karaka Mars": "Mars",
    "Karaka": "the marriage planet",
}


def _about(hits: list[str]) -> str:
    core = [h for h in hits if not str(h).startswith("Karaka")]
    if len(core) >= 2 or (not core and len(hits) >= 2):
        return "partnership"
    label = (core or hits or ["partnership"])[0]
    return ABOUT.get(label, "partnership")


def _say(mixed: bool, about: str) -> str:
    if mixed:
        return f"This time is about {about}. It can feel busy or unfinished. Handle with care."
    return f"This time is about {about}. The door is open."


def union_span(natal_chart: dict) -> dict:
    birth = natal_chart.get("birth_data") or {}
    dob = str(birth.get("dob") or "")
    today = today_ist()
    age = _age_years(dob, datetime.datetime(today.year, today.month, today.day, 12, 0))
    bits = ["This tab uses dasha years from age 18. Traditional Jyotish, not a legal date."]
    if age is not None:
        bits.append(f"This native is about {age:.0f} now.")
        if age < AGE_FROM:
            bits.append("Listed dashas start when that span opens.")
    return {
        "from_age": 18,
        "to_age": None,
        "age_now": round(age, 1) if age is not None else None,
        "line": " ".join(bits),
    }


def build_union_timing(
    natal_chart: dict,
    topics: list[dict],
    d9_asc: dict,
    extra_keys: list[str],
    years: int = 90,
) -> list[dict]:
    birth = natal_chart.get("birth_data") or {}
    dob = str(birth.get("dob") or "")
    moon = float((natal_chart.get("planet_positions") or {}).get("Moon", {}).get("longitude") or 0)
    if not dob:
        return []
    birth_dt = datetime.datetime.strptime(dob, "%Y-%m-%d")
    cutoff = birth_dt + datetime.timedelta(days=years * 365.25)
    d1_asc = int((natal_chart.get("ascendant") or {}).get("sign_index") or 0)
    d9_idx = int(d9_asc.get("sign_index") or 0)

    keys_by: list[tuple[str, set[str], int, int]] = []
    for row in topics:
        keys = {row["d1"]["lord"], row["d9"]["lord"], "Jupiter", d9_asc.get("sign_lord") or ""} - {""}
        keys_by.append((row["label"], keys, row["d1_house"], row["d9_house"]))
    all_keys = set(extra_keys) | {k for _, keys, _, _ in keys_by for k in keys}

    periods: list[dict] = []
    for dasa in generate_dashas(moon, dob):
        if dasa["start"] >= cutoff:
            break
        maha = dasa["planet"]
        for b in generate_bhuktis(dasa):
            if b["end"] <= birth_dt or b["start"] >= cutoff:
                continue
            age = _age_years(dob, b["start"])
            if age is not None and age < AGE_FROM:
                continue
            bukti = b["planet"]
            if maha not in all_keys and bukti not in all_keys:
                continue
            hits = []
            links = []
            for label, keys, d1_h, d9_h in keys_by:
                hit = []
                if maha in keys or bukti in keys:
                    if maha == "Jupiter" or bukti == "Jupiter":
                        hit.append("Jupiter")
                    d1_lords = houses_owned_by(maha, d1_asc) + houses_owned_by(bukti, d1_asc)
                    d9_lords = houses_owned_by(maha, d9_idx) + houses_owned_by(bukti, d9_idx)
                    if d1_h in d1_lords:
                        hit.append(f"D1 {_nth(d1_h)} lord")
                    if d9_h in d9_lords:
                        hit.append(f"D9 {_nth(d9_h)} lord")
                    if d9_asc.get("sign_lord") in (maha, bukti):
                        hit.append("D9 lagna lord")
                if hit:
                    hits.append(label)
                    links.extend(hit)
            if not hits and maha not in extra_keys and bukti not in extra_keys:
                continue
            if not hits:
                hits = ["Karaka"]
                links.append("karaka in this pair")
            node = maha in ("Rahu", "Ketu") or bukti in ("Rahu", "Ketu")
            mixed = len(set(hits)) >= 2 or node
            about = _about(hits)
            if mixed:
                read, read_en = "careful", "Busy chapter"
            else:
                read, read_en = "watch", "Door open"
            periods.append({
                "maha_dasa": maha,
                "bukti": bukti,
                "label": f"{maha}–{bukti}",
                "start": b["start"].strftime("%Y-%m-%d"),
                "end": b["end"].strftime("%Y-%m-%d"),
                "topics": list(dict.fromkeys(hits)),
                "topics_en": about,
                "links": list(dict.fromkeys(links)),
                "about": about,
                "say_en": _say(mixed, about),
                "read": read,
                "read_en": read_en,
                "in_window": True,
            })
    return periods


def _touch(planet: str, sign_index: int | None, asc: int, house: int, lord_house: int) -> bool:
    if sign_index is None:
        return False
    at = whole_sign_house(sign_index, asc)
    reach = {at, *_planet_aspects(planet, at)}
    return house in reach or (bool(lord_house) and lord_house in reach)


def build_union_gochara(natal_chart: dict, topics: list[dict], d9_asc: dict) -> dict:
    as_of = today_ist()
    scores = score_all_houses(natal_chart, transit_date=as_of.isoformat(), transit_time="12:00")
    sky = {row["planet"]: row for row in scores.get("transit_analysis") or []}
    d1_asc = int((natal_chart.get("ascendant") or {}).get("sign_index") or 0)
    d9_idx = int(d9_asc.get("sign_index") or 0)

    def idx(name: str) -> int | None:
        sign = (sky.get(name) or {}).get("transit_sign_en") or ""
        return SIGNS.index(sign) if sign in SIGNS else None

    j_idx, s_idx = idx("Jupiter"), idx("Saturn")
    hits = []
    for row in topics:
        if row.get("id", "").startswith("karaka"):
            continue
        d1_h, d9_h = row["d1_house"], row["d9_house"]
        d1_both = _touch("Jupiter", j_idx, d1_asc, d1_h, row["d1"]["lord_house"]) and _touch(
            "Saturn", s_idx, d1_asc, d1_h, row["d1"]["lord_house"]
        )
        d9_both = _touch("Jupiter", j_idx, d9_idx, d9_h, row["d9"]["lord_house"]) and _touch(
            "Saturn", s_idx, d9_idx, d9_h, row["d9"]["lord_house"]
        )
        if d1_both or d9_both:
            hits.append(row["label"])
    if hits:
        about = _about(hits)
        line = f"Jupiter and Saturn are both on {about} this month. That is weather. The dasha is still the clock."
        read = "careful"
        read_en = "Busy sky"
    else:
        line = "The sky is quiet on partnership houses this month."
        read = "watch"
        read_en = "Quiet sky"
    return {
        "as_of": as_of.isoformat(),
        "read": read,
        "read_en": read_en,
        "line_en": line,
        "hits": hits,
    }
