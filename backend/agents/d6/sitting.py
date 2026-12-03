"""Client questions on D6 Ripu: dues, opposition, contests, service, health-as-fight.

Not medical, legal, or exam advice. No court result, pass mark, or disease name.
"""

from __future__ import annotations

from agents.d6.themes import house_snapshot
from agents.sitting_qa import finish

DEBT = {
    "present": "Dues and paper fights can show",
    "mixed": "Dues and cases can appear, and can be worked through",
    "quiet": "The debt house is quieter",
}
ENEMIES = {
    "present": "Open opposition can show",
    "mixed": "Opposition can appear, and can be worked through",
    "quiet": "Open enemies are quieter",
}
EXAMS = {
    "present": "A contest or paper can show as a fight to clear",
    "mixed": "A contest can appear; work through it, do not treat this as a mark",
    "quiet": "The contest house is quieter",
}
SERVICE = {
    "present": "Daily work can feel like service under others",
    "mixed": "Service work can show, with strain",
    "quiet": "Service-under-others is quieter",
}
ILLNESS = {
    "present": "Health can show as a fight to work through",
    "mixed": "A health obstacle can be worked through",
    "quiet": "Health-as-a-fight is quieter",
}


def _row(themes: list[dict], tid: str) -> dict:
    return next(c for c in themes if c["id"] == tid)


def _why(card: dict, limit: str) -> str:
    return f"{card.get('d1') or ''} {card.get('d6') or ''} {limit}".strip()


def _store(d1_2: dict, d1_6: dict, d6_6: dict) -> tuple[str, str, str]:
    leak = d1_6["lord_house"] in (2, 11) or d1_2["lord_house"] == 6
    loud = d1_6["malefic_here"] or d6_6["malefic_here"]
    why = (
        f"D1 2nd {d1_2['sign']} lord {d1_2['lord']} in H{d1_2['lord_house']}. "
        f"D1 6th lord {d1_6['lord']} in H{d1_6['lord_house']}. "
        f"D6 6th occupants {', '.join(d6_6['occupants']) or 'empty'}. "
        "Flavour only. Not financial advice. Full store stays on Wealth."
    )
    if leak and loud:
        return "present", "Dues can touch the store", why
    if leak or loud:
        return "mixed", "The store can still hold while dues are worked through", why
    return "quiet", "Savings and dues are quieter as one story", why


def _job(d1_10: dict, d1_11: dict, d6_10: dict, service: dict) -> tuple[str, str, str]:
    linked = d1_10["lord_house"] in (2, 11, 6) or d1_11["lord_house"] == 10
    why = (
        f"D1 10th {d1_10['sign']} lord {d1_10['lord']} in H{d1_10['lord_house']}. "
        f"D1 11th lord {d1_11['lord']} in H{d1_11['lord_house']}. "
        f"D6 10th {d6_10['sign']} occupants {', '.join(d6_10['occupants']) or 'empty'}. "
        "Pay from work during a fight. Job title stays on Career."
    )
    if service["tone"] == "present" and linked:
        return "present", "A job can still pay, and it can feel like service", why
    if service["tone"] == "present" or linked:
        return "mixed", "Work can still pay while the fight is on", why
    return "quiet", "Service pay is quieter in this chart", why


def _who(d6_1: dict, d6_3: dict, d6_6: dict, d6_7: dict) -> tuple[str, str, str]:
    you = d6_1["malefic_here"]
    obstacle = d6_6["malefic_here"]
    other = bool(d6_7["occupants"])
    courage = bool(d6_3["occupants"])
    occ6 = ", ".join(d6_6["occupants"]) or "empty"
    occ1 = ", ".join(d6_1["occupants"]) or "empty"
    occ3 = ", ".join(d6_3["occupants"]) or "empty"
    occ7 = ", ".join(d6_7["occupants"]) or "empty"
    why = (
        f"D6 lagna occupants {occ1}. D6 6th {occ6}. D6 3rd {occ3} (fight back). "
        f"D6 7th {occ7} (other party in a contest, never marriage). Flavour of the fight, not a court result."
    )
    if obstacle and not you:
        return "you", "You can push through a contest", why
    if you and not obstacle:
        return "them", "The fight lands more on you", why
    if you and obstacle:
        return "busy", "Both sides are loud — a busy fight", why
    if courage:
        return "you", "You do fight back", why
    if other:
        return "mixed", "The other party is visible; work through with patience", why
    return "even", "Neither side is loud — work through with patience", why


