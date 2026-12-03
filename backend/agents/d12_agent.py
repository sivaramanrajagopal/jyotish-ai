"""D1 + D12 Dwadasamsa parents and lineage."""

from __future__ import annotations

from agents.classical.facts import planet_natures
from agents.d7.children import _layer
from agents.d12.dwadasamsa import build_dwadasamsa_from_natal
from agents.d12.parents import build_parents
from agents.d12.sitting import build_parent_sitting
from agents.d12.timing import build_parents_gochara, build_parents_timing
from agents.sitting_qa import brief_meaning, stamp_when
from dasha_core import find_current_dasha_bhukti
from time_utils import today_ist

DISCLAIMER = (
    "Traditional Jyotish notes on parents and lineage from D1 and D12 Dwadasamsa. "
    "Not medical or legal advice. No lifespan, no will, no rupee figure, no curse stamp. No 0–100 score."
)

ASK_PROMPT = (
    "In sitting language: mother, father, closeness, support from parents, "
    "family roof or own roof, which parent’s side is louder, "
    "unfinished family duty on mother’s and father’s sides, lineage, "
    "and which dasha can ripen a parent chapter. Traditional Jyotish only."
)


def compute_d12_analysis(natal_chart: dict, timing_years: int = 90) -> dict:
    d12_asc, d12_pos = build_dwadasamsa_from_natal(natal_chart)
    topics = build_parents(natal_chart, d12_asc, d12_pos)
    sit = build_parent_sitting(natal_chart, d12_asc, d12_pos, topics)
    extra = ["Moon", "Sun", d12_asc.get("sign_lord") or ""]
    timing = build_parents_timing(natal_chart, topics, d12_asc, extra, years=timing_years)
    gochara = build_parents_gochara(natal_chart, topics, d12_asc)

    birth = natal_chart.get("birth_data") or {}
    pp = natal_chart.get("planet_positions") or {}
    moon = float((pp.get("Moon") or {}).get("longitude") or 0)
    dob = str(birth.get("dob") or "")
    today = today_ist()
    moment = __import__("datetime").datetime(today.year, today.month, today.day, 12, 0)
    _, mahadasha, _bhuktis, bhukti = find_current_dasha_bhukti(moon, dob, moment) if dob else (
        None, {"planet": ""}, [], {"planet": "", "start": moment, "end": moment}
    )

    natures = planet_natures(d12_pos)
    lagna_layer = _layer(
        1, d12_pos, int(d12_asc["sign_index"]), natures, None,
        natal_positions=pp, chart="D12",
    )
    current = [row for row in timing if row["start"] <= today.isoformat() <= row["end"]]
    upcoming = [row for row in timing if row["start"] > today.isoformat()][:6]
    stamp_when(
        sit, current, upcoming,
        question="When will parent matters show?",
        empty="No strong parent dasha is listed in this window",
        default_say="A parent chapter can show.",
    )
    mother = next((r for r in sit["answers"] if r.get("id") == "mother"), None)
    father = next((r for r in sit["answers"] if r.get("id") == "father"), None)
    extra = " ".join(p for p in [
        mother.get("answer") if mother else "",
        father.get("answer") if father else "",
    ] if p)
    meaning = {
        "en": brief_meaning(
            chart="parents chart (D12)",
            sign=d12_asc["sign"],
            lord=d12_asc["sign_lord"],
            answers=sit["answers"],
            extra=extra,
        ),
        "ask_prompt": ASK_PROMPT,
    }

    return {
        "disclaimer": DISCLAIMER,
        "summary": {
            "d12_lagna": d12_asc["sign"],
            "d12_lagna_lord": d12_asc["sign_lord"],
            "maha_dasa": mahadasha["planet"],
            "bhukti": bhukti["planet"],
            "dasa_period": f"{bhukti['start'].strftime('%Y-%m-%d')} → {bhukti['end'].strftime('%Y-%m-%d')}" if dob else "",
        },
        "dwadasamsa_ascendant": d12_asc,
        "dwadasamsa_positions": d12_pos,
        "lagna": lagna_layer,
        "topics": topics,
        "sitting": sit,
        "meaning": meaning,
        "hero": {"headline": f"D12 {d12_asc['sign']} · {d12_asc['sign_lord']}"},
        "timing": {
            "current": current,
            "upcoming": upcoming,
            "all": [r for r in timing if r.get("in_window")],
        },
        "gochara": gochara,
        "highlight_d1": [4, 9],
        "highlight_d12": [1, 4, 9],
        "legend": [
            {"id": "holds", "title": "Supported", "body": "A benefic or Jupiter backs that parent house, or the D1 lord sits well in D12."},
            {"id": "available", "title": "Some support", "body": "A helpful link is there, with a weaker layer still in view."},
            {"id": "ordinary", "title": "Ordinary", "body": "Neither strongly backed nor clearly blocked."},
            {"id": "careful", "title": "Extra care", "body": "Delay or extra effort with that parent. Not a medical or legal no."},
            {"id": "thinner", "title": "Weaker promise", "body": "Both D1 and D12 are afflicted without a D12 kendra/trikona rescue."},
            {"id": "mixed", "title": "Busy chapter", "body": "Rahu/Ketu, or mother and father both. Handle with care. Natal story stays."},
        ],
        "layers": {
            "promise": "Left chart is D1 only. Right chart is D12 only. Fruit does not move with this year.",
            "clock": "Natal first. The list is when a parent chapter can show. Busy = extra care. The sky this month is weather only.",
        },
    }


def d12_context_for_narrator(natal_chart: dict) -> str:
    try:
        data = compute_d12_analysis(natal_chart)
    except Exception:
        return ""
    s = data["summary"]
    lines = [
        "=== Parents (D1 + D12 Dwadasamsa) ===",
        f"DISCLAIMER: {DISCLAIMER}",
        f"D12 Lagna: {s['d12_lagna']} lord {s['d12_lagna_lord']}",
        f"Dasa: {s['maha_dasa']}–{s['bhukti']} ({s['dasa_period']})",
        "Moon karaka for mother, Sun for father. No lifespan. No will. No 0-100 score.",
    ]
    if data.get("meaning", {}).get("en"):
        lines.append("For the native: " + data["meaning"]["en"])
    for row in (data.get("sitting") or {}).get("answers") or []:
        lines.append(f"Q {row['question']} → {row['answer']}. {row['why']}")
    for row in data.get("topics") or []:
        lines.append(
            f"• {row['label']} [{row['promise']}]: D1 H{row['d1_house']} / D12 H{row['d12_house']}. "
            f"{row['fruit']} {row['d1']['line']} {row['d12']['line']}"
        )
    go = data.get("gochara") or {}
    if go.get("line_en"):
        lines.append("Gochara: " + go["line_en"])
    cur = (data.get("timing") or {}).get("current") or []
    if cur:
        c = cur[0]
        lines.append(f"Active: {c['label']} {c['start']} → {c['end']} · {c['topics_en']}")
    return "\n".join(lines)
