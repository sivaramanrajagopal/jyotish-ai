"""Client questions on D12: mother, father, bond, support, roof, lineage.

Sitting language. No lifespan, no rupee figure, no legal heir.
"""

from __future__ import annotations

from agents.bhavat_bhavam.core import lord_of_house, planets_in_house
from agents.sitting_qa import finish

DUSTHANA = frozenset({6, 8, 12})
KENDRA = frozenset({1, 4, 7, 10})
NODES = frozenset({"Rahu", "Ketu"})
RANK = {"holds": 4, "available": 3, "ordinary": 2, "careful": 1, "thinner": 0}

MOTHER = {
    "holds": ("warm", "Mother’s presence is a real strength here"),
    "available": ("help", "Mother’s house has help, with some strain still in the room"),
    "ordinary": ("workable", "Mother’s house is workable — a life with her, without a loud yes or no"),
    "careful": ("patience", "Mother’s house asks for patience; care may come with delay or duty"),
    "thinner": ("load", "Mother’s house is thin; you may carry more of the load"),
}
FATHER = {
    "holds": ("warm", "Father’s guidance is a real strength here"),
    "available": ("help", "Father’s house has help, with some strain still in the room"),
    "ordinary": ("workable", "Father’s house is workable — a life with him, without a loud yes or no"),
    "careful": ("patience", "Father’s house asks for patience; guidance may come with delay or duty"),
    "thinner": ("load", "Father’s house is thin; you may walk more of the path yourself"),
}
LINEAGE = {
    "holds": ("roots", "Family roots hold; you can stand in that line with some ease"),
    "available": ("roots", "Family roots are there, with a knot still to work"),
    "ordinary": ("roots", "Lineage is a family story you live inside"),
    "careful": ("roots", "Family line asks for extra care; honour comes with effort"),
    "thinner": ("roots", "The ancestral field is thin; you may found more than you inherit"),
}


def _row(topics: list[dict], tid: str) -> dict:
    return next(r for r in topics if r["id"] == tid)


def _bond(mother: dict, father: dict) -> tuple[str, str, str]:
    rm, rf = RANK.get(mother["promise"], 2), RANK.get(father["promise"], 2)
    m_dust = int(mother["d1"].get("lord_house") or 0) in DUSTHANA and int(mother["d12"].get("lord_house") or 0) in DUSTHANA
    f_dust = int(father["d1"].get("lord_house") or 0) in DUSTHANA and int(father["d12"].get("lord_house") or 0) in DUSTHANA
    papa = bool(mother["d1"].get("papakartari") or mother["d12"].get("papakartari") or father["d1"].get("papakartari") or father["d12"].get("papakartari"))
    if rm >= 3 and rf >= 3:
        return "close", "You can sit close to both parents", "Both parent houses are backed. Warmth and access are in the chart."
    if m_dust and f_dust:
        return "duty", "Love is there, with more duty than ease", "Both 4th and 9th lords sit in difficult houses in D1 and D12. Closeness takes work."
    if papa or rm <= 1 or rf <= 1:
        who = "mother" if rm < rf else "father" if rf < rm else "one parent"
        return "mixed", f"Closer to one, more effort with {who}", "One parent house is easier than the other. Bond is real; it is uneven."
    return "mixed", "Bond is mixed — warmth and distance can both show", "The 4th and 9th are ordinary. Some years feel close, some years feel formal."


def _support(mother: dict, father: dict) -> tuple[str, str, str]:
    top = max(RANK.get(mother["promise"], 2), RANK.get(father["promise"], 2))
    if top >= 3:
        return "backed", "Parents can back you — home, counsel, a door opened", "A strong 4th or 9th means help can arrive. How much rupees is outside this chart."
    if top == 2:
        return "ordinary", "Help from parents is possible, in ordinary measure", "Neither house shouts. Support may be practical more than lavish."
    if top == 1:
        return "effort", "Support comes after effort, or later than you hoped", "A parent house is under strain. Help may arrive with conditions or delay."
    return "own", "You stand more on your own while still honouring them", "Both parent houses are thin. The chart still asks respect; it does not promise a cushion."


