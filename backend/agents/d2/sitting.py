"""Client questions on D2: savings, gains, hold vs show, family vs self, sudden.

Not financial advice. No rupee figure.
"""

from __future__ import annotations

from agents.bhavat_bhavam.core import lord_of_house, planets_in_house
from agents.d6.shashthamsa import build_shashthamsa_from_natal
from agents.d6.themes import house_snapshot
from agents.sitting_qa import finish

DUSTHANA = frozenset({6, 8, 12})
NODES = frozenset({"Rahu", "Ketu"})
RANK = {"holds": 4, "available": 3, "ordinary": 2, "careful": 1, "thinner": 0}

SAVE = {
    "holds": "Money can be held in this life",
    "available": "Savings can build, with some leak still in the room",
    "ordinary": "Savings are possible in ordinary measure",
    "careful": "Holding money asks for patience",
    "thinner": "The savings house is thin",
}
GAINS = {
    "holds": "Gains and inflows can show",
    "available": "Inflows can show, with some strain",
    "ordinary": "Gains are possible in ordinary measure",
    "careful": "Gains ask for extra effort",
    "thinner": "The gains house is thin",
}


def _row(topics: list[dict], tid: str) -> dict:
    return next(r for r in topics if r["id"] == tid)


def _style(d2_asc: dict, hora: dict) -> tuple[str, str, str]:
    sun = d2_asc.get("sign") == "Leo"
    p = hora["promise"]
    if sun:
        en = "Visible wealth flavour — money that shows"
        why = "D2 rises in Leo (Sun hora). Display and inflow. Holding still needs the 2nd."
        tone = "show"
    else:
        en = "Steady holding flavour — money that stays"
        why = "D2 rises in Cancer (Moon hora). Store and family store. Gains still need the 11th."
        tone = "hold"
    if p in ("careful", "thinner"):
        en = en + ", with extra care"
        tone = "careful"
    return tone, en, why


def _source(natal_chart: dict, save: dict, gains: dict) -> tuple[str, str, str]:
    pp = natal_chart.get("planet_positions") or {}
    d1_asc = int((natal_chart.get("ascendant") or {}).get("sign_index") or 0)
    ninth = lord_of_house(d1_asc, 9)
    second = lord_of_house(d1_asc, 2)
    tenth = lord_of_house(d1_asc, 10)
    h9 = int((pp.get(ninth) or {}).get("house") or 0)
    h10 = int((pp.get(tenth) or {}).get("house") or 0)
    h2l = int(save["d1"].get("lord_house") or 0)
    fam = RANK.get(save["promise"], 2)
    self_ = RANK.get(gains["promise"], 2)
    notes = []
    if h9 in (2, 11) or h2l == 9:
        fam += 1
        notes.append("9th links a money house")
    if h10 in (2, 11) or second and int((pp.get(second) or {}).get("house") or 0) == 10:
        self_ += 1
        notes.append("10th links a money house")
    why = "; ".join(notes) if notes else "Read the 2nd as store, the 11th as inflow."
    why += " Flavour only. No rupee figure."
    if fam >= self_ + 1 and fam >= 3:
        return "family", "Family store / given money can show", why
    if self_ >= fam + 1 and self_ >= 3:
        return "self", "Self-earned inflow is the louder story", why
    return "both", "Family store and self-earned inflow can both show", why


def _flow(natal_chart: dict, d2_pos: dict, d2_asc: dict, save: dict, gains: dict) -> tuple[str, str, str]:
    pp = natal_chart.get("planet_positions") or {}
    d1_asc = int((natal_chart.get("ascendant") or {}).get("sign_index") or 0)
    d2_idx = int(d2_asc.get("sign_index") or 0)
    occ = (
        planets_in_house(pp, d1_asc, 2)
        + planets_in_house(pp, d1_asc, 11)
        + planets_in_house(d2_pos, d2_idx, 2)
        + planets_in_house(d2_pos, d2_idx, 11)
    )
    eighth = lord_of_house(d1_asc, 8)
    h8 = int((pp.get(eighth) or {}).get("house") or 0)
    sudden = bool(set(occ) & NODES) or h8 in (2, 11) or int(save["d1"].get("lord_house") or 0) == 8
    if sudden:
        return "sudden", "Some money can arrive in a jump, not only drop by drop", "Rahu/Ketu or the 8th touches a money house. Sudden flavour — still not a lottery as fact."
    return "steady", "Money is more drop by drop than a jump", "No loud 8th or node stamp on the money houses."


def _career(natal_chart: dict, gains: dict) -> tuple[str, str, str]:
    pp = natal_chart.get("planet_positions") or {}
    d1_asc = int((natal_chart.get("ascendant") or {}).get("sign_index") or 0)
    tenth = lord_of_house(d1_asc, 10)
    second = lord_of_house(d1_asc, 2)
    eleventh = lord_of_house(d1_asc, 11)
    h10 = int((pp.get(tenth) or {}).get("house") or 0)
    h2 = int((pp.get(second) or {}).get("house") or 0)
    h11 = int((pp.get(eleventh) or {}).get("house") or 0)
    linked = h10 in (2, 11) or h2 == 10 or h11 == 10
    g = RANK.get(gains["promise"], 2)
    why = (
        f"D1 10th lord {tenth} in H{h10}. 2nd lord in H{h2}. 11th lord in H{h11}. "
        "Money from work, not a job title. Profession type stays on Career."
    )
    if linked and g >= 3:
        return "holds", "Work can feed the store", why
    if h10 in DUSTHANA:
        return "careful", "Work money asks for extra effort", why
    if linked or g >= 3:
        return "available", "Work can add to the store, with some strain", why
    return "ordinary", "Work can add to the store in ordinary measure", why


