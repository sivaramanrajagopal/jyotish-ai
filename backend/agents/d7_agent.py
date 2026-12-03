"""D1 + D7 children (Putra). D7 7th is the 2nd child, never marriage."""

from __future__ import annotations

from agents.classical.facts import planet_natures
from agents.d7.children import _layer, build_children
from agents.d7.saptamsa import build_saptamsa_from_natal, child_houses
from agents.d7.sitting import build_child_sitting
from agents.d7.sphuta import build_sphutas
from agents.d7.timing import build_children_gochara, build_children_timing, reproductive_span
from agents.sitting_qa import brief_meaning, stamp_when
from dasha_core import find_current_dasha_bhukti
from time_utils import today_ist

DISCLAIMER = (
    "Traditional Jyotish notes on children from D1 and D7 Saptamsa. "
    "Not a medical or fertility diagnosis. No due date, no IVF, no child-sex as fact. "
    "D7 7th is the 2nd child, never marriage."
)

ASK_PROMPT = (
    "In sitting language: will a child show; one or more; twin flavour; extra effort; "
    "capacity point; honour Jupiter; which dasha can open a child chapter. "
    "D7 7th is the 2nd child. Traditional Jyotish only — not medical advice."
)


def _gender(chart: dict) -> str:
    raw = str((chart.get("birth_data") or {}).get("gender") or "male").lower()
    return raw if raw in ("male", "female", "other") else "male"


def compute_d7_analysis(natal_chart: dict, timing_years: int = 90, gender: str | None = None) -> dict:
    gender = (gender or "").lower()
    if gender not in ("male", "female", "other"):
        gender = _gender(natal_chart)
    birth = natal_chart.get("birth_data") or {}
    birth["gender"] = gender
    natal_chart = dict(natal_chart)
    natal_chart["birth_data"] = birth

    d7_asc, d7_pos = build_saptamsa_from_natal(natal_chart)
    children = build_children(natal_chart, d7_asc, d7_pos)
    sphutas = build_sphutas(natal_chart, gender)
    sit = build_child_sitting(natal_chart, d7_asc, children, sphutas)
    timing = build_children_timing(natal_chart, children, d7_asc, d7_pos, gender, years=timing_years)
    gochara = build_children_gochara(natal_chart, children, d7_asc, d7_pos)

    moon = float((natal_chart.get("planet_positions") or {})["Moon"]["longitude"])
    dob = str(birth.get("dob") or "")
    today = today_ist()
    moment = __import__("datetime").datetime(today.year, today.month, today.day, 12, 0)
    _, mahadasha, _bhuktis, bhukti = find_current_dasha_bhukti(moon, dob, moment) if dob else (None, {"planet": ""}, [], {"planet": "", "start": moment, "end": moment})
    maha = mahadasha["planet"]
    ad = bhukti["planet"]

    d7_idx = int(d7_asc["sign_index"])
    natures = planet_natures(d7_pos)
    lagna_layer = _layer(
        1, d7_pos, d7_idx, natures, None,
        natal_positions=natal_chart.get("planet_positions") or {},
        chart="D7",
    )

    current = [row for row in timing if row["start"] <= today.isoformat() <= row["end"]]
    upcoming = [row for row in timing if row["start"] > today.isoformat() and row.get("in_window")][:6]
    windowed = [row for row in timing if row.get("in_window")]

    window = reproductive_span(natal_chart, gender)
    stamp_when(
        sit, current, upcoming,
        question="When will a child chapter show?",
        empty="No child dasha is listed in the years this tab uses",
        default_say="A child chapter can show.",
    )
    if not current and not upcoming:
        sit["answers"][-1]["why"] = window["line"]

    meaning = {
        "en": brief_meaning(
            chart="children chart (D7)",
            sign=d7_asc["sign"],
            lord=d7_asc["sign_lord"],
            answers=sit["answers"],
        ),
        "ask_prompt": ASK_PROMPT,
    }

    odd = bool(d7_asc["odd_lagna"])
    highlight_d7 = [h for _, _, h in child_houses(odd)[:3]]

    return {
        "disclaimer": DISCLAIMER,
        "summary": {
            "d7_lagna": d7_asc["sign"],
            "d7_lagna_lord": d7_asc["sign_lord"],
            "d7_odd": odd,
            "count": "forward from the 5th" if odd else "backward from the 9th",
            "gender": gender,
            "maha_dasa": maha,
            "bhukti": ad,
            "dasa_period": f"{bhukti['start'].strftime('%Y-%m-%d')} → {bhukti['end'].strftime('%Y-%m-%d')}" if dob else "",
            "window": window,
        },
        "saptamsa_ascendant": d7_asc,
        "saptamsa_positions": d7_pos,
        "sphutas": sphutas,
        "lagna": lagna_layer,
        "children": children,
        "sitting": sit,
        "meaning": meaning,
        "hero": {
            "headline": (
                f"D7 {d7_asc['sign']} · {d7_asc['sign_lord']} · "
                + ("odd lagna, 5-7-9" if odd else "even lagna, 9-7-5")
            ),
        },
        "timing": {
            "current": current,
            "upcoming": upcoming,
            "all": windowed,
        },
        "gochara": gochara,
        "highlight_d1": [5, 7, 9],
        "highlight_d7": highlight_d7,
        "legend": [
            {"id": "holds", "title": "Supported", "body": "A benefic or Jupiter backs that child house, or the D1 lord sits in a D7 kendra/trikona."},
            {"id": "available", "title": "Some support", "body": "A helpful link is there, with a weaker layer still in view."},
            {"id": "ordinary", "title": "Ordinary", "body": "Neither strongly backed nor clearly blocked."},
            {"id": "careful", "title": "Extra care", "body": "Delay or extra effort on that child house. Not a medical no, and not a 0–100 score."},
            {"id": "thinner", "title": "Weaker promise", "body": "Both D1 and D7 are afflicted without a D7 kendra/trikona rescue."},
            {"id": "mixed", "title": "Busy chapter", "body": "Rahu/Ketu, or more than one child house. Handle with care. Natal story stays."},
        ],
        "layers": {
            "promise": "Left chart is D1 only. Right chart is D7 only. Fruit does not move with this year.",
            "clock": "Natal first. The list is when a child chapter can show. Busy = extra care. The sky this month is weather only.",
        },
    }


