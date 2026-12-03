"""D1 12th + D9 12th away from home. Union stays on D9 7th."""

from __future__ import annotations

from agents.classical.facts import planet_natures
from agents.d7.children import _layer
from agents.d9.navamsa import build_navamsa_from_natal
from agents.foreign.away import build_away
from agents.foreign.sitting import build_foreign_sitting
from agents.sitting_qa import brief_meaning, stamp_when
from agents.varga_clock import build_varga_gochara, build_varga_timing
from dasha_core import find_current_dasha_bhukti
from time_utils import today_ist

DISCLAIMER = (
    "Traditional Jyotish notes on being away from D1 12th and D9 12th. "
    "Not a visa, country, or immigration result. Home is Property (D4). "
    "Partnership is Union (D9 7th). Father is Parents (D12). No 0–100 score."
)

ASK_PROMPT = (
    "In sitting language: live away from birth place; long stay vs visits; long travel; "
    "expenses of being away; which dasha can open an away chapter. No country name. Not a visa."
)

ABOUT = {
    "Away (12th)": "being away",
    "Long travel (9th)": "long travel",
    "Karaka": "being away",
}


def compute_foreign_analysis(natal_chart: dict, timing_years: int = 90) -> dict:
    d9_asc, d9_pos = build_navamsa_from_natal(natal_chart)
    topics = build_away(natal_chart, d9_asc, d9_pos)
    extra = ["Rahu", "Ketu", d9_asc.get("sign_lord") or ""]
    timing = build_varga_timing(
        natal_chart, topics, d9_asc, extra,
        tag="D9", house_key="d9_house", about_map=ABOUT, fallback="being away",
        say_open="This time is about {about}. The door is open for an away chapter.",
        say_busy="This time is about {about}. It can feel busy or unfinished. Handle with care.",
        years=timing_years,
    )
    gochara = build_varga_gochara(
        natal_chart, topics, d9_asc, house_key="d9_house", about_map=ABOUT,
        fallback="being away", quiet_line="The sky is quiet on away houses this month.",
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

    natures = planet_natures(d9_pos)
    lagna_layer = _layer(
        1, d9_pos, int(d9_asc["sign_index"]), natures, None,
        natal_positions=pp, chart="D9",
    )
    current = [row for row in timing if row["start"] <= today.isoformat() <= row["end"]]
    upcoming = [row for row in timing if row["start"] > today.isoformat()][:6]
    sit = build_foreign_sitting(natal_chart, d9_asc, d9_pos, topics)
    stamp_when(
        sit, current, upcoming,
        question="When can an away chapter show?",
        empty="No away dasha is listed in this window",
        default_say="An away chapter can show.",
    )
    meaning = {
        "en": brief_meaning(
            chart="away chart (D9 12th)",
            sign=d9_asc["sign"],
            lord=d9_asc["sign_lord"],
            answers=sit["answers"],
            extra="D9 7th is Union. Home is Property.",
        ),
        "ask_prompt": ASK_PROMPT,
    }

    return {
        "disclaimer": DISCLAIMER,
        "summary": {
            "d9_lagna": d9_asc["sign"],
            "d9_lagna_lord": d9_asc["sign_lord"],
            "maha_dasa": mahadasha["planet"],
            "bhukti": bhukti["planet"],
            "dasa_period": f"{bhukti['start'].strftime('%Y-%m-%d')} → {bhukti['end'].strftime('%Y-%m-%d')}" if dob else "",
        },
        "navamsa_ascendant": d9_asc,
        "navamsa_positions": d9_pos,
        "lagna": lagna_layer,
        "topics": topics,
        "sitting": sit,
        "meaning": meaning,
        "hero": {"headline": f"D9 12th · {d9_asc['sign']} · {d9_asc['sign_lord']}"},
        "timing": {"current": current, "upcoming": upcoming, "all": [r for r in timing if r.get("in_window")]},
        "gochara": gochara,
        "highlight_d1": [12],
        "highlight_d9": [12, 9],
        "legend": [
            {"id": "holds", "title": "Supported", "body": "A benefic or Jupiter backs the 12th, or the D1 lord sits well in D9."},
            {"id": "available", "title": "Some support", "body": "A helpful link is there, with a weaker layer still in view."},
            {"id": "ordinary", "title": "Ordinary", "body": "Neither strongly backed nor clearly blocked."},
            {"id": "careful", "title": "Extra care", "body": "Delay or extra effort on being away. Not a visa as fact."},
            {"id": "thinner", "title": "Weaker promise", "body": "Both D1 and D9 12th are afflicted without a D9 kendra/trikona rescue."},
            {"id": "mixed", "title": "Busy chapter", "body": "Rahu/Ketu, or away and travel both. Handle with care."},
        ],
        "layers": {
            "promise": "Left chart is D1 only. Right chart is D9 only. The 7th on this D9 is Union, not this tab.",
            "clock": "Natal first. The list is when an away chapter can show. Busy = extra care. The sky this month is weather.",
        },
    }


def foreign_context_for_narrator(natal_chart: dict) -> str:
    try:
        data = compute_foreign_analysis(natal_chart)
    except Exception:
        return ""
    s = data["summary"]
    lines = [
        "=== Away (D1 12th + D9 12th) ===",
        f"DISCLAIMER: {DISCLAIMER}",
        f"D9 Lagna: {s['d9_lagna']} lord {s['d9_lagna_lord']}",
        f"Dasa: {s['maha_dasa']}–{s['bhukti']}",
        "No visa, no country name. Home is D4. D9 7th is Union. No 0-100 score.",
    ]
    if data.get("meaning", {}).get("en"):
        lines.append("For the native: " + data["meaning"]["en"])
    for row in (data.get("sitting") or {}).get("answers") or []:
        lines.append(f"Q {row['question']} → {row['answer']}. {row['why']}")
    return "\n".join(lines)
