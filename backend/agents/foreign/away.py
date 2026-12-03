"""D1 12th + D9 12th: away from home. Union stays on D9 7th. Home stays on D4."""

from __future__ import annotations

from agents.d7.children import _layer, _promise
from agents.reading_house import house_fruit

KENDRA = frozenset({1, 4, 7, 10})
TRIKONA = frozenset({1, 5, 9})

WHY = {
    "holds": "Supported: D1 or D9 backs the 12th, or the D1 12th lord sits well in D9.",
    "available": "Some support: a helpful link is there, with a weaker layer still in view.",
    "ordinary": "Ordinary: neither strongly backed nor clearly blocked.",
    "careful": "Extra care: delay or extra effort on being away — not a visa as fact.",
    "thinner": "Weaker promise: both layers are afflicted without a D9 kendra/trikona rescue.",
}


def _nth(n: int) -> str:
    return {1: "1st", 9: "9th", 12: "12th"}.get(n, f"{n}th")


def _cross(d1_lord: str, d1_house: int, d9_positions: dict) -> dict:
    seat = int((d9_positions.get(d1_lord) or {}).get("house") or 0)
    strong = seat in KENDRA or seat in TRIKONA
    return {
        "planet": d1_lord,
        "d9_house": seat,
        "kendra_or_trikona": strong,
        "line": (
            f"In D9, {d1_lord} (the D1 {_nth(d1_house)} lord) sits in the D9 {_nth(seat)}"
            + (" — a kendra or trikona, so being away is strongly promised" if strong else "")
            + "."
        ) if seat else f"{d1_lord} (the D1 {_nth(d1_house)} lord) has no D9 seat.",
    }


def _row(*, tid, n, label, d1_h, v_h, logic, d1, varga, cross, promise, read_en, note):
    return {
        "id": tid,
        "n": n,
        "label": label,
        "d1_house": d1_h,
        "d9_house": v_h,
        "logic": logic,
        "d1": d1,
        "varga": varga,
        "d9": varga,
        "cross": cross,
        "promise": promise,
        "read_en": read_en,
        "why": WHY[promise],
        "fruit": WHY[promise],
        "note": note,
    }


def build_away(natal_chart: dict, d9_asc: dict, d9_pos: dict) -> list[dict]:
    from agents.classical.facts import planet_natures

    pp = natal_chart.get("planet_positions") or {}
    d1_asc = int((natal_chart.get("ascendant") or {}).get("sign_index") or 0)
    d9_idx = int(d9_asc.get("sign_index") or 0)
    natures_d1 = planet_natures(pp)
    natures_d9 = planet_natures(d9_pos)
    note = (
        "Traditional Jyotish on being away. Not a visa, country, or immigration result. "
        "Home is Property (D4). Partnership is Union (D9 7th). Father is Parents (D12)."
    )

    fruit12 = house_fruit(natal_chart, 12)
    d1_12 = _layer(12, pp, d1_asc, natures_d1, fruit12, natal_positions=pp, chart="D1")
    d9_12 = _layer(12, d9_pos, d9_idx, natures_d9, None, natal_positions=pp, chart="D9")
    cross12 = _cross(d1_12["lord"], 12, d9_pos)
    p12, r12, _ = _promise(d1_12, d9_12, cross12)

    fruit9 = house_fruit(natal_chart, 9)
    d1_9 = _layer(9, pp, d1_asc, natures_d1, fruit9, natal_positions=pp, chart="D1")
    d9_9 = _layer(9, d9_pos, d9_idx, natures_d9, None, natal_positions=pp, chart="D9")
    cross9 = _cross(d1_9["lord"], 9, d9_pos)
    p9, r9, _ = _promise(d1_9, d9_9, cross9)

    return [
        _row(
            tid="h12", n=1, label="Away (12th)", d1_h=12, v_h=12,
            logic="Read the D1 12th for being away and expenses, then the same house in D9. Rahu can add a far flavour. Not a country name.",
            d1=d1_12, varga=d9_12, cross=cross12, promise=p12, read_en=r12, note=note,
        ),
        _row(
            tid="h9", n=2, label="Long travel (9th)", d1_h=9, v_h=9,
            logic="The 9th is long travel flavour. Father stays on Parents (D12). Not a pilgrimage as fact.",
            d1=d1_9, varga=d9_9, cross=cross9, promise=p9, read_en=r9, note=note,
        ),
    ]
