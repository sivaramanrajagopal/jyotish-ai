"""D1 + D9 partnership (Navamsa). D7 7th is never marriage."""

from __future__ import annotations

from agents.classical.facts import planet_natures
from agents.d7.children import _layer
from agents.d9.navamsa import build_navamsa_from_natal
from agents.d9.sitting import build_union_sitting
from agents.d9.timing import build_union_gochara, build_union_timing, union_span
from agents.d9.union import build_union, karakas_for
from agents.sitting_qa import brief_meaning, stamp_when
from dasha_core import find_current_dasha_bhukti
from time_utils import today_ist

DISCLAIMER = (
    "Traditional Jyotish notes on partnership from D1 and D9 Navamsa. "
    "Not legal advice. No wedding date, no caste name. Windows from age 18. "
    "D7 7th is the 2nd child, never marriage."
)

ASK_PROMPT = (
    "In sitting language: will a partnership show; delay; kind of union; "
    "love, family-arranged, or across community; one or more; near or far; "
    "marriage planet; which dasha can open a union chapter. Age 18+. D7 7th is the 2nd child."
)


def _gender(chart: dict) -> str:
    raw = str((chart.get("birth_data") or {}).get("gender") or "male").lower()
    return raw if raw in ("male", "female", "other") else "male"


def compute_d9_analysis(natal_chart: dict, timing_years: int = 90, gender: str | None = None) -> dict:
    gender = (gender or "").lower()
    if gender not in ("male", "female", "other"):
        gender = _gender(natal_chart)
    birth = natal_chart.get("birth_data") or {}
    birth["gender"] = gender
    natal_chart = dict(natal_chart)
    natal_chart["birth_data"] = birth

    d9_asc, d9_pos = build_navamsa_from_natal(natal_chart)
    topics = build_union(natal_chart, d9_asc, d9_pos, gender)
    extra = karakas_for(gender)
    sit = build_union_sitting(natal_chart, d9_asc, d9_pos, topics, gender, extra)
    timing = build_union_timing(natal_chart, topics, d9_asc, extra, years=timing_years)
    gochara = build_union_gochara(natal_chart, topics, d9_asc)

    moon = float((natal_chart.get("planet_positions") or {})["Moon"]["longitude"])
    dob = str(birth.get("dob") or "")
    today = today_ist()
    moment = __import__("datetime").datetime(today.year, today.month, today.day, 12, 0)
    _, mahadasha, _bhuktis, bhukti = find_current_dasha_bhukti(moon, dob, moment) if dob else (
        None, {"planet": ""}, [], {"planet": "", "start": moment, "end": moment}
    )
    maha = mahadasha["planet"]
    ad = bhukti["planet"]

    d9_idx = int(d9_asc["sign_index"])
    natures = planet_natures(d9_pos)
    lagna_layer = _layer(
        1, d9_pos, d9_idx, natures, None,
        natal_positions=natal_chart.get("planet_positions") or {},
        chart="D9",
    )

    current = [row for row in timing if row["start"] <= today.isoformat() <= row["end"]]
    upcoming = [row for row in timing if row["start"] > today.isoformat()][:6]
    window = union_span(natal_chart)

    d1_sign = (natal_chart.get("ascendant") or {}).get("sign") or ""
    vargottama = d1_sign == d9_asc["sign"]
    stamp_when(
        sit, current, upcoming,
        question="When can a union chapter show?",
        empty="No union dasha is listed in this window",
        default_say="A union chapter can show.",
    )
    if not current and not upcoming:
        sit["answers"][-1]["why"] = window["line"]
    note = "D7 7th is the 2nd child, never marriage."
    if vargottama:
        note = f"Lagna is vargottama ({d1_sign} in D1 and D9). " + note
    meaning = {
        "en": brief_meaning(
            chart="union chart (D9)",
            sign=d9_asc["sign"],
            lord=d9_asc["sign_lord"],
            answers=sit["answers"],
            extra=note,
        ),
        "ask_prompt": ASK_PROMPT,
    }

    return {
        "disclaimer": DISCLAIMER,
        "summary": {
            "d9_lagna": d9_asc["sign"],
            "d9_lagna_lord": d9_asc["sign_lord"],
            "d1_lagna": d1_sign,
            "vargottama_lagna": vargottama,
            "gender": gender,
            "karakas": extra,
            "maha_dasa": maha,
            "bhukti": ad,
            "dasa_period": f"{bhukti['start'].strftime('%Y-%m-%d')} → {bhukti['end'].strftime('%Y-%m-%d')}" if dob else "",
            "window": window,
        },
        "navamsa_ascendant": d9_asc,
        "navamsa_positions": d9_pos,
        "lagna": lagna_layer,
        "topics": topics,
        "sitting": sit,
        "meaning": meaning,
        "hero": {
            "headline": (
                f"D9 {d9_asc['sign']} · {d9_asc['sign_lord']}"
                + (" · vargottama lagna" if vargottama else "")
            ),
        },
        "timing": {"current": current, "upcoming": upcoming, "all": timing},
        "gochara": gochara,
        "highlight_d1": [7],
        "highlight_d9": [1, 7],
        "legend": [
            {"id": "holds", "title": "Supported", "body": "A benefic or Jupiter backs the 7th, or the D1 lord sits in a D9 kendra/trikona."},
            {"id": "available", "title": "Some support", "body": "A helpful link is there, with a weaker layer still in view."},
            {"id": "ordinary", "title": "Ordinary", "body": "Neither strongly backed nor clearly blocked."},
            {"id": "careful", "title": "Extra care", "body": "Delay or extra effort on partnership. Not a legal no, and not a 0–100 score."},
            {"id": "thinner", "title": "Weaker promise", "body": "Both D1 and D9 are afflicted without a D9 kendra/trikona rescue."},
            {"id": "mixed", "title": "Busy chapter", "body": "Rahu/Ketu, or more than one union house. Handle with care. Natal story stays."},
        ],
        "layers": {
            "promise": "Left chart is D1 only. Right chart is D9 only. Fruit does not move with this year.",
            "clock": "Natal first. From age 18, the list is when a union chapter can show. Busy = extra care. The sky this month is weather only.",
        },
    }


