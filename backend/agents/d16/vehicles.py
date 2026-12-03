"""D1 4th + Venus, then D16 4th and lagna. Home stays on D4."""

from __future__ import annotations

from agents.d7.children import _layer, _promise
from agents.reading_house import house_fruit

KENDRA = frozenset({1, 4, 7, 10})
TRIKONA = frozenset({1, 5, 9})

WHY = {
    "holds": "Supported: D1 or D16 backs this vehicle house, or the D1 lord sits well in D16.",
    "available": "Some support: a helpful link is there, with a weaker layer still in view.",
    "ordinary": "Ordinary: neither strongly backed nor clearly blocked.",
    "careful": "Extra care: delay or extra effort on a vehicle — not a purchase date.",
    "thinner": "Weaker promise: both layers are afflicted without a D16 kendra/trikona rescue.",
}


def _nth(n: int) -> str:
    return {1: "1st", 4: "4th"}.get(n, f"{n}th")


def _cross(d1_lord: str, d1_house: int, d16_positions: dict) -> dict:
    seat = int((d16_positions.get(d1_lord) or {}).get("house") or 0)
    strong = seat in KENDRA or seat in TRIKONA
    return {
        "planet": d1_lord,
        "d16_house": seat,
        "kendra_or_trikona": strong,
        "line": (
            f"In D16, {d1_lord} (the D1 {_nth(d1_house)} lord) sits in the D16 {_nth(seat)}"
            + (" — a kendra or trikona, so this vehicle house is strongly promised" if strong else "")
            + "."
        ) if seat else f"{d1_lord} (the D1 {_nth(d1_house)} lord) has no D16 seat.",
    }


def _row(*, tid, n, label, d1_h, v_h, logic, d1, varga, cross, promise, read_en, note):
    return {
        "id": tid,
        "n": n,
        "label": label,
        "d1_house": d1_h,
        "d16_house": v_h,
        "logic": logic,
        "d1": d1,
        "varga": varga,
        "d16": varga,
        "cross": cross,
        "promise": promise,
        "read_en": read_en,
        "why": WHY[promise],
        "fruit": WHY[promise],
        "note": note,
    }


def build_vehicles(natal_chart: dict, d16_asc: dict, d16_pos: dict) -> list[dict]:
    from agents.classical.facts import planet_natures

    pp = natal_chart.get("planet_positions") or {}
    d1_asc = int((natal_chart.get("ascendant") or {}).get("sign_index") or 0)
    d16_idx = int(d16_asc.get("sign_index") or 0)
    natures_d1 = planet_natures(pp)
    natures_d16 = planet_natures(d16_pos)

    fruit4 = house_fruit(natal_chart, 4)
    d1_4 = _layer(4, pp, d1_asc, natures_d1, fruit4, natal_positions=pp, chart="D1")
    d16_4 = _layer(4, d16_pos, d16_idx, natures_d16, None, natal_positions=pp, chart="D16")
    cross4 = _cross(d1_4["lord"], 4, d16_pos)
    p4, r4, _ = _promise(d1_4, d16_4, cross4)

    fruit1 = house_fruit(natal_chart, 1)
    d1_1 = _layer(1, pp, d1_asc, natures_d1, fruit1, natal_positions=pp, chart="D1")
    d16_1 = _layer(1, d16_pos, d16_idx, natures_d16, None, natal_positions=pp, chart="D16")
    cross1 = _cross(d1_1["lord"], 1, d16_pos)
    p1, r1, _ = _promise(d1_1, d16_1, cross1)

    note = "Traditional Jyotish on vehicles and comforts. Not a loan, insurance, or sale date. Home is Property (D4)."
    return [
        _row(
            tid="h4", n=1, label="Vehicles (4th)", d1_h=4, v_h=4,
            logic="Read the D1 4th for conveyances, then the D16 4th. Venus is the comfort karaka. Home itself stays on Property (D4).",
            d1=d1_4, varga=d16_4, cross=cross4, promise=p4, read_en=r4, note=note,
        ),
        _row(
            tid="sukha", n=2, label="D16 lagna (comforts)", d1_h=1, v_h=1,
            logic="D16 lagna is capacity for comforts and conveyances, not the house you live in.",
            d1=d1_1, varga=d16_1, cross=cross1, promise=p1, read_en=r1, note=note,
        ),
    ]