def build_ripus_sitting(
    *,
    natal_chart: dict,
    themes: list[dict],
    d6_positions: dict,
    d6_asc_idx: int,
) -> dict:
    debt = _row(themes, "debt")
    enemies = _row(themes, "enemies")
    exams = _row(themes, "exams")
    service = _row(themes, "service")
    illness = _row(themes, "illness")
    pp = natal_chart.get("planet_positions") or {}
    d1_asc = int((natal_chart.get("ascendant") or {}).get("sign_index") or 0)
    d1_2 = house_snapshot(pp, d1_asc, 2)
    d1_6 = house_snapshot(pp, d1_asc, 6)
    d1_10 = house_snapshot(pp, d1_asc, 10)
    d1_11 = house_snapshot(pp, d1_asc, 11)
    d6_1 = house_snapshot(d6_positions, d6_asc_idx, 1)
    d6_3 = house_snapshot(d6_positions, d6_asc_idx, 3)
    d6_6 = house_snapshot(d6_positions, d6_asc_idx, 6)
    d6_7 = house_snapshot(d6_positions, d6_asc_idx, 7)
    d6_10 = house_snapshot(d6_positions, d6_asc_idx, 10)
    who_id, who_en, who_why = _who(d6_1, d6_3, d6_6, d6_7)
    st_id, st_en, st_why = _store(d1_2, d1_6, d6_6)
    jb_id, jb_en, jb_why = _job(d1_10, d1_11, d6_10, service)

    answers = [
        {
            "id": "debt",
            "question": "Will I have debt or a court case?",
            "tone": debt["tone"],
            "answer": DEBT[debt["tone"]],
            "why": _why(debt, "Flavour only. Not a court result."),
        },
        {
            "id": "store",
            "question": "Will dues eat my savings?",
            "tone": st_id,
            "answer": st_en,
            "why": st_why,
        },
        {
            "id": "career",
            "question": "Will a job still pay during a fight?",
            "tone": jb_id,
            "answer": jb_en,
            "why": jb_why,
        },
        {
            "id": "enemies",
            "question": "Will I have enemies or open opposition?",
            "tone": enemies["tone"],
            "answer": ENEMIES[enemies["tone"]],
            "why": _why(enemies, "Open opposition, not a named person."),
        },
        {
            "id": "who",
            "question": "Can I win — me or the other side?",
            "tone": who_id,
            "answer": who_en,
            "why": who_why,
        },
        {
            "id": "exams",
            "question": "Will I clear a competitive exam or contest?",
            "tone": exams["tone"],
            "answer": EXAMS[exams["tone"]],
            "why": _why(exams, "Facing a rival or paper — not a pass mark. Subject is Education (D24)."),
        },
        {
            "id": "service",
            "question": "Will I work under others, in service?",
            "tone": service["tone"],
            "answer": SERVICE[service["tone"]],
            "why": _why(service, "Profession type stays on Career."),
        },
        {
            "id": "illness",
            "question": "Will health come as an obstacle?",
            "tone": illness["tone"],
            "answer": ILLNESS[illness["tone"]],
            "why": _why(illness, "Body map: Health tab. Not a diagnosis. No disease name."),
        },
    ]
    answers = finish(answers, {
        "debt": "Paper fights and dues. Not a court result or a rupee figure.",
        "store": "Whether dues can touch the savings house. Flavour, not an amount.",
        "career": "Pay during a fight is flavour. Profession type stays on Career.",
        "enemies": "Open opposition. Not a named person or a lawsuit outcome.",
        "who": "Who looks louder in the contest houses. Not a court verdict.",
        "exams": "The paper fight. Subject of study stays on Education.",
        "service": "Daily work under others. Profession type stays on Career.",
        "illness": "Health as a fight, not a diagnosis. Body map stays on Health.",
    })
    return {
        "answers": answers,
        "limit": (
            "Natal capacity first. Dasha says when an obstacle chapter can show. "
            "Not medical, legal, or exam advice. No court result, pass mark, or disease name. "
            "D6 7th is the other party in a contest, never marriage. Body map is Health. Profession is Career."
        ),
    }