def _roof(natal_chart: dict, d12_asc: dict, d12_pos: dict, mother: dict) -> tuple[str, str, str]:
    pp = natal_chart.get("planet_positions") or {}
    d1_asc = int((natal_chart.get("ascendant") or {}).get("sign_index") or 0)
    d12_idx = int(d12_asc.get("sign_index") or 0)
    d1_lord_h = int(mother["d1"].get("lord_house") or 0)
    d12_lord_h = int(mother["d12"].get("lord_house") or 0)
    twelfth = lord_of_house(d1_asc, 12)
    d1_4 = planets_in_house(pp, d1_asc, 4)
    d12_4 = planets_in_house(d12_pos, d12_idx, 4)
    away = d1_lord_h == 12 or d12_lord_h == 12 or twelfth in d1_4 or twelfth in d12_4 or "Rahu" in d1_4 or "Rahu" in d12_4
    rooted = d1_lord_h in KENDRA or d12_lord_h in {1, 4} or d1_lord_h in {1, 2, 4}
    if away and rooted:
        return "mixed", "Time under the family roof, and time on your own", "The 4th is rooted and also tied to the 12th. Both chapters can show in one life."
    if away:
        return "own", "Your own roof is the stronger story", "The 4th leans to the 12th. Living apart from the parental home is the main reading."
    if rooted:
        return "family", "The family roof stays in the story", "The 4th is held. Years with parents, or a home they help hold, are in the promise."
    return "mixed", "Family roof and own roof can both show", "The 4th is quiet. A spell with them, a spell on your own — both fit."


def _side_load(row: dict, karaka: str, pp: dict, d12_pos: dict) -> tuple[int, list[str]]:
    score = 0
    notes: list[str] = []
    if row["promise"] in ("careful", "thinner"):
        score += 2
        notes.append("this parent house is under strain")
    d1h = int(row["d1"].get("lord_house") or 0)
    d12h = int(row["d12"].get("lord_house") or 0)
    if d1h in DUSTHANA:
        score += 1
        notes.append(f"D1 lord sits in house {d1h}")
    if d12h in DUSTHANA:
        score += 1
        notes.append(f"D12 lord sits in house {d12h}")
    if row["d1"].get("papakartari") or row["d12"].get("papakartari"):
        score += 1
        notes.append("malefics hem this house")
    occ = set(row["d1"].get("occupants") or []) | set(row["d12"].get("occupants") or [])
    nodes = occ & NODES
    if nodes:
        score += 2
        notes.append(" and ".join(sorted(nodes)) + " sit in this house")
    kh1 = int((pp.get(karaka) or {}).get("house") or 0)
    kh12 = int((d12_pos.get(karaka) or {}).get("house") or 0)
    if kh1 in DUSTHANA or kh12 in DUSTHANA:
        score += 1
        notes.append(f"{karaka} sits in a difficult house")
    return score, notes


def _duty(natal_chart: dict, d12_pos: dict, mother: dict, father: dict, lineage: dict) -> tuple[str, str, str]:
    pp = natal_chart.get("planet_positions") or {}
    m_sc, m_notes = _side_load(mother, "Moon", pp, d12_pos)
    f_sc, f_notes = _side_load(father, "Sun", pp, d12_pos)
    knot = bool(lineage["d12"].get("papakartari") or lineage["promise"] in ("careful", "thinner"))
    if knot:
        m_sc += 1
        f_sc += 1
    asks_m, asks_f = m_sc >= 3, f_sc >= 3
    why_bits = []
    if m_notes:
        why_bits.append("Mother: " + "; ".join(m_notes) + ".")
    if f_notes:
        why_bits.append("Father: " + "; ".join(f_notes) + ".")
    if knot:
        why_bits.append("D12 lagna carries a knot in the family line.")
    why = " ".join(why_bits) or "The 4th and 9th are quiet on this point."
    if asks_m and asks_f:
        return "both", "Both sides ask for work — mother’s line and father’s line", why
    if asks_m:
        return "mother", "Mother’s side asks more of you", why
    if asks_f:
        return "father", "Father’s side asks more of you", why
    if knot:
        return "knot", "A knot in the family line, without a loud maternal or paternal stamp", why
    return "quiet", "The parental field is quiet; duty is the usual kind", why


