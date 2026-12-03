"""D1 + D4 Chaturthamsa home, land, inner peace."""

from __future__ import annotations

from agents.classical.facts import planet_natures
from agents.d4.chaturthamsa import build_chaturthamsa_from_natal
from agents.d4.property import build_property
from agents.d4.settlement import build_settlement
from agents.d4.timing import build_property_gochara, build_property_timing
from agents.d7.children import _layer
from agents.sitting_qa import brief_meaning, stamp_when
from dasha_core import find_current_dasha_bhukti
from time_utils import today_ist

DISCLAIMER = (
    "Traditional Jyotish notes on home, land, and inner peace from D1 and D4 Chaturthamsa. "
    "Not legal or real-estate advice. Does not name a country or count title deeds. "
    "Mother is on Parents (D12). Vehicles are on Vehicles (D16). No 0–100 score."
)

ASK_PROMPT = (
    "In plain language: natal promise for a home; own or rent; land or built house; "
    "one place or more; homeland or away; direction not a country; which dasha can ripen a buy or move. "
    "Mother is D12. Traditional Jyotish only — not legal advice."
)


def compute_d4_analysis(natal_chart: dict, timing_years: int = 90) -> dict:
    d4_asc, d4_pos = build_chaturthamsa_from_natal(natal_chart)
    topics = build_property(natal_chart, d4_asc, d4_pos)
    settle = build_settlement(natal_chart, d4_asc, d4_pos, topics[0])
    extra = ["Moon", "Mars", d4_asc.get("sign_lord") or ""]
    timing = build_property_timing(natal_chart, topics, d4_asc, extra, years=timing_years)
    gochara = build_property_gochara(natal_chart, topics, d4_asc)

    birth = natal_chart.get("birth_data") or {}
    pp = natal_chart.get("planet_positions") or {}
    moon = float((pp.get("Moon") or {}).get("longitude") or 0)
    dob = str(birth.get("dob") or "")
    today = today_ist()
    moment = __import__("datetime").datetime(today.year, today.month, today.day, 12, 0)
    _, mahadasha, _bhuktis, bhukti = find_current_dasha_bhukti(moon, dob, moment) if dob else (
        None, {"planet": ""}, [], {"planet": "", "start": moment, "end": moment}
    )

    natures = planet_natures(d4_pos)
    lagna_layer = _layer(
        1, d4_pos, int(d4_asc["sign_index"]), natures, None,
        natal_positions=pp, chart="D4",
    )
    current = [row for row in timing if row["start"] <= today.isoformat() <= row["end"]]
    upcoming = [row for row in timing if row["start"] > today.isoformat()][:6]
    stamp_when(
        settle, current, upcoming,
        question="Which period can I buy or move?",
        empty="No strong home dasha is listed in this window",
        default_say="A home chapter can show.",
    )

    meaning = {
        "en": brief_meaning(
            chart="home chart (D4)",
            sign=d4_asc["sign"],
            lord=d4_asc["sign_lord"],
            answers=settle["answers"],
            extra=f"{topics[0]['label']}: {topics[0]['read_en']}. Inner peace: {topics[1]['read_en']}. Mother is on the Parents (D12) tab.",
        ),
        "ask_prompt": ASK_PROMPT,
    }

    return {
        "disclaimer": DISCLAIMER,
        "summary": {
            "d4_lagna": d4_asc["sign"],
            "d4_lagna_lord": d4_asc["sign_lord"],
            "maha_dasa": mahadasha["planet"],
            "bhukti": bhukti["planet"],
            "dasa_period": f"{bhukti['start'].strftime('%Y-%m-%d')} → {bhukti['end'].strftime('%Y-%m-%d')}" if dob else "",
        },
        "chaturthamsa_ascendant": d4_asc,
        "chaturthamsa_positions": d4_pos,
        "lagna": lagna_layer,
        "topics": topics,
        "settlement": settle,
        "meaning": meaning,
        "hero": {"headline": f"D4 {d4_asc['sign']} · {d4_asc['sign_lord']}"},
        "timing": {
            "current": current,
            "upcoming": upcoming,
            "all": [r for r in timing if r.get("in_window")],
        },
        "gochara": gochara,
        "highlight_d1": [4],
        "highlight_d4": [1, 4],
        "legend": [
            {"id": "holds", "title": "Supported", "body": "A benefic or Jupiter backs the home house, or the D1 lord sits well in D4."},
            {"id": "available", "title": "Some support", "body": "A helpful link is there, with a weaker layer still in view."},
            {"id": "ordinary", "title": "Ordinary", "body": "Neither strongly backed nor clearly blocked."},
            {"id": "careful", "title": "Extra care", "body": "Delay or extra effort on home or land. Not legal advice."},
            {"id": "thinner", "title": "Weaker promise", "body": "Both D1 and D4 are afflicted without a D4 kendra/trikona rescue."},
            {"id": "mixed", "title": "Busy chapter", "body": "Rahu/Ketu, or more than one home theme. Handle with care. Natal story stays."},
        ],
        "layers": {
            "promise": "Left chart is D1 only. Right chart is D4 only. Fruit does not move with this year.",
            "clock": "Natal first. The list is when a buy or move can show. Busy = extra care. The sky this month is weather only.",
        },
    }


def d4_context_for_narrator(natal_chart: dict) -> str:
    try:
        data = compute_d4_analysis(natal_chart)
    except Exception:
        return ""
    s = data["summary"]
    lines = [
        "=== Property (D1 + D4 Chaturthamsa) ===",
        f"DISCLAIMER: {DISCLAIMER}",
        f"D4 Lagna: {s['d4_lagna']} lord {s['d4_lagna_lord']}",
        f"Dasa: {s['maha_dasa']}–{s['bhukti']} ({s['dasa_period']})",
        "Mother is D12. Cars are not this tab. No country name. No deed count. No 0-100 score.",
    ]
    if data.get("meaning", {}).get("en"):
        lines.append("For the native: " + data["meaning"]["en"])
    for row in (data.get("settlement") or {}).get("answers") or []:
        lines.append(f"Q {row['question']} → {row['answer']}. {row['why']}")
    for row in data.get("topics") or []:
        lines.append(
            f"• {row['label']} [{row['promise']}]: D1 H{row['d1_house']} / D4 H{row['d4_house']}. "
            f"{row['fruit']} {row['d1']['line']} {row['d4']['line']}"
        )
    go = data.get("gochara") or {}
    if go.get("line_en"):
        lines.append("Gochara: " + go["line_en"])
    cur = (data.get("timing") or {}).get("current") or []
    if cur:
        c = cur[0]
        lines.append(f"Active: {c['label']} {c['start']} → {c['end']} · {c['topics_en']}")
    return "\n".join(lines)