def d9_context_for_narrator(natal_chart: dict) -> str:
    try:
        data = compute_d9_analysis(natal_chart)
    except Exception:
        return ""
    s = data["summary"]
    lines = [
        "=== Union (D1 + D9 Navamsa) ===",
        f"DISCLAIMER: {DISCLAIMER}",
        f"D9 Lagna: {s['d9_lagna']} lord {s['d9_lagna_lord']}",
        f"Gender: {s['gender']} · karaka {', '.join(s['karakas'])} · Dasa: {s['maha_dasa']}–{s['bhukti']}",
        "D7 7th is the 2nd child, never marriage. No wedding date. No caste name. No 0-100 score.",
    ]
    if data.get("meaning", {}).get("en"):
        lines.append("For the native: " + data["meaning"]["en"])
    for row in (data.get("sitting") or {}).get("answers") or []:
        lines.append(f"Q {row['question']} → {row['answer']}. {row['why']}")
    for row in data.get("topics") or []:
        lines.append(
            f"• {row['label']} [{row['promise']}]: D1 H{row['d1_house']} / D9 H{row['d9_house']}. "
            f"{row['fruit']} {row['d1']['line']} {row['d9']['line']}"
        )
    go = data.get("gochara") or {}
    if go.get("line_en"):
        lines.append("Gochara: " + go["line_en"])
    cur = (data.get("timing") or {}).get("current") or []
    if cur:
        c = cur[0]
        lines.append(f"Active: {c['label']} {c['start']} → {c['end']} · {c['topics_en']}")
    return "\n".join(lines)