def _debt(natal_chart: dict) -> tuple[str, str, str]:
    pp = natal_chart.get("planet_positions") or {}
    d1_asc = int((natal_chart.get("ascendant") or {}).get("sign_index") or 0)
    d6_asc, d6_pos = build_shashthamsa_from_natal(natal_chart)
    d1_6 = house_snapshot(pp, d1_asc, 6)
    d1_2 = house_snapshot(pp, d1_asc, 2)
    d6_6 = house_snapshot(d6_pos, int(d6_asc.get("sign_index") or 0), 6)
    leak = d1_6["lord_house"] in (2, 11) or d1_2["lord_house"] == 6
    loud = d1_6["malefic_here"] or d6_6["malefic_here"] or d1_6["lord_in_dusthana"]
    why = (
        f"{d1_6['sign']} 6th lord {d1_6['lord']} in H{d1_6['lord_house']}. "
        f"D6 6th {d6_6['sign']} occupants {', '.join(d6_6['occupants']) or 'empty'}. "
        "Flavour only. Not financial advice. The fight itself stays on Ripu (D6)."
    )
    if leak and loud:
        return "careful", "Loans and dues can show, and can touch the store", why
    if leak or loud:
        return "available", "Dues can appear; they can be worked through", why
    return "ordinary", "The debt house is quieter", why


def build_wealth_sitting(
    natal_chart: dict,
    d2_asc: dict,
    d2_pos: dict,
    topics: list[dict],
    indu: dict | None,
) -> dict:
    save = _row(topics, "h2")
    gains = _row(topics, "h11")
    hora = _row(topics, "hora_lagna")
    st_id, st_en, st_why = _style(d2_asc, hora)
    src_id, src_en, src_why = _source(natal_chart, save, gains)
    fl_id, fl_en, fl_why = _flow(natal_chart, d2_pos, d2_asc, save, gains)
    cr_id, cr_en, cr_why = _career(natal_chart, gains)
    db_id, db_en, db_why = _debt(natal_chart)

    answers = [
        {
            "id": "save",
            "question": "Will I have money I can hold?",
            "tone": save["promise"],
            "answer": SAVE[save["promise"]],
            "why": save["d1"]["line"] + " " + save["d2"]["line"] + " " + save["cross"]["line"],
        },
        {
            "id": "gains",
            "question": "Will income and gains come?",
            "tone": gains["promise"],
            "answer": GAINS[gains["promise"]],
            "why": gains["d1"]["line"] + " " + gains["d2"]["line"] + " " + gains["cross"]["line"],
        },
        {
            "id": "style",
            "question": "Steady store, or money that shows?",
            "tone": st_id,
            "answer": st_en,
            "why": st_why,
        },
        {
            "id": "source",
            "question": "Family money or self-earned?",
            "tone": src_id,
            "answer": src_en,
            "why": src_why,
        },
        {
            "id": "flow",
            "question": "Steady inflow, or sudden jumps?",
            "tone": fl_id,
            "answer": fl_en,
            "why": fl_why,
        },
        {
            "id": "career",
            "question": "Will work and career bring money?",
            "tone": cr_id,
            "answer": cr_en,
            "why": cr_why,
        },
        {
            "id": "debt",
            "question": "Will I have loans or dues?",
            "tone": db_id,
            "answer": db_en,
            "why": db_why,
        },
    ]
    if indu and indu.get("sign"):
        answers.append({
            "id": "indu",
            "question": "What does the fortune sign add?",
            "tone": "ordinary",
            "answer": (
                f"Fortune sign {indu.get('sign')} (lord {indu.get('lord')}). "
                f"{indu.get('verdict') or 'See My Chart for periods.'}"
            ),
            "why": (indu.get("line") or "") + " Full fortune periods stay on My Chart.",
        })
    answers = finish(answers, {
        "save": "This is the savings house in the birth chart, confirmed in the wealth chart. Capacity, not a rupee figure.",
        "gains": "This is the gains house — inflows. Capacity, not a salary.",
        "style": "Moon hora is a store. Sun hora is money that shows. Flavour, not a rupee figure.",
        "career": "Money from work, not a job title. Profession type stays on Career.",
        "debt": "Flavour of dues, not a loan amount. The fight itself stays on Ripu.",
        "indu": "The fortune sign is a clock for luck periods. Full periods stay on My Chart.",
    })
    return {
        "answers": answers,
        "limit": (
            "Natal capacity first. Dasha says when a money chapter can show. "
            "No rupee figure, not financial advice. Job title stays on Career. The obstacle fight stays on Ripu."
        ),
    }
