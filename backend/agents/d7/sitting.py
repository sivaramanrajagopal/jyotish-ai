"""Client questions on D7: child, count, twins flavour, effort, sphuta, honour.

Sitting language. No IVF, no due date, no child-sex as fact, no mantra-as-cure.
D7 7th is the 2nd child, never marriage.
"""

from __future__ import annotations

from agents.natal_agent import SIGNS
from agents.sitting_qa import finish

RANK = {"holds": 4, "available": 3, "ordinary": 2, "careful": 1, "thinner": 0}
DUAL = frozenset({2, 5, 8, 11})  # Gemini, Virgo, Sagittarius, Pisces

HAVE = {
    "holds": "A child can show in this life",
    "available": "A child can show, with some strain still in the room",
    "ordinary": "A child is possible",
    "careful": "A child asks for patience; delay can show",
    "thinner": "The first-child house is thin",
}

SPUTA = {
    "holds": "The capacity point holds",
    "ordinary": "The capacity point is mixed",
    "thinner": "The capacity point is thin",
}


def _count(kids: list[dict]) -> tuple[str, str, str]:
    r = [RANK.get(k["promise"], 2) for k in kids[:3]]
    while len(r) < 3:
        r.append(0)
    r1, r2, r3 = r
    if r2 >= 3 and r3 >= 2:
        return "more", "More than one child can show", "The 2nd and 3rd child houses carry weight. That is flavour, not a hospital count."
    if r2 >= 3:
        return "two", "A second child can show", "The 2nd-child house (D7 7th) is backed. D7 7th is never marriage."
    if r1 >= 3:
        return "one", "One main child is the honest reading", "The first-child house is backed; later houses are quieter."
    return "quiet", "The count is quiet — do not force a number", "Later child houses are not loud. Wait on dasha rather than counting births."


def _twins(natal_chart: dict, d7_asc: dict, first: dict) -> tuple[str, str, str]:
    d1_asc = int((natal_chart.get("ascendant") or {}).get("sign_index") or 0)
    d7_idx = int(d7_asc.get("sign_index") or 0)
    d1_sign = (d1_asc + int(first["d1_house"]) - 1) % 12
    d7_sign = (d7_idx + int(first["d7_house"]) - 1) % 12
    dual_d1 = d1_sign in DUAL
    dual_d7 = d7_sign in DUAL
    occ1 = list(first["d1"].get("occupants") or [])
    occ7 = list(first["d7"].get("occupants") or [])
    packed_d1 = len(occ1) >= 2
    packed_d7 = len(occ7) >= 2
    bits = [
        f"D1 {first['d1_house']} is {SIGNS[d1_sign]}"
        + (" with " + ", ".join(occ1) if occ1 else ", empty"),
        f"D7 {first['d7_house']} is {SIGNS[d7_sign]}"
        + (" with " + ", ".join(occ7) if occ7 else ", empty"),
    ]
    why = ". ".join(bits) + ". Twin flavour is a maybe. Do not promise a twin birth."
    strong = (dual_d1 and packed_d1) or (dual_d7 and packed_d7)
    hint = dual_d1 or dual_d7 or packed_d1 or packed_d7
    if strong:
        return "flavour", "Twin flavour can show; do not treat it as a fact", why
    if hint:
        return "hint", "A quiet twin hint only", why
    return "single", "The first-child house reads as one at a time", why


def _effort(first: dict) -> tuple[str, str, str]:
    p = first["promise"]
    papa = bool(first["d1"].get("papakartari") or first["d7"].get("papakartari"))
    if p in ("careful", "thinner") or papa:
        return "patience", "This chapter asks for patience", "Delay or extra care on the first-child house. That is Jyotish timing, not a medical plan."
    if p == "ordinary":
        return "usual", "Usual effort, usual wait", "The house is workable. Life still asks time; the chart does not name a clinic."
    return "ease", "The path can be simpler than fear says", "The first-child house is backed. Effort still belongs to life, not to a prescription."


def _sphuta_line(sphutas: dict) -> tuple[str, str, str]:
    shown = sphutas.get("shown") or []
    if not shown:
        return "skip", "The capacity point is not listed for this gender setting", "Beeja for a male chart, Kshetra for a female chart."
    tones = [row.get("tone") or "ordinary" for row in shown]
    if all(t == "holds" for t in tones):
        tone, en = "holds", SPUTA["holds"]
    elif any(t == "thinner" for t in tones):
        tone, en = "thinner", SPUTA["thinner"]
    else:
        tone, en = "ordinary", SPUTA["ordinary"]
    bits = []
    for row in shown:
        name = "Beeja" if row["id"] == "beeja" else "Kshetra"
        bits.append(f"{name} in {row.get('sign')}, Navamsa {row.get('navamsa')}.")
    return tone, en, " ".join(bits) + " A Jyotish point, not a lab test."


def _honour() -> tuple[str, str, str]:
    return (
        "honour",
        "Honour Jupiter and the child house; wait on a child dasha",
        "Light, prayer, and patience in an open child chapter. No mantra as a cure, no medical parihara.",
    )


def build_child_sitting(
    natal_chart: dict,
    d7_asc: dict,
    children: list[dict],
    sphutas: dict,
) -> dict:
    first = children[0]
    have_en = HAVE[first["promise"]]
    count_id, count_en, count_why = _count(children)
    twin_id, twin_en, twin_why = _twins(natal_chart, d7_asc, first)
    effort_id, effort_en, effort_why = _effort(first)
    sp_id, sp_en, sp_why = _sphuta_line(sphutas)
    hon_id, hon_en, hon_why = _honour()

    answers = [
        {
            "id": "have",
            "question": "Will I have a child?",
            "tone": first["promise"],
            "answer": have_en,
            "why": first["d1"]["line"] + " " + first["d7"]["line"] + " " + first["cross"]["line"],
        },
        {
            "id": "count",
            "question": "One child, two, or more?",
            "tone": count_id,
            "answer": count_en,
            "why": count_why,
        },
        {
            "id": "twins",
            "question": "Twins?",
            "tone": twin_id,
            "answer": twin_en,
            "why": twin_why,
        },
        {
            "id": "effort",
            "question": "Will it take extra effort?",
            "tone": effort_id,
            "answer": effort_en,
            "why": effort_why,
        },
        {
            "id": "sphuta",
            "question": "Is the child-capacity point strong?",
            "tone": sp_id,
            "answer": sp_en,
            "why": sp_why,
        },
        {
            "id": "honour",
            "question": "Any remedies?",
            "tone": hon_id,
            "answer": hon_en,
            "why": hon_why,
        },
    ]
    answers = finish(answers, {
        "have": "This is the children house in the birth chart, confirmed in the children chart. Not a due date.",
        "count": "One or more is flavour, not a headcount or a medical plan.",
        "twins": "Twin flavour only. Not a medical prediction.",
        "effort": "Patience in the children house. Not IVF as fact.",
        "sphuta": "A traditional fertility point, not a medical test.",
        "honour": "Respect for Jupiter in this chart. Not a mantra-as-cure.",
    })
    return {
        "have": first["promise"],
        "count": count_id,
        "twins": twin_id,
        "effort": effort_id,
        "answers": answers,
        "limit": (
            "Natal story first. Dasha says when a child chapter can show. "
            "No due date, no IVF, no child-sex as fact. D7 7th is the 2nd child."
        ),
    }
