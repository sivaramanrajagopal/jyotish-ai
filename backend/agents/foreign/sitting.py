"""Client questions on being away. Not a visa, country, or rupee figure."""

from __future__ import annotations

from agents.bhavat_bhavam.core import planets_in_house
from agents.sitting_qa import finish

DUSTHANA = frozenset({6, 8, 12})
NODES = frozenset({"Rahu", "Ketu"})
AWAY = {
    "holds": "Living away from the birth place can show",
    "available": "Time away can show, with some strain",
    "ordinary": "Being away is possible in ordinary measure",
    "careful": "Being away asks for extra patience",
    "thinner": "The away house is thin",
}


def _row(topics: list[dict], tid: str) -> dict:
    return next(r for r in topics if r["id"] == tid)


def _stay(natal_chart: dict, d9_pos: dict, d9_asc: dict, away: dict) -> tuple[str, str, str]:
    pp = natal_chart.get("planet_positions") or {}
    d1_asc = int((natal_chart.get("ascendant") or {}).get("sign_index") or 0)
    d9_idx = int(d9_asc.get("sign_index") or 0)
    occ = set(planets_in_house(pp, d1_asc, 12) + planets_in_house(d9_pos, d9_idx, 12))
    lord_h = int(away["d1"].get("lord_house") or 0)
    p = away.get("promise") or "ordinary"
    rahu = bool(occ & NODES)
    stay = p in ("holds", "available") or rahu or (lord_h in (1, 4, 7, 10) and p != "thinner")
    visit = p in ("ordinary", "careful") and not rahu
    if p == "thinner" and not rahu:
        return "home", "Staying near the birth place is louder", "The 12th is thin without a far stamp. Home flavour stays on Property (D4)."
    if stay and rahu:
        return "stay", "A longer stay away can show", "Rahu/Ketu on the 12th. Far flavour — not a visa or a country."
    if stay:
        return "stay", "A longer chapter away can show", "The 12th is backed in D1 or D9. Capacity, not an immigration date."
    if visit:
        return "visit", "Shorter visits away are louder than a long stay", "The 12th is ordinary. Long travel still uses the 9th as flavour."
    return "mixed", "Visits and a stay can both show", "Away and home both have a say. Not a pin code."


def _spend(away: dict) -> tuple[str, str, str]:
    p = away.get("promise") or "ordinary"
    d1_h = int(away["d1"].get("lord_house") or 0)
    leak = p in ("careful", "thinner") or d1_h in DUSTHANA
    why = "The 12th is also expenses. Flavour of leak, not a rupee figure. Not financial advice."
    if leak:
        return "careful", "Being away can thin the store", why
    return "ordinary", "No loud leak stamp on the away house", why


def build_foreign_sitting(natal_chart: dict, d9_asc: dict, d9_pos: dict, topics: list[dict]) -> dict:
    away = _row(topics, "h12")
    travel = _row(topics, "h9")
    st_id, st_en, st_why = _stay(natal_chart, d9_pos, d9_asc, away)
    sp_id, sp_en, sp_why = _spend(away)
    answers = [
        {
            "id": "away",
            "question": "Will I live away from my birth place?",
            "tone": away["promise"],
            "answer": AWAY[away["promise"]],
            "why": away["d1"]["line"] + " " + away["d9"]["line"] + " " + away["cross"]["line"],
        },
        {
            "id": "stay",
            "question": "A long stay, or shorter visits?",
            "tone": st_id,
            "answer": st_en,
            "why": st_why,
        },
        {
            "id": "travel",
            "question": "Will long travel show?",
            "tone": travel["promise"],
            "answer": {
                "holds": "Long travel can show",
                "available": "Long travel can show, with some strain",
                "ordinary": "Long travel is possible in ordinary measure",
                "careful": "Long travel asks for extra patience",
                "thinner": "The long-travel house is thin",
            }[travel["promise"]],
            "why": "The 9th is long travel flavour. Father stays on Parents. Not a country or a ticket date.",
        },
        {
            "id": "spend",
            "question": "Will going away cost me?",
            "tone": sp_id,
            "answer": sp_en,
            "why": sp_why,
        },
    ]
    answers = finish(answers, {
        "away": "This is the 12th in the birth chart, confirmed in the union chart’s 12th. Not a visa or a country.",
        "stay": "Stay versus visits is flavour. Home versus away is also on Property.",
        "travel": "Long travel is flavour from the 9th. Father stays on Parents.",
        "spend": "Expenses of being away. Flavour, not a rupee figure.",
    })
    return {
        "answers": answers,
        "stay": st_id,
        "limit": (
            "Natal capacity first. Dasha says when an away chapter can show. "
            "No country name, no visa, not legal or financial advice. Home is Property (D4). "
            "D9 7th is Union, never this tab."
        ),
    }
