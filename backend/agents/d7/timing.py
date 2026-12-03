"""Dasha windows that light a child's D1/D7 house, plus Jupiter–Saturn double transit."""

from __future__ import annotations

import datetime

from agents.bhavat_bhavam.core import whole_sign_house
from agents.house_connections.core import houses_owned_by
from agents.natal_agent import SIGNS
from agents.transit_score_agent import _planet_aspects, score_all_houses
from dasha_core import generate_bhuktis, generate_dashas
from time_utils import today_ist

ORD = {1: "1st", 2: "2nd", 3: "3rd", 4: "4th", 5: "5th"}
ABOUT = {
    1: "the first child",
    2: "the second child",
    3: "the third child",
    4: "a later child",
    5: "a later child",
}


def _about(nset: list[int]) -> str:
    nset = list(nset)
    if len(nset) >= 3:
        return "children"
    parts = [ABOUT.get(n, "a child") for n in nset if n <= 3]
    if any(n > 3 for n in nset) and parts:
        parts.append("later children")
    elif any(n > 3 for n in nset) and not parts:
        return "later children"
    if not parts:
        return "a child"
    if len(parts) == 1:
        return parts[0]
    if len(parts) == 2:
        return f"{parts[0]} and {parts[1]}"
    return ", ".join(parts[:-1]) + ", and " + parts[-1]


def _say(mixed: bool, about: str) -> str:
    if mixed:
        return f"This time is about {about}. It can feel busy or unfinished. Handle with care."
    return f"This time is about {about}. The door is open."


def _nth(n: int) -> str:
    return {1: "1st", 2: "2nd", 3: "3rd"}.get(n, f"{n}th")


def _age_years(dob: str, when: datetime.datetime) -> float | None:
    try:
        born = datetime.datetime.strptime(dob[:10], "%Y-%m-%d")
    except ValueError:
        return None
    return (when - born).days / 365.25


def _in_window(gender: str, age: float | None) -> bool:
    if age is None:
        return True
    lo, hi = _window_ages(gender)
    return lo <= age <= hi


def _window_ages(gender: str) -> tuple[float, float]:
    if gender == "female":
        return 16.0, 48.0
    if gender == "male":
        return 18.0, 55.0
    return 16.0, 55.0


def reproductive_span(natal_chart: dict, gender: str) -> dict:
    """Classical dasha window used on this tab — not a medical fertility range."""
    birth = natal_chart.get("birth_data") or {}
    dob = str(birth.get("dob") or "")
    lo, hi = _window_ages(gender)
    today = today_ist()
    age = _age_years(dob, datetime.datetime(today.year, today.month, today.day, 12, 0))
    who = {"female": "a female chart", "male": "a male chart"}.get(gender, "this chart")
    bits = [f"This tab uses about age {int(lo)}–{int(hi)} for {who} (dasha years, not a medical test)."]
    if age is not None:
        bits.append(f"This native is about {age:.0f} now.")
        if age < lo:
            bits.append("Listed dashas start when that span opens.")
        elif age > hi:
            bits.append("Listed dashas are inside that span; later years are omitted.")
        else:
            bits.append("Rows below are only dashas inside that span.")
    return {
        "from_age": int(lo),
        "to_age": int(hi),
        "age_now": round(age, 1) if age is not None else None,
        "line": " ".join(bits),
    }


