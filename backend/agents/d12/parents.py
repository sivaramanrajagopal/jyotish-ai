"""Mother (4th), father (9th), D12 lagna. Moon/Sun are timing karakas, not extra tabs."""

from __future__ import annotations

from agents.d7.children import _layer, _promise
from agents.reading_house import house_fruit

KENDRA = frozenset({1, 4, 7, 10})
TRIKONA = frozenset({1, 5, 9})

WHY = {
    "holds": "Supported: D1 or D12 backs this parent house, or the D1 lord sits well in D12.",
    "available": "Some support: a benefic or Jupiter link is there, with a weaker layer still in view.",
    "ordinary": "Ordinary: neither strongly backed nor clearly blocked.",
    "careful": "Extra care: delay or extra effort with this parent — not a medical or legal no.",
    "thinner": "Weaker promise: both layers are afflicted without a D12 kendra/trikona rescue.",
}


def _nth(n: int) -> str:
    return {1: "1st", 2: "2nd", 3: "3rd", 4: "4th", 9: "9th"}.get(n, f"{n}th")


def _cross(d1_lord: str, d1_house: int, d12_positions: dict) -> dict:
    seat = int((d12_positions.get(d1_lord) or {}).get("house") or 0)
    strong = seat in KENDRA or seat in TRIKONA
    return {
        "planet": d1_lord,
        "d12_house": seat,
        "kendra_or_trikona": strong,
        "line": (
            f"In D12, {d1_lord} (the D1 {_nth(d1_house)} lord) sits in the D12 {_nth(seat)}"
            + (" — a kendra or trikona, so this parent house is strongly promised" if strong else "")
            + "."
        ) if seat else f"{d1_lord} (the D1 {_nth(d1_house)} lord) has no D12 seat.",
    }


def build_parents(natal_chart: dict, d12_asc: dict, d12_pos: dict) -> list[dict]:
    from agents.classical.facts import planet_natures

    pp = natal_chart.get("planet_positions") or {}
    d1_asc = int((natal_chart.get("ascendant") or {}).get("sign_index") or 0)
    d12_idx = int(d12_asc.get("sign_index") or 0)
    natures_d1 = planet_natures(pp)
    natures_d12 = planet_natures(d12_pos)
    rows = []
    specs = (
        (1, 4, "Mother (4th)", "Moon is the karaka. Read D1 4th, then D12 4th."),
        (2, 9, "Father (9th)", "Sun is the karaka. Read D1 9th, then D12 9th."),
    )
    for n, house, label, logic in specs:
        fruit = house_fruit(natal_chart, house)
        d1 = _layer(house, pp, d1_asc, natures_d1, fruit, natal_positions=pp, chart="D1")
        d12 = _layer(house, d12_pos, d12_idx, natures_d12, None, natal_positions=pp, chart="D12")
        cross = _cross(d1["lord"], house, d12_pos)
        promise, read_en, _why = _promise(d1, d12, cross)
        rows.append({
            "id": f"h{house}",
            "n": n,
            "label": label,
            "d1_house": house,
            "d12_house": house,
            "logic": logic,
            "d1": d1,
            "d12": d12,
            "cross": cross,
            "promise": promise,
            "read_en": read_en,
            "why": WHY[promise],
            "fruit": WHY[promise],
            "note": "Traditional Jyotish on parents and lineage. Not medical or legal advice.",
        })

    fruit1 = house_fruit(natal_chart, 1)
    d1_1 = _layer(1, pp, d1_asc, natures_d1, fruit1, natal_positions=pp, chart="D1")
    d12_1 = _layer(1, d12_pos, d12_idx, natures_d12, None, natal_positions=pp, chart="D12")
    cross1 = _cross(d1_1["lord"], 1, d12_pos)
    p1, r1, _w1 = _promise(d1_1, d12_1, cross1)
    rows.append({
        "id": "lineage",
        "n": 3,
        "label": "D12 lagna (lineage)",
        "d1_house": 1,
        "d12_house": 1,
        "logic": "D12 lagna is the native in the parental field. D1 lagna is the native in the world.",
        "d1": d1_1,
        "d12": d12_1,
        "cross": cross1,
        "promise": p1,
        "read_en": r1,
        "why": WHY[p1],
        "fruit": WHY[p1],
        "note": "Planets named under D1 are D1 only; under D12 are D12 only.",
    })
    return rows
