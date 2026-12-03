"""Client questions on D9: union, delay, path, one or more, near or far.

Sitting language. No legal date, no caste name, no spouse job as fact.
D7 7th is never marriage.
"""

from __future__ import annotations

from agents.bhavat_bhavam.core import lord_of_house, planets_in_house
from agents.natal_agent import SIGNS
from agents.sitting_qa import finish

DUSTHANA = frozenset({6, 8, 12})
DUAL = frozenset({2, 5, 8, 11})
NODES = frozenset({"Rahu", "Ketu"})
RANK = {"holds": 4, "available": 3, "ordinary": 2, "careful": 1, "thinner": 0}

HAVE = {
    "holds": "A partnership can show in this life",
    "available": "A partnership can show, with some strain still in the room",
    "ordinary": "A partnership is possible",
    "careful": "A partnership asks for patience; delay can show",
    "thinner": "The union house is thin",
}


def _row(topics: list[dict], tid: str) -> dict | None:
    return next((r for r in topics if r["id"] == tid), None)


def _house_of(positions: dict, planet: str) -> int:
    return int((positions.get(planet) or {}).get("house") or 0)


def _delay(part: dict) -> tuple[str, str, str]:
    p = part["promise"]
    d1h = int(part["d1"].get("lord_house") or 0)
    d9h = int(part["d9"].get("lord_house") or 0)
    papa = bool(part["d1"].get("papakartari") or part["d9"].get("papakartari"))
    if p in ("careful", "thinner") or papa or d1h in DUSTHANA or d9h in DUSTHANA:
        return "wait", "The union can wait; delay is in the chart", "The 7th asks for time. Delay is not a legal no."
    if p == "ordinary":
        return "usual", "Usual wait, usual timing", "The 7th is workable. Life still asks time."
    return "sooner", "When a union dasha opens, the path can be simpler", "The 7th is backed. The clock still decides the year."


def _kind(part: dict, dharma: dict | None) -> tuple[str, str, str]:
    p = RANK.get(part["promise"], 2)
    d = RANK.get((dharma or {}).get("promise") or "ordinary", 2)
    if p >= 3 and d >= 3:
        return "bonded", "The union can feel bonded and backed", "Public 7th and inner D9 lagna both carry help."
    if p <= 1:
        return "duty", "The union can feel duty-heavy", "The 7th is under strain. Care and effort belong in the sitting."
    return "mixed", "The union can feel mixed — warmth and work together", "One layer is easier than the other."


def _count(natal_chart: dict, d9_asc: dict, part: dict) -> tuple[str, str, str]:
    d1_asc = int((natal_chart.get("ascendant") or {}).get("sign_index") or 0)
    d9_idx = int(d9_asc.get("sign_index") or 0)
    d1_7 = (d1_asc + 6) % 12
    d9_7 = (d9_idx + 6) % 12
    occ1 = list(part["d1"].get("occupants") or [])
    occ9 = list(part["d9"].get("occupants") or [])
    dual = d1_7 in DUAL or d9_7 in DUAL
    packed = len(occ1) >= 2 or len(occ9) >= 2
    if dual and packed:
        return "more", "More than one union can show as flavour", f"D1 7th is {SIGNS[d1_7]}; D9 7th is {SIGNS[d9_7]}. Dual or packed 7th is flavour, not a divorce paper."
    if dual or packed:
        return "hint", "A quiet hint of more than one chapter", "Do not sit this as two marriages as fact."
    return "one", "One main union is the honest reading", "The 7th is not packed. One partnership is the main story."


def _far(natal_chart: dict, d9_pos: dict, d9_asc: dict, part: dict) -> tuple[str, str, str]:
    pp = natal_chart.get("planet_positions") or {}
    d1_asc = int((natal_chart.get("ascendant") or {}).get("sign_index") or 0)
    d9_idx = int(d9_asc.get("sign_index") or 0)
    d1h = int(part["d1"].get("lord_house") or 0)
    d9h = int(part["d9"].get("lord_house") or 0)
    occ1 = planets_in_house(pp, d1_asc, 7)
    occ9 = planets_in_house(d9_pos, d9_idx, 7)
    twelfth = lord_of_house(d1_asc, 12)
    away = (
        d1h == 12 or d9h == 12
        or twelfth in occ1 or twelfth in occ9
        or "Rahu" in occ1 or "Rahu" in occ9
    )
    if away:
        return "away", "The partner can come from far, or the life together can be away", "The 7th is tied to the 12th or Rahu. Away flavour — not a country name."
    return "near", "A partner from the known world is the main reading", "The 7th is not tied to the 12th as the loud stamp."


