"""D1 + D24 Siddhamsa education."""

from __future__ import annotations

from agents.classical.facts import planet_natures
from agents.d24.siddhamsa import build_siddhamsa_from_natal
from agents.d24.sitting import build_study_sitting
from agents.d24.study import build_study
from agents.d7.children import _layer
from agents.varga_clock import build_varga_gochara, build_varga_timing
from agents.sitting_qa import brief_meaning, stamp_when
from dasha_core import find_current_dasha_bhukti
from time_utils import today_ist

DISCLAIMER = (
    "Traditional Jyotish notes on education from D1 and D24 Siddhamsa. "
    "Not a pass mark, university name, or rank. The paper fight is Ripu (D6). No 0–100 score."
)

ASK_PROMPT = (
    "In sitting language: will learning show; schooling vs higher study; technical vs letters; "
    "near home vs away; exam vs subject (D6 is the paper); which dasha can open a study chapter. "
    "Not a pass mark."
)

ABOUT = {
    "Schooling (4th)": "schooling",
    "Intellect (5th)": "intellect",
    "Higher study (9th)": "higher study",
    "Karaka": "learning",
}


def compute_d24_analysis(natal_chart: dict, timing_years: int = 90) -> dict:
    d24_asc, d24_pos = build_siddhamsa_from_natal(natal_chart)
    topics = build_study(natal_chart, d24_asc, d24_pos)
    extra = ["Mercury", "Jupiter", d24_asc.get("sign_lord") or ""]
    timing = build_varga_timing(
        natal_chart, topics, d24_asc, extra,
        tag="D24", house_key="d24_house", about_map=ABOUT, fallback="learning",
        say_open="This time is about {about}. The door is open for a study chapter.",
        say_busy="This time is about {about}. It can feel busy or unfinished. Handle with care.",
        years=timing_years,
    )
    gochara = build_varga_gochara(
        natal_chart, topics, d24_asc, house_key="d24_house", about_map=ABOUT,
        fallback="learning", quiet_line="The sky is quiet on learning houses this month.",
    )

    birth = natal_chart.get("birth_data") or {}
    pp = natal_chart.get("planet_positions") or {}
    moon = float((pp.get("Moon") or {}).get("longitude") or 0)
    dob = str(birth.get("dob") or "")
    today = today_ist()
    moment = __import__("datetime").datetime(today.year, today.month, today.day, 12, 0)
    _, mahadasha, _bhuktis, bhukti = find_current_dasha_bhukti(moon, dob, moment) if dob else (
        None, {"planet": ""}, [], {"planet": "", "start": moment, "end": moment}
    )

    natures = planet_natures(d24_pos)
    lagna_layer = _layer(
        1, d24_pos, int(d24_asc["sign_index"]), natures, None,
        natal_positions=pp, chart="D24",
    )
    current = [row for row in timing if row["start"] <= today.isoformat() <= row["end"]]
    upcoming = [row for row in timing if row["start"] > today.isoformat()][:6]
    sit = build_study_sitting(natal_chart, d24_asc, d24_pos, topics)
    stamp_when(
        sit, current, upcoming,
        question="When can a study chapter show?",
        empty="No study dasha is listed in this window",
        default_say="A study chapter can show.",
    )
    meaning = {
        "en": brief_meaning(
            chart="education chart (D24)",
            sign=d24_asc["sign"],
            lord=d24_asc["sign_lord"],
            answers=sit["answers"],
        ),
        "ask_prompt": ASK_PROMPT,
    }

    return {
        "disclaimer": DISCLAIMER,
        "summary": {
            "d24_lagna": d24_asc["sign"],
            "d24_lagna_lord": d24_asc["sign_lord"],
            "maha_dasa": mahadasha["planet"],
            "bhukti": bhukti["planet"],
            "dasa_period": f"{bhukti['start'].strftime('%Y-%m-%d')} → {bhukti['end'].strftime('%Y-%m-%d')}" if dob else "",
        },
        "siddhamsa_ascendant": d24_asc,
        "siddhamsa_positions": d24_pos,
        "lagna": lagna_layer,
        "topics": topics,
        "sitting": sit,
        "meaning": meaning,
        "hero": {"headline": f"D24 {d24_asc['sign']} · {d24_asc['sign_lord']}"},
        "timing": {"current": current, "upcoming": upcoming, "all": [r for r in timing if r.get("in_window")]},
        "gochara": gochara,
        "highlight_d1": [4, 5, 9],
        "highlight_d24": [1, 4, 5, 9],
        "legend": [
            {"id": "holds", "title": "Supported", "body": "A benefic or Jupiter backs that learning house, or the D1 lord sits well in D24."},
            {"id": "available", "title": "Some support", "body": "A helpful link is there, with a weaker layer still in view."},
            {"id": "ordinary", "title": "Ordinary", "body": "Neither strongly backed nor clearly blocked."},
            {"id": "careful", "title": "Extra care", "body": "Delay or extra effort. Not a pass mark."},
            {"id": "thinner", "title": "Weaker promise", "body": "Both layers are afflicted without a D24 kendra/trikona rescue."},
            {"id": "mixed", "title": "Busy chapter", "body": "Rahu/Ketu, or more than one learning house. Handle with care."},
        ],
        "layers": {
            "promise": "Left chart is D1 only. Right chart is D24 only. Fruit does not move with this year.",
            "clock": "Natal first. The list is when a study chapter can show. Busy = extra care. The sky this month is weather.",
        },
    }


def d24_context_for_narrator(natal_chart: dict) -> str:
    try:
        data = compute_d24_analysis(natal_chart)
    except Exception:
        return ""
    s = data["summary"]
    lines = [
        "=== Education (D1 + D24 Siddhamsa) ===",
        f"DISCLAIMER: {DISCLAIMER}",
        f"D24 Lagna: {s['d24_lagna']} lord {s['d24_lagna_lord']}",
        f"Dasa: {s['maha_dasa']}–{s['bhukti']}",
        "The paper fight is D6. No pass mark. No 0-100 score.",
    ]
    if data.get("meaning", {}).get("en"):
        lines.append("For the native: " + data["meaning"]["en"])
    for row in (data.get("sitting") or {}).get("answers") or []:
        lines.append(f"Q {row['question']} → {row['answer']}. {row['why']}")
    return "\n".join(lines)
