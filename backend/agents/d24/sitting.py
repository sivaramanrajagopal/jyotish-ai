"""Client questions on D24: education, school vs higher, kind, away, exam vs subject.

Not a pass mark or university name. The paper fight is D6.
"""

from __future__ import annotations

from agents.bhavat_bhavam.core import planets_in_house
from agents.sitting_qa import finish

RANK = {"holds": 4, "available": 3, "ordinary": 2, "careful": 1, "thinner": 0}
HAVE = {
    "holds": "Learning can show in this life",
    "available": "Learning can show, with some strain",
    "ordinary": "Learning is possible in ordinary measure",
    "careful": "Studies ask for extra patience",
    "thinner": "The learning house is thin",
}
NODES = frozenset({"Rahu", "Ketu"})


def _row(topics: list[dict], tid: str) -> dict:
    return next(r for r in topics if r["id"] == tid)


def _best(school: dict, mind: dict, high: dict) -> dict:
    return max((school, mind, high), key=lambda r: RANK.get(r["promise"], 0))


def _level(school: dict, high: dict) -> tuple[str, str, str]:
    s, h = RANK.get(school["promise"], 2), RANK.get(high["promise"], 2)
    why = f"Schooling 4th [{school['promise']}]. Higher 9th [{high['promise']}]. Flavour of the path, not a degree name."
    if h >= s + 1 and h >= 3:
        return "higher", "Higher study flavour is louder", why
    if s >= h + 1 and s >= 3:
        return "school", "Schooling flavour is louder than higher vidya", why
    if s >= 3 and h >= 3:
        return "both", "Schooling and higher study can both show", why
    return "mixed", "Learning can show in ordinary measure at both layers", why


def _kind(natal_chart: dict, d24_pos: dict, d24_asc: dict) -> tuple[str, str, str]:
    pp = natal_chart.get("planet_positions") or {}
    d1_asc = int((natal_chart.get("ascendant") or {}).get("sign_index") or 0)
    d24_idx = int(d24_asc.get("sign_index") or 0)
    occ = (
        planets_in_house(pp, d1_asc, 4)
        + planets_in_house(pp, d1_asc, 5)
        + planets_in_house(pp, d1_asc, 9)
        + planets_in_house(d24_pos, d24_idx, 4)
        + planets_in_house(d24_pos, d24_idx, 5)
        + planets_in_house(d24_pos, d24_idx, 9)
    )
    tech = any(p in occ for p in ("Mercury", "Mars", "Saturn"))
    letters = any(p in occ for p in ("Jupiter", "Venus", "Moon"))
    why = f"Learning-house occupants {', '.join(dict.fromkeys(occ)) or 'empty'}. Flavour of the subject, not a course name."
    if tech and letters:
        return "both", "Technical and letters can both show", why
    if tech:
        return "tech", "Technical / applied flavour is louder", why
    if letters:
        return "letters", "Letters, teaching, or dharma-study flavour is louder", why
    return "plain", "No loud technical vs letters stamp", why


def _far(natal_chart: dict, d24_pos: dict, d24_asc: dict) -> tuple[str, str, str]:
    pp = natal_chart.get("planet_positions") or {}
    d1_asc = int((natal_chart.get("ascendant") or {}).get("sign_index") or 0)
    d24_idx = int(d24_asc.get("sign_index") or 0)
    occ = (
        planets_in_house(pp, d1_asc, 4)
        + planets_in_house(pp, d1_asc, 9)
        + planets_in_house(d24_pos, d24_idx, 4)
        + planets_in_house(d24_pos, d24_idx, 9)
        + planets_in_house(d24_pos, d24_idx, 12)
    )
    twelfth = planets_in_house(pp, d1_asc, 12)
    away = bool(set(occ) & NODES) or bool(set(twelfth) & NODES) or any(
        int((pp.get(p) or {}).get("house") or 0) == 12 for p in ("Mercury", "Jupiter")
    )
    why = "12th or Rahu/Ketu on a learning house. Away flavour — not a country name."
    if away:
        return "away", "Study away from the birth place can show", why
    return "home", "Study near home is the quieter default", "No loud 12th or node stamp on the learning houses."


def build_study_sitting(
    natal_chart: dict,
    d24_asc: dict,
    d24_pos: dict,
    topics: list[dict],
) -> dict:
    school = _row(topics, "h4")
    mind = _row(topics, "h5")
    high = _row(topics, "h9")
    best = _best(school, mind, high)
    lv_id, lv_en, lv_why = _level(school, high)
    k_id, k_en, k_why = _kind(natal_chart, d24_pos, d24_asc)
    f_id, f_en, f_why = _far(natal_chart, d24_pos, d24_asc)
    answers = [
        {
            "id": "have",
            "question": "Will I get an education?",
            "tone": best["promise"],
            "answer": HAVE[best["promise"]],
            "why": best["d1"]["line"] + " " + best["varga"]["line"] + " " + best["cross"]["line"],
        },
        {
            "id": "level",
            "question": "Schooling, or higher studies?",
            "tone": lv_id,
            "answer": lv_en,
            "why": lv_why,
        },
        {
            "id": "kind",
            "question": "Technical, or letters and teaching?",
            "tone": k_id,
            "answer": k_en,
            "why": k_why,
        },
        {
            "id": "far",
            "question": "Study near home, or away?",
            "tone": f_id,
            "answer": f_en,
            "why": f_why,
        },
        {
            "id": "contest",
            "question": "Will I clear the exam?",
            "tone": "ordinary",
            "answer": "This chart is the subject. The paper fight is Ripu (D6)",
            "why": "D24 is what is learned. D6 is defeating a rival or clearing a paper. Not a pass mark here.",
        },
    ]
    answers = finish(answers, {
        "have": "This is the learning house in the birth chart, confirmed in the education chart. Not a degree name.",
        "level": "School versus higher study is flavour. Not a university name.",
        "kind": "Technical versus letters is flavour from Mercury, Mars, Jupiter, and Venus.",
        "far": "Study near home versus away is flavour. Not a campus as fact.",
        "contest": "This chart is the subject. The paper fight stays on Ripu. Not a pass mark.",
    })
    return {
        "answers": answers,
        "limit": (
            "Natal capacity first. Dasha says when a study chapter can show. "
            "Not a pass mark, university name, or rank. The contest is Ripu (D6)."
        ),
    }
