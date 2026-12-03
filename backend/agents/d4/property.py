"""Home (4th) and D4 lagna (sukha). D12 keeps mother. D16 will keep vehicles."""

from __future__ import annotations

from agents.d7.children import _layer, _promise
from agents.reading_house import house_fruit

KENDRA = frozenset({1, 4, 7, 10})
TRIKONA = frozenset({1, 5, 9})

WHY = {
    "holds": "Supported: D1 or D4 backs this home house, or the D1 lord sits well in D4.",
    "available": "Some support: a benefic or Jupiter link is there, with a weaker layer still in view.",
    "ordinary": "Ordinary: neither strongly backed nor clearly blocked.",
    "careful": "Extra care: delay or extra effort on home or land — not legal or real-estate advice.",
    "thinner": "Weaker promise: both layers are afflicted without a D4 kendra/trikona rescue.",
}


def _nth(n: int) -> str:
    return {1: "1st", 2: "2nd", 3: "3rd", 4: "4th"}.get(n, f"{n}th")


def _cross(d1_lord: str, d1_house: int, d4_positions: dict) -> dict:
    seat = int((d4_positions.get(d1_lord) or {}).get("house") or 0)
    strong = seat in KENDRA or seat in TRIKONA
    return {
        "planet": d1_lord,
        "d4_house": seat,
        "kendra_or_trikona": strong,
        "line": (
            f"In D4, {d1_lord} (the D1 {_nth(d1_house)} lord) sits in the D4 {_nth(seat)}"
            + (" — a kendra or trikona, so this home house is strongly promised" if strong else "")
            + "."
        ) if seat else f"{d1_lord} (the D1 {_nth(d1_house)} lord) has no D4 seat.",
    }


def build_property(natal_chart: dict, d4_asc: dict, d4_pos: dict) -> list[dict]:
    from agents.classical.facts import planet_natures

    pp = natal_chart.get("planet_positions") or {}
    d1_asc = int((natal_chart.get("ascendant") or {}).get("sign_index") or 0)
    d4_idx = int(d4_asc.get("sign_index") or 0)
    natures_d1 = planet_natures(pp)
    natures_d4 = planet_natures(d4_pos)

    fruit4 = house_fruit(natal_chart, 4)
    d1_4 = _layer(4, pp, d1_asc, natures_d1, fruit4, natal_positions=pp, chart="D1")
    d4_4 = _layer(4, d4_pos, d4_idx, natures_d4, None, natal_positions=pp, chart="D4")
    cross4 = _cross(d1_4["lord"], 4, d4_pos)
    p4, r4, _w4 = _promise(d1_4, d4_4, cross4)
    rows = [{
        "id": "h4",
        "n": 1,
        "label": "Home and land (4th)",
        "d1_house": 4,
        "d4_house": 4,
        "logic": (
            "Read the D1 4th for the house you live in and land. Then the D4 4th. "
            "Mother is on the Parents (D12) tab. Cars wait for D16."
        ),
        "d1": d1_4,
        "d4": d4_4,
        "cross": cross4,
        "promise": p4,
        "read_en": r4,
        "why": WHY[p4],
        "fruit": WHY[p4],
        "note": "Traditional Jyotish on home and land. Not legal or real-estate advice.",
    }]

    fruit1 = house_fruit(natal_chart, 1)
    d1_1 = _layer(1, pp, d1_asc, natures_d1, fruit1, natal_positions=pp, chart="D1")
    d4_1 = _layer(1, d4_pos, d4_idx, natures_d4, None, natal_positions=pp, chart="D4")
    cross1 = _cross(d1_1["lord"], 1, d4_pos)
    p1, r1, _w1 = _promise(d1_1, d4_1, cross1)
    rows.append({
        "id": "sukha",
        "n": 2,
        "label": "D4 lagna (inner peace)",
        "d1_house": 1,
        "d4_house": 1,
        "logic": "D4 lagna is the native's capacity for sukha — settling, rest, a place that holds. Not the career lagna.",
        "d1": d1_1,
        "d4": d4_1,
        "cross": cross1,
        "promise": p1,
        "read_en": r1,
        "why": WHY[p1],
        "fruit": WHY[p1],
        "note": "Planets named under D1 are D1 only; under D4 are D4 only.",
    })
    return rows