def d7_context_for_narrator(natal_chart: dict) -> str:
    try:
        data = compute_d7_analysis(natal_chart)
    except Exception:
        return ""
    s = data["summary"]
    lines = [
        "=== Children (D1 + D7 Saptamsa) ===",
        f"DISCLAIMER: {DISCLAIMER}",
        f"D7 Lagna: {s['d7_lagna']} lord {s['d7_lagna_lord']} ({s['count']})",
        f"Gender: {s['gender']} · Dasa: {s['maha_dasa']}–{s['bhukti']} ({s['dasa_period']})",
        "D7 7th is the 2nd child, never marriage. No due date. No IVF. No 0-100 score.",
    ]
    if data.get("meaning", {}).get("en"):
        lines.append("For the native: " + data["meaning"]["en"])
    for row in (data.get("sitting") or {}).get("answers") or []:
        lines.append(f"Q {row['question']} → {row['answer']}. {row['why']}")
    for row in data.get("sphutas", {}).get("shown") or []:
        lines.append(f"Sphuta {row['id']}: {row['sign']} / D9 {row['navamsa']} · {row['fruit']}")
    for child in data.get("children") or []:
        if child["n"] > 3:
            continue
        lines.append(
            f"• {child['label']} [{child['promise']}]: D1 H{child['d1_house']} / D7 H{child['d7_house']}. "
            f"{child['fruit']} {child['d1']['line']} {child['d7']['line']}"
        )
    go = data.get("gochara") or {}
    if go.get("line_en"):
        lines.append("Gochara: " + go["line_en"])
    cur = (data.get("timing") or {}).get("current") or []
    if cur:
        c = cur[0]
        lines.append(f"Active: {c['label']} {c['start']} → {c['end']} · {c['children_en']}")
    return "\n".join(lines)
