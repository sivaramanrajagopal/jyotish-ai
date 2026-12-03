"""Wealth capacity from D1 2nd/11th and D2 Hora lagna."""

from __future__ import annotations

from agents.d7.children import _layer, _promise

WHY = {
    "holds": "Supported: D1 or D2 backs this money house, or the D1 lord sits well in D2.",
    "available": "Some support: a benefic or Jupiter link is there, with a weaker layer still in view.",
    "ordinary": "Ordinary: neither strongly backed nor clearly blocked.",
    "careful": "Extra care: delay or extra effort on this money house — not financial advice.",
    "thinner": "Weaker promise: both layers are afflicted without a D2 kendra/trikona rescue.",
}
from agents.reading_house import house_fruit

KENDRA = frozenset({1, 4, 7, 10})
TRIKONA = frozenset({1, 5, 9})


def _nth(n: int) -> str:
    return {1: "1st", 2: "2nd", 11: "11th"}.get(n, f"{n}th")


def _cross(d1_lord: str, d1_house: int, d2_positions: dict) -> dict:
    seat = int((d2_positions.get(d1_lord) or {}).get("house") or 0)
    strong = seat in KENDRA or seat in TRIKONA
    return {
        "planet": d1_lord,
        "d2_house": seat,
        "kendra_or_trikona": strong,
        "line": (
            f"In D2, {d1_lord} (the D1 {_nth(d1_house)} lord) sits in the D2 {_nth(seat)}"
            + (" — a kendra or trikona, so this money house is strongly promised" if strong else "")
            + "."
        ) if seat else f"{d1_lord} (the D1 {_nth(d1_house)} lord) has no D2 seat.",
    }


def build_wealth(natal_chart: dict, d2_asc: dict, d2_pos: dict) -> list[dict]:
    from agents.classical.facts import planet_natures

    pp = natal_chart.get("planet_positions") or {}
    d1_asc = int((natal_chart.get("ascendant") or {}).get("sign_index") or 0)
    d2_idx = int(d2_asc.get("sign_index") or 0)
    natures_d1 = planet_natures(pp)
    natures_d2 = planet_natures(d2_pos)
    rows = []
    for n, house, label in ((1, 2, "Savings (2nd)"), (2, 11, "Gains (11th)")):
        fruit = house_fruit(natal_chart, house)
        d1 = _layer(house, pp, d1_asc, natures_d1, fruit, natal_positions=pp, chart="D1")
        d2 = _layer(house, d2_pos, d2_idx, natures_d2, None, natal_positions=pp, chart="D2")
        cross = _cross(d1["lord"], house, d2_pos)
        promise, read_en, _why = _promise(d1, d2, cross)
        why = WHY[promise]
        rows.append({
            "id": f"h{house}",
            "n": n,
            "label": label,
            "d1_house": house,
            "d2_house": house,
            "logic": (
                f"Read the D1 {_nth(house)} for this money house, then the same house in D2 Hora. "
                "D2 only uses Cancer and Leo (Moon hora and Sun hora)."
            ),
            "d1": d1,
            "d2": d2,
            "cross": cross,
            "promise": promise,
            "read_en": read_en,
            "why": why,
            "fruit": why,
            "note": "Hora is natal capacity. Indu Lagna on My Chart is the fortune clock — this tab does not replace it.",
        })

    fruit1 = house_fruit(natal_chart, 1)
    d1_1 = _layer(1, pp, d1_asc, natures_d1, fruit1, natal_positions=pp, chart="D1")
    d2_1 = _layer(1, d2_pos, d2_idx, natures_d2, None, natal_positions=pp, chart="D2")
    cross1 = _cross(d1_1["lord"], 1, d2_pos)
    p1, r1, _w1 = _promise(d1_1, d2_1, cross1)
    w1 = WHY[p1]
    hora_kind = "Sun hora (Leo)" if d2_asc.get("sign") == "Leo" else "Moon hora (Cancer)"
    rows.append({
        "id": "hora_lagna",
        "n": 3,
        "label": f"D2 lagna ({hora_kind})",
        "d1_house": 1,
        "d2_house": 1,
        "logic": "D2 lagna is the native's Hora. Sun hora leans to visible wealth; Moon hora leans to steady holding.",
        "d1": d1_1,
        "d2": d2_1,
        "cross": cross1,
        "promise": p1,
        "read_en": r1,
        "why": w1,
        "fruit": w1,
        "note": "Planets in D2 sit only in Cancer or Leo. That is the Hora map, not an error.",
    })
    return rows