def build_children_timing(
    natal_chart: dict,
    children: list[dict],
    d7_asc: dict,
    d7_pos: dict,
    gender: str,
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
    d7_idx = int(d7_asc.get("sign_index") or 0)
    jup = "Jupiter"

    keys_by_child: list[tuple[int, set[str], int, int]] = []
    for row in children:
        d1_lord = row["d1"]["lord"]
        d7_lord = row["d7"]["lord"]
        keys = {d1_lord, d7_lord, jup, d7_asc.get("sign_lord") or ""} - {""}
        keys_by_child.append((row["n"], keys, row["d1_house"], row["d7_house"]))

    all_keys = set()
    for _, keys, _, _ in keys_by_child:
        all_keys |= keys

    periods: list[dict] = []
    for dasa in generate_dashas(moon, dob):
        if dasa["start"] >= cutoff:
            break
        maha = dasa["planet"]
        for b in generate_bhuktis(dasa):
            if b["end"] <= birth_dt or b["start"] >= cutoff:
                continue
            bukti = b["planet"]
            if maha not in all_keys and bukti not in all_keys:
                continue
            age = _age_years(dob, b["start"])
            kids = []
            links = []
            for n, keys, d1_h, d7_h in keys_by_child:
                hit = []
                if maha in keys or bukti in keys:
                    if maha == jup or bukti == jup:
                        hit.append("Jupiter")
                    d1_lords = houses_owned_by(maha, d1_asc) + houses_owned_by(bukti, d1_asc)
                    d7_lords = houses_owned_by(maha, d7_idx) + houses_owned_by(bukti, d7_idx)
                    if d1_h in d1_lords:
                        hit.append(f"D1 {_nth(d1_h)} lord")
                    if d7_h in d7_lords:
                        hit.append(f"D7 {_nth(d7_h)} lord")
                    if (d7_asc.get("sign_lord") in (maha, bukti)):
                        hit.append("D7 lagna lord")
                if hit:
                    kids.append(n)
                    links.extend(hit)
            if not kids:
                continue
            nset = sorted(set(kids))
            linkset = list(dict.fromkeys(links))
            node = maha in ("Rahu", "Ketu") or bukti in ("Rahu", "Ketu")
            mixed = len(nset) >= 2 or node
            about = _about(nset)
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
                "children": nset,
                "children_en": about,
                "links": linkset,
                "about": about,
                "say_en": _say(mixed, about),
                "read": read,
                "read_en": read_en,
                "in_window": _in_window(gender, age),
            })
    return periods


def _touch(planet: str, sign_index: int | None, asc: int, house: int, lord_house: int) -> bool:
    if sign_index is None:
        return False
    at = whole_sign_house(sign_index, asc)
    reach = {at, *_planet_aspects(planet, at)}
    return house in reach or (bool(lord_house) and lord_house in reach)


def build_children_gochara(natal_chart: dict, children: list[dict], d7_asc: dict, d7_pos: dict) -> dict:
    as_of = today_ist()
    scores = score_all_houses(natal_chart, transit_date=as_of.isoformat(), transit_time="12:00")
    sky = {row["planet"]: row for row in scores.get("transit_analysis") or []}
    d1_asc = int((natal_chart.get("ascendant") or {}).get("sign_index") or 0)
    d7_idx = int(d7_asc.get("sign_index") or 0)

    def idx(name: str) -> int | None:
        sign = (sky.get(name) or {}).get("transit_sign_en") or ""
        return SIGNS.index(sign) if sign in SIGNS else None

    j_idx, s_idx = idx("Jupiter"), idx("Saturn")
    hits = []
    for row in children:
        d1_h, d7_h = row["d1_house"], row["d7_house"]
        d1_lord_h = row["d1"]["lord_house"]
        d7_lord_h = row["d7"]["lord_house"]
        d1_both = _touch("Jupiter", j_idx, d1_asc, d1_h, d1_lord_h) and _touch(
            "Saturn", s_idx, d1_asc, d1_h, d1_lord_h
        )
        d7_both = _touch("Jupiter", j_idx, d7_idx, d7_h, d7_lord_h) and _touch(
            "Saturn", s_idx, d7_idx, d7_h, d7_lord_h
        )
        if d1_both or d7_both:
            hits.append(row["n"])
    if hits:
        about = _about(sorted(set(hits)))
        line = f"Jupiter and Saturn are both on {about} this month. That is weather. The dasha is still the clock."
        read = "careful"
        read_en = "Busy sky"
    else:
        line = "The sky is quiet on child houses this month."
        read = "watch"
        read_en = "Quiet sky"
    return {
        "as_of": as_of.isoformat(),
        "read": read,
        "read_en": read_en,
        "line_en": line,
        "hits": hits,
    }