def _path(natal_chart: dict, d9_pos: dict, d9_asc: dict, part: dict, karakas: list[str]) -> tuple[str, str, str]:
    pp = natal_chart.get("planet_positions") or {}
    d1_asc = int((natal_chart.get("ascendant") or {}).get("sign_index") or 0)
    d9_idx = int(d9_asc.get("sign_index") or 0)
    fifth = lord_of_house(d1_asc, 5)
    seventh = lord_of_house(d1_asc, 7)
    second = lord_of_house(d1_asc, 2)
    fourth = lord_of_house(d1_asc, 4)
    ninth = lord_of_house(d1_asc, 9)
    love = 0
    family = 0
    other = 0
    notes = []
    if _house_of(pp, fifth) == 7 or _house_of(d9_pos, fifth) == 7:
        love += 2
        notes.append("5th lord touches the 7th")
    if _house_of(pp, seventh) == 5 or _house_of(d9_pos, seventh) == 5:
        love += 2
        notes.append("7th lord sits in the 5th")
    for k in karakas:
        if _house_of(pp, k) == 5 or _house_of(d9_pos, k) == 5:
            love += 1
            notes.append(f"{k} sits in the 5th")
    occ5 = planets_in_house(pp, d1_asc, 5) + planets_in_house(d9_pos, d9_idx, 5)
    if "Rahu" in occ5:
        love += 1
        notes.append("Rahu in the 5th")
    for lord, label in ((second, "2nd"), (fourth, "4th"), (ninth, "9th")):
        if _house_of(pp, lord) == 7 or _house_of(d9_pos, lord) == 7:
            family += 2
            notes.append(f"{label} lord touches the 7th")
    if _house_of(pp, seventh) in (2, 4, 9) or _house_of(d9_pos, seventh) in (2, 4, 9):
        family += 2
        notes.append("7th lord sits in a family house")
    occ7 = list(part["d1"].get("occupants") or []) + list(part["d9"].get("occupants") or [])
    if "Jupiter" in occ7:
        family += 1
        notes.append("Jupiter on the 7th")
    if set(occ7) & NODES:
        other += 2
        notes.append("Rahu or Ketu on the 7th")
    if int(part["d1"].get("lord_house") or 0) == 12 or int(part["d9"].get("lord_house") or 0) == 12:
        other += 1
        notes.append("7th lord in the 12th")
    why = "; ".join(notes) if notes else "The 5th and family houses are quiet on this point."
    why += ". Flavour only. No caste name."
    if love >= family + 1 and love >= 2:
        ans = "Love flavour is stronger"
        tone = "love"
        if other >= 2:
            ans = "Love flavour, and the match may not follow the family pattern"
            tone = "love_other"
    elif family >= love + 1 and family >= 2:
        ans = "Family-arranged flavour is stronger"
        tone = "family"
        if other >= 2:
            ans = "Family path, with a partner unlike the usual circle"
            tone = "family_other"
    elif other >= 2:
        ans = "A union across community or far from the family pattern can show"
        tone = "other"
    elif love and family:
        ans = "Love and family path can both show"
        tone = "both"
    else:
        ans = "The path is mixed — love or family can both appear"
        tone = "both"
    return tone, ans, why


def _karaka_en(topics: list[dict], names: list[str]) -> tuple[str, str, str]:
    rows = [r for r in topics if r["id"].startswith("karaka_")]
    if not rows:
        return "ordinary", "The marriage planet is not listed", "Venus on a male chart, Mars on a female chart, both when Other."
    best = max(rows, key=lambda r: RANK.get(r["promise"], 2))
    label = " and ".join(names)
    p = best["promise"]
    en = {
        "holds": f"{label} holds as a strength",
        "available": f"{label} has help, with some strain",
        "ordinary": f"{label} is workable",
        "careful": f"{label} asks for patience",
        "thinner": f"{label} is thin",
    }[p]
    why = " ".join(r["d1"]["line"] + " " + r["d9"]["line"] for r in rows)
    return p, en, why


def build_union_sitting(
    natal_chart: dict,
    d9_asc: dict,
    d9_pos: dict,
    topics: list[dict],
    gender: str,
    karakas: list[str],
) -> dict:
    part = _row(topics, "partnership")
    dharma = _row(topics, "dharma")
    have_en = HAVE[part["promise"]]
    del_id, del_en, del_why = _delay(part)
    kind_id, kind_en, kind_why = _kind(part, dharma)
    count_id, count_en, count_why = _count(natal_chart, d9_asc, part)
    far_id, far_en, far_why = _far(natal_chart, d9_pos, d9_asc, part)
    path_id, path_en, path_why = _path(natal_chart, d9_pos, d9_asc, part, karakas)
    k_id, k_en, k_why = _karaka_en(topics, karakas)

    answers = [
        {
            "id": "have",
            "question": "Will I have a partnership?",
            "tone": part["promise"],
            "answer": have_en,
            "why": part["d1"]["line"] + " " + part["d9"]["line"] + " " + part["cross"]["line"],
        },
        {
            "id": "delay",
            "question": "Will it be delayed?",
            "tone": del_id,
            "answer": del_en,
            "why": del_why,
        },
        {
            "id": "kind",
            "question": "What kind of union?",
            "tone": kind_id,
            "answer": kind_en,
            "why": kind_why,
        },
        {
            "id": "path",
            "question": "Arranged, love, or a match across community?",
            "tone": path_id,
            "answer": path_en,
            "why": path_why,
        },
        {
            "id": "count",
            "question": "One marriage, or more than one can show?",
            "tone": count_id,
            "answer": count_en,
            "why": count_why,
        },
        {
            "id": "far",
            "question": "Partner from near or far?",
            "tone": far_id,
            "answer": far_en,
            "why": far_why,
        },
        {
            "id": "karaka",
            "question": "What does the marriage planet say?",
            "tone": k_id,
            "answer": k_en,
            "why": k_why,
        },
    ]
    answers = finish(answers, {
        "have": "This is the partnership house in the birth chart, confirmed in the union chart. Not a wedding date.",
        "delay": "Timing flavour, not a calendar delay as fact.",
        "kind": "Bonded versus duty is flavour. Not a legal form of marriage.",
        "path": "Path flavour only. Not a caste name.",
        "count": "One or more is flavour, not a count of ceremonies.",
        "far": "Near versus far is flavour. Not a country of the spouse.",
        "karaka": "The marriage planet is a flavour of the union, not a person as fact.",
    })
    return {
        "have": part["promise"],
        "path": path_id,
        "answers": answers,
        "limit": (
            "Natal story first. Dasha from age 18 says when a union chapter can show. "
            "No wedding date, no caste name, no legal yes or no. D7 7th is the 2nd child."
        ),
    }
