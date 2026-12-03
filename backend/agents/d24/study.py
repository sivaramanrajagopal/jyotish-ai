"""D1 4th/5th/9th then D24. Competitive paper stays on D6."""

from __future__ import annotations

from agents.d7.children import _layer, _promise
from agents.reading_house import house_fruit

KENDRA = frozenset({1, 4, 7, 10})
TRIKONA = frozenset({1, 5, 9})

WHY = {
    "holds": "Supported: D1 or D24 backs this learning house, or the D1 lord sits well in D24.",
    "available": "Some support: a helpful link is there, with a weaker layer still in view.",
    "ordinary": "Ordinary: neither strongly backed nor clearly blocked.",
    "careful": "Extra care: delay or extra effort on studies — not a pass mark.",
    "thinner": "Weaker promise: both layers are afflicted without a D24 kendra/trikona rescue.",
}


def _nth(n: int) -> str:
    return {1: "1st", 4: "4th", 5: "5th", 9: "9th"}.get(n, f"{n}th")


def _cross(d1_lord: str, d1_house: int, d24_positions: dict) -> dict:
    seat = int((d24_positions.get(d1_lord) or {}).get("house") or 0)
    strong = seat in KENDRA or seat in TRIKONA
    return {
        "planet": d1_lord,
        "d24_house": seat,
        "kendra_or_trikona": strong,
        "line": (
            f"In D24, {d1_lord} (the D1 {_nth(d1_house)} lord) sits in the D24 {_nth(seat)}"
            + (" — a kendra or trikona, so this learning house is strongly promised" if strong else "")
            + "."
        ) if seat else f"{d1_lord} (the D1 {_nth(d1_house)} lord) has no D24 seat.",
    }


def _row(*, tid, n, label, d1_h, v_h, logic, d1, varga, cross, promise, read_en):
    return {
        "id": tid,
        "n": n,
        "label": label,
        "d1_house": d1_h,
        "d24_house": v_h,
        "logic": logic,
        "d1": d1,
        "varga": varga,
        "d24": varga,
        "cross": cross,
        "promise": promise,
        "read_en": read_en,
        "why": WHY[promise],
        "fruit": WHY[promise],
        "note": "Traditional Jyotish on learning. Not a pass mark or university name. The paper fight is Ripu (D6).",
    }


def build_study(natal_chart: dict, d24_asc: dict, d24_pos: dict) -> list[dict]:
    from agents.classical.facts import planet_natures

    pp = natal_chart.get("planet_positions") or {}
    d1_asc = int((natal_chart.get("ascendant") or {}).get("sign_index") or 0)
    d24_idx = int(d24_asc.get("sign_index") or 0)
    natures_d1 = planet_natures(pp)
    natures_d24 = planet_natures(d24_pos)
    rows = []
    for n, house, label, logic in (
        (1, 4, "Schooling (4th)", "D1 4th is early learning and the school house. Then the same house in D24."),
        (2, 5, "Intellect (5th)", "D1 5th is intelligence and mantra-mind. Then D24 5th."),
        (3, 9, "Higher study (9th)", "D1 9th is higher vidya. Then D24 9th. Not a university name."),
    ):
        fruit = house_fruit(natal_chart, house)
        d1 = _layer(house, pp, d1_asc, natures_d1, fruit, natal_positions=pp, chart="D1")
        varga = _layer(house, d24_pos, d24_idx, natures_d24, None, natal_positions=pp, chart="D24")
        cross = _cross(d1["lord"], house, d24_pos)
        promise, read_en, _ = _promise(d1, varga, cross)
        rows.append(_row(
            tid=f"h{house}", n=n, label=label, d1_h=house, v_h=house,
            logic=logic, d1=d1, varga=varga, cross=cross, promise=promise, read_en=read_en,
        ))
    return rows
