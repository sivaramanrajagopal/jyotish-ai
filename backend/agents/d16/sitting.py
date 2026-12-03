"""Client questions on D16: vehicle, own vs share, kind, one or more, extra care.

Not a loan, insurance, or crash as fact. Home stays on D4.
"""

from __future__ import annotations

from agents.bhavat_bhavam.core import planets_in_house
from agents.sitting_qa import finish

DUSTHANA = frozenset({6, 8, 12})
NODES = frozenset({"Rahu", "Ketu"})
HAVE = {
    "holds": "A vehicle can show in this life",
    "available": "A vehicle can show, with some strain",
    "ordinary": "A vehicle is possible in ordinary measure",
    "careful": "A vehicle asks for extra patience",
    "thinner": "The vehicle house is thin",
}


def _row(topics: list[dict], tid: str) -> dict:
    return next(r for r in topics if r["id"] == tid)


def _own(veh: dict) -> tuple[str, str, str]:
    d1_h = int(veh["d1"].get("lord_house") or 0)
    d16_h = int(veh["varga"].get("lord_house") or 0)
    strong = bool(veh.get("cross", {}).get("kendra_or_trikona"))
    p = veh.get("promise") or "ordinary"
    if p == "thinner" or (d1_h in DUSTHANA and d16_h in DUSTHANA and not strong):
        return "share", "Using others’ vehicles, or delay in owning, is louder", "4th lords sit in dusthanas without a D16 kendra rescue."
    if strong or p in ("holds", "available"):
        return "own", "Own vehicle is supported", "The D1 4th lord sits well in D16, or the 4th is backed. Capacity, not a purchase date."
    if p == "careful" or d1_h in DUSTHANA or d16_h in DUSTHANA:
        return "effort", "Own after extra effort", "A vehicle can be held, with delay or a spell of sharing first."
    return "mixed", "Own and shared use can both show", "The 4th is ordinary."


def _kind(natal_chart: dict, d16_pos: dict, d16_asc: dict) -> tuple[str, str, str]:
    pp = natal_chart.get("planet_positions") or {}
    d1_asc = int((natal_chart.get("ascendant") or {}).get("sign_index") or 0)
    d16_idx = int(d16_asc.get("sign_index") or 0)
    occ = planets_in_house(pp, d1_asc, 4) + planets_in_house(d16_pos, d16_idx, 4)
    machine = any(p in occ for p in ("Mars", "Saturn"))
    comfort = any(p in occ for p in ("Venus", "Moon", "Jupiter"))
    unusual = any(p in occ for p in NODES)
    why = f"D1/D16 4th occupants {', '.join(occ) or 'empty'}. Flavour of the ride, not a brand."
    if unusual:
        why += " Rahu/Ketu can mean unusual or imported flavour."
    if machine and comfort:
        return "both", "Machine and comfort both show — two-wheeler and car flavour can mix", why
    if machine:
        return "machine", "Machine flavour — two-wheeler, work vehicle, or engine-led", why
    if comfort:
        return "comfort", "Comfort flavour — car or a smoother ride", why
    return "plain", "No loud stamp of machine vs comfort", why


def _count(natal_chart: dict, d16_pos: dict, d16_asc: dict) -> tuple[str, str, str]:
    pp = natal_chart.get("planet_positions") or {}
    d1_asc = int((natal_chart.get("ascendant") or {}).get("sign_index") or 0)
    d16_idx = int(d16_asc.get("sign_index") or 0)
    occ = list(dict.fromkeys(
        planets_in_house(pp, d1_asc, 4) + planets_in_house(d16_pos, d16_idx, 4)
    ))
    packed = len(occ) >= 2
    why = f"Occupants on the 4th: {', '.join(occ) or 'empty'}. Occupants, not a count of papers."
    if packed:
        return "more", "More than one vehicle flavour can show", why
    return "one", "One main vehicle flavour is louder", why


def _care(natal_chart: dict, d16_pos: dict, d16_asc: dict) -> tuple[str, str, str]:
    pp = natal_chart.get("planet_positions") or {}
    d1_asc = int((natal_chart.get("ascendant") or {}).get("sign_index") or 0)
    d16_idx = int(d16_asc.get("sign_index") or 0)
    occ = set(planets_in_house(pp, d1_asc, 4) + planets_in_house(d16_pos, d16_idx, 4))
    eighth = planets_in_house(pp, d1_asc, 8)
    sharp = bool(occ & NODES) or "Mars" in occ or bool(set(eighth) & occ)
    why = "Nodes, Mars, or the 8th on the vehicle house. Extra care on the road — not a crash as fact."
    if sharp:
        return "careful", "Extra care around vehicles", why
    return "ordinary", "No loud strain stamp on the vehicle house", "No loud node/Mars/8th stamp on the 4th."


def build_vehicle_sitting(
    natal_chart: dict,
    d16_asc: dict,
    d16_pos: dict,
    topics: list[dict],
) -> dict:
    veh = _row(topics, "h4")
    own_id, own_en, own_why = _own(veh)
    k_id, k_en, k_why = _kind(natal_chart, d16_pos, d16_asc)
    c_id, c_en, c_why = _count(natal_chart, d16_pos, d16_asc)
    care_id, care_en, care_why = _care(natal_chart, d16_pos, d16_asc)
    answers = [
        {
            "id": "have",
            "question": "Will I have a vehicle?",
            "tone": veh["promise"],
            "answer": HAVE[veh["promise"]],
            "why": veh["d1"]["line"] + " " + veh["varga"]["line"] + " " + veh["cross"]["line"],
        },
        {
            "id": "own",
            "question": "Own vehicle, or using others’?",
            "tone": own_id,
            "answer": own_en,
            "why": own_why,
        },
        {
            "id": "kind",
            "question": "Two-wheeler, car, or luxury flavour?",
            "tone": k_id,
            "answer": k_en,
            "why": k_why,
        },
        {
            "id": "count",
            "question": "One vehicle or more?",
            "tone": c_id,
            "answer": c_en,
            "why": c_why,
        },
        {
            "id": "care",
            "question": "Any extra care on the road?",
            "tone": care_id,
            "answer": care_en,
            "why": care_why,
        },
    ]
    answers = finish(answers, {
        "have": "This is the vehicle house in the birth chart, confirmed in the vehicle chart. Not a purchase date.",
        "own": "Own versus sharing is flavour. Not a loan or a registration.",
        "kind": "Two-wheeler versus car is flavour from Venus and Mars. Not a brand.",
        "count": "One or more is flavour. This does not count papers.",
        "care": "Extra care on the road is flavour. Not a crash as fact.",
    })
    return {
        "answers": answers,
        "own": own_id,
        "limit": (
            "Natal capacity first. Dasha says when a vehicle chapter can show. "
            "Not a loan, insurance, or crash as fact. Home is Property (D4). Does not count papers."
        ),
    }
