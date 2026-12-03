"""Partnership promise from D1 7th + D9 7th + D9 lagna + Venus/Mars karaka."""

from __future__ import annotations

from agents.d7.children import _layer, _promise

WHY = {
    "holds": "Supported: D1 or D9 backs this union, or the D1 lord sits well in D9.",
    "available": "Some support: a benefic or Jupiter link is there, with a weaker layer still in view.",
    "ordinary": "Ordinary: neither strongly backed nor clearly blocked.",
    "careful": "Extra care: delay or effort on this house — not a legal no.",
    "thinner": "Weaker promise: both layers are afflicted without a D9 kendra/trikona rescue.",
}
from agents.reading_house import house_fruit

KENDRA = frozenset({1, 4, 7, 10})
TRIKONA = frozenset({1, 5, 9})


def karakas_for(gender: str) -> list[str]:
    if gender == "female":
        return ["Mars"]
    if gender == "male":
        return ["Venus"]
    return ["Venus", "Mars"]


def _nth(n: int) -> str:
    return {1: "1st", 2: "2nd", 3: "3rd", 7: "7th"}.get(n, f"{n}th")


def _cross(d1_lord: str, d1_house: int, d9_positions: dict) -> dict:
    seat = int((d9_positions.get(d1_lord) or {}).get("house") or 0)
    strong = seat in KENDRA or seat in TRIKONA
    return {
        "planet": d1_lord,
        "d9_house": seat,
        "kendra_or_trikona": strong,
        "line": (
            f"In D9, {d1_lord} (the D1 {_nth(d1_house)} lord) sits in the D9 {_nth(seat)}"
            + (" — a kendra or trikona, so this union is strongly promised" if strong else "")
            + "."
        ) if seat else f"{d1_lord} (the D1 {_nth(d1_house)} lord) has no D9 seat.",
    }


def _karaka_row(name: str, natal: dict, d9_pos: dict, d1_asc: int, d9_idx: int, natures_d1: dict, natures_d9: dict) -> dict:
    pp = natal.get("planet_positions") or {}
    d1_h = int((pp.get(name) or {}).get("house") or 0) or 1
    d9_h = int((d9_pos.get(name) or {}).get("house") or 0) or 1
    fruit = house_fruit(natal, d1_h)
    d1 = _layer(d1_h, pp, d1_asc, natures_d1, fruit, natal_positions=pp, chart="D1")
    d9 = _layer(d9_h, d9_pos, d9_idx, natures_d9, None, natal_positions=pp, chart="D9")
    d1_sign = (pp.get(name) or {}).get("sign") or ""
    d9_sign = (d9_pos.get(name) or {}).get("sign") or ""
    d1["line"] = f"In D1, {name} sits in {d1_sign}, the D1 {_nth(d1_h)}."
    d9["line"] = f"In D9, {name} sits in {d9_sign}, the D9 {_nth(d9_h)}."
    cross = {
        "planet": name,
        "d9_house": d9_h,
        "kendra_or_trikona": d9_h in KENDRA or d9_h in TRIKONA,
        "line": f"Karaka {name} in D9 is in the {_nth(d9_h) if d9_h else 'unknown'}." if d9_h else f"Karaka {name} has no D9 seat.",
    }
    promise, read_en, _why = _promise(d1, d9, cross)
    why = WHY[promise]
    return {
        "id": f"karaka_{name.lower()}",
        "n": 0,
        "label": f"Karaka {name}",
        "d1_house": d1_h,
        "d9_house": d9_h,
        "logic": (
            f"{name} is the marriage karaka on this chart. Read the D1 seat, then the D9 seat. "
            "D7 7th is never used for partnership."
        ),
        "d1": d1,
        "d9": d9,
        "cross": cross,
        "promise": promise,
        "read_en": read_en,
        "why": why,
        "fruit": why,
        "note": "Traditional Jyotish on partnership. Not legal advice. Windows start at age 18.",
    }


def build_union(natal_chart: dict, d9_asc: dict, d9_pos: dict, gender: str) -> list[dict]:
    from agents.classical.facts import planet_natures

    pp = natal_chart.get("planet_positions") or {}
    d1_asc = int((natal_chart.get("ascendant") or {}).get("sign_index") or 0)
    d9_idx = int(d9_asc.get("sign_index") or 0)
    natures_d1 = planet_natures(pp)
    natures_d9 = planet_natures(d9_pos)
    rows = []

    fruit7 = house_fruit(natal_chart, 7)
    d1_7 = _layer(7, pp, d1_asc, natures_d1, fruit7, natal_positions=pp, chart="D1")
    d9_7 = _layer(7, d9_pos, d9_idx, natures_d9, None, natal_positions=pp, chart="D9")
    cross7 = _cross(d1_7["lord"], 7, d9_pos)
    p7, r7, _w7 = _promise(d1_7, d9_7, cross7)
    w7 = WHY[p7]
    rows.append({
        "id": "partnership",
        "n": 1,
        "label": "Partnership (7th)",
        "d1_house": 7,
        "d9_house": 7,
        "logic": (
            "Read the D1 7th for the public union, then the D9 7th for the spouse in Navamsa. "
            "This is the marriage 7th. D7 7th is the 2nd child."
        ),
        "d1": d1_7,
        "d9": d9_7,
        "cross": cross7,
        "promise": p7,
        "read_en": r7,
        "why": w7,
        "fruit": w7,
        "note": "Traditional Jyotish on partnership. Not legal advice. Windows start at age 18.",
    })

    d9_1 = _layer(1, d9_pos, d9_idx, natures_d9, None, natal_positions=pp, chart="D9")
    fruit1 = house_fruit(natal_chart, 1)
    d1_1 = _layer(1, pp, d1_asc, natures_d1, fruit1, natal_positions=pp, chart="D1")
    cross1 = _cross(d1_1["lord"], 1, d9_pos)
    p1, r1, _w1 = _promise(d1_1, d9_1, cross1)
    w1 = WHY[p1]
    rows.append({
        "id": "dharma",
        "n": 2,
        "label": "D9 lagna (inner dharma)",
        "d1_house": 1,
        "d9_house": 1,
        "logic": "D9 lagna is the inner dharma of the union. D1 lagna is the native, not the spouse.",
        "d1": d1_1,
        "d9": d9_1,
        "cross": cross1,
        "promise": p1,
        "read_en": r1,
        "why": w1,
        "fruit": w1,
        "note": "Vargottama lagna (same sign in D1 and D9) is extra support when it appears.",
    })

    for name in karakas_for(gender):
        rows.append(_karaka_row(name, natal_chart, d9_pos, d1_asc, d9_idx, natures_d1, natures_d9))
    return rows