def _stronger(mother: dict, father: dict) -> tuple[str, str, str]:
    rm, rf = RANK.get(mother["promise"], 2), RANK.get(father["promise"], 2)
    if rm > rf:
        return "mother", "Mother’s side speaks louder in this chart", MOTHER[mother["promise"]][1] + " Father’s house is quieter. Louder means influence in the life."
    if rf > rm:
        return "father", "Father’s side speaks louder in this chart", FATHER[father["promise"]][1] + " Mother’s house is quieter. Louder means influence in the life."
    return "even", "Mother and father stand even in this chart", "The 4th and 9th carry similar weight. Each parent is a chapter."


def build_parent_sitting(
    natal_chart: dict,
    d12_asc: dict,
    d12_pos: dict,
    topics: list[dict],
) -> dict:
    mother = _row(topics, "h4")
    father = _row(topics, "h9")
    lineage = _row(topics, "lineage")
    m_id, m_en = MOTHER[mother["promise"]]
    f_id, f_en = FATHER[father["promise"]]
    l_id, l_en = LINEAGE[lineage["promise"]]
    bond_id, bond_en, bond_why = _bond(mother, father)
    sup_id, sup_en, sup_why = _support(mother, father)
    roof_id, roof_en, roof_why = _roof(natal_chart, d12_asc, d12_pos, mother)
    who_id, who_en, who_why = _stronger(mother, father)
    duty_id, duty_en, duty_why = _duty(natal_chart, d12_pos, mother, father, lineage)

    answers = [
        {
            "id": "mother",
            "question": "What does the chart say about mother?",
            "tone": mother["promise"],
            "answer": m_en,
            "why": mother["d1"]["line"] + " " + mother["d12"]["line"] + " " + mother["cross"]["line"],
        },
        {
            "id": "father",
            "question": "What does the chart say about father?",
            "tone": father["promise"],
            "answer": f_en,
            "why": father["d1"]["line"] + " " + father["d12"]["line"] + " " + father["cross"]["line"],
        },
        {
            "id": "bond",
            "question": "Will I be close to mother and father?",
            "tone": bond_id,
            "answer": bond_en,
            "why": bond_why,
        },
        {
            "id": "support",
            "question": "Will parents support me — home, money, guidance?",
            "tone": sup_id,
            "answer": sup_en,
            "why": sup_why,
        },
        {
            "id": "roof",
            "question": "Will I live with parents, or on my own?",
            "tone": roof_id,
            "answer": roof_en,
            "why": roof_why,
        },
        {
            "id": "stronger",
            "question": "Which side is stronger — mother or father?",
            "tone": who_id,
            "answer": who_en,
            "why": who_why,
        },
        {
            "id": "duty",
            "question": "Is there unfinished family duty — mother’s side and father’s side?",
            "tone": duty_id,
            "answer": duty_en,
            "why": duty_why,
        },
        {
            "id": "lineage",
            "question": "What about lineage and family roots?",
            "tone": lineage["promise"],
            "answer": l_en,
            "why": lineage["d12"]["line"] + " " + lineage["cross"]["line"],
        },
    ]
    answers = finish(answers, {
        "mother": "Moon and the 4th house speak for mother. Not a lifespan.",
        "father": "Sun and the 9th house speak for father. Not a lifespan.",
        "bond": "Closeness is flavour from both parent houses. Not a family verdict.",
        "support": "Support is flavour — home, money, guidance. Not a rupee figure.",
        "roof": "Living with parents versus on your own is flavour, not a lease.",
        "stronger": "Which parent house is louder. Not a favourite as fact.",
        "duty": "Unfinished family duty is flavour. Not a curse stamp.",
        "lineage": "The parents-chart lagna is lineage. Not caste or a family tree as fact.",
    })
    return {
        "mother": m_id,
        "father": f_id,
        "bond": bond_id,
        "support": sup_id,
        "roof": roof_id,
        "stronger": who_id,
        "duty": duty_id,
        "lineage": l_id,
        "answers": answers,
        "limit": (
            "Natal story first. Dasha says when a parent chapter can ripen. "
            "No lifespan, no will, no rupee figure, no curse stamp."
        ),
    }
