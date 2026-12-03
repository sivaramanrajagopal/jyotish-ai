"""D1 + D2 Hora wealth capacity, with a compact Indu snapshot. Indu tab on My Chart is unchanged."""

from __future__ import annotations

from agents.classical.facts import planet_natures
from agents.d2.hora import build_hora_from_natal, hora_lord
from agents.d2.sitting import build_wealth_sitting
from agents.d2.timing import build_wealth_gochara, build_wealth_timing
from agents.d2.wealth import build_wealth
from agents.d7.children import _layer
from agents.sitting_qa import brief_meaning, stamp_when
from dasha_core import find_current_dasha_bhukti
from time_utils import today_ist

DISCLAIMER = (
    "Traditional Jyotish notes on wealth capacity from D1 and D2 Hora. "
    "Not financial advice. No rupee figure. Indu periods stay on My Chart. No 0–100 score."
)

ASK_PROMPT = (
    "In sitting language: money I can hold; income and gains; steady store vs money that shows; "
    "family vs self-earned; steady vs sudden; money from work; loans or dues; Indu snapshot; "
    "which dasha can open a money chapter. Not financial advice."
)

PLANETS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]


def compute_d2_analysis(natal_chart: dict, timing_years: int = 90) -> dict:
    d2_asc, d2_pos = build_hora_from_natal(natal_chart)
    topics = build_wealth(natal_chart, d2_asc, d2_pos)

    pp = natal_chart.get("planet_positions") or {}
    sun_hora = []
    moon_hora = []
    for name in PLANETS:
        lon = (pp.get(name) or {}).get("longitude")
        if lon is None:
            continue
        (sun_hora if hora_lord(float(lon)) == "Sun" else moon_hora).append(name)

    indu = None
    try:
        from agents.indu_lagna_agent import compute_indu_lagna
        full = compute_indu_lagna(natal_chart, dasa_years=timing_years, transit_years=5)
        s = full.get("summary") or {}
        j = full.get("natal_judgment") or {}
        hero = full.get("hero") or {}
        indu = {
            "sign": s.get("indu_lagna") or "",
            "lord": s.get("indu_lord") or "",
            "verdict": s.get("natal_verdict_label") or "",
            "line": (j.get("summary") or ""),
            "hero": hero.get("headline") or hero.get("line") or "",
            "current": (full.get("current") or {}).get("dasa_bhukti") or [],
        }
    except Exception:
        indu = None

    extra = [d2_asc.get("sign_lord") or ""]
    if indu and indu.get("lord"):
        extra.append(indu["lord"])
    timing = build_wealth_timing(natal_chart, topics, d2_asc, extra, years=timing_years)
    gochara = build_wealth_gochara(natal_chart, topics, d2_asc)

    birth = natal_chart.get("birth_data") or {}
    moon = float((pp.get("Moon") or {}).get("longitude") or 0)
    dob = str(birth.get("dob") or "")
    today = today_ist()
    moment = __import__("datetime").datetime(today.year, today.month, today.day, 12, 0)
    _, mahadasha, _bhuktis, bhukti = find_current_dasha_bhukti(moon, dob, moment) if dob else (
        None, {"planet": ""}, [], {"planet": "", "start": moment, "end": moment}
    )

    natures = planet_natures(d2_pos)
    lagna_layer = _layer(
        1, d2_pos, int(d2_asc["sign_index"]), natures, None,
        natal_positions=pp, chart="D2",
    )
    current = [row for row in timing if row["start"] <= today.isoformat() <= row["end"]]
    upcoming = [row for row in timing if row["start"] > today.isoformat()][:6]
    hora_kind = "Sun hora (Leo)" if d2_asc.get("sign") == "Leo" else "Moon hora (Cancer)"
    sit = build_wealth_sitting(natal_chart, d2_asc, d2_pos, topics, indu)
    stamp_when(
        sit, current, upcoming,
        question="When can a money chapter show?",
        empty="No money dasha is listed in this window",
        default_say="A money chapter can show.",
    )
    meaning = {
        "en": brief_meaning(
            chart="wealth chart (D2)",
            sign=d2_asc["sign"],
            lord=d2_asc["sign_lord"],
            answers=sit["answers"],
            extra=f"{hora_kind}. Full fortune periods stay on My Chart.",
        ),
        "ask_prompt": ASK_PROMPT,
    }

    return {
        "disclaimer": DISCLAIMER,
        "summary": {
            "d2_lagna": d2_asc["sign"],
            "d2_lagna_lord": d2_asc["sign_lord"],
            "hora": hora_kind,
            "sun_hora": sun_hora,
            "moon_hora": moon_hora,
            "maha_dasa": mahadasha["planet"],
            "bhukti": bhukti["planet"],
            "dasa_period": f"{bhukti['start'].strftime('%Y-%m-%d')} → {bhukti['end'].strftime('%Y-%m-%d')}" if dob else "",
        },
        "hora_ascendant": d2_asc,
        "hora_positions": d2_pos,
        "lagna": lagna_layer,
        "topics": topics,
        "sitting": sit,
        "indu": indu,
        "meaning": meaning,
        "hero": {"headline": f"D2 {d2_asc['sign']} · {hora_kind}"},
        "timing": {"current": current, "upcoming": upcoming, "all": [r for r in timing if r.get("in_window")]},
        "gochara": gochara,
        "highlight_d1": [2, 11],
        "highlight_d2": [1, 2, 11],
        "legend": [
            {"id": "holds", "title": "Supported", "body": "A benefic or Jupiter backs that money house, or the D1 lord sits well in D2."},
            {"id": "available", "title": "Some support", "body": "A helpful link is there, with a weaker layer still in view."},
            {"id": "ordinary", "title": "Ordinary", "body": "Neither strongly backed nor clearly blocked."},
            {"id": "careful", "title": "Extra care", "body": "Delay or extra effort on that money house. Not financial advice."},
            {"id": "thinner", "title": "Weaker promise", "body": "Both D1 and D2 are afflicted without a D2 kendra/trikona rescue."},
            {"id": "mixed", "title": "Busy chapter", "body": "Rahu/Ketu, or more than one money house. Handle with care. Natal capacity stays."},
        ],
        "layers": {
            "promise": "Left chart is D1 only. Right chart is D2 Hora only (Cancer and Leo). Fruit does not move with this year.",
            "clock": "Natal first. The list is when a money chapter can show. Busy = extra care. The sky this month is weather. Indu periods stay on My Chart.",
        },
    }


def d2_context_for_narrator(natal_chart: dict) -> str:
    try:
        data = compute_d2_analysis(natal_chart)
    except Exception:
        return ""
    s = data["summary"]
    lines = [
        "=== Wealth (D1 + D2 Hora) ===",
        f"DISCLAIMER: {DISCLAIMER}",
        f"D2 Lagna: {s['d2_lagna']} ({s['hora']})",
        f"Sun hora: {', '.join(s['sun_hora']) or 'none'} · Moon hora: {', '.join(s['moon_hora']) or 'none'}",
        f"Dasa: {s['maha_dasa']}–{s['bhukti']}",
    ]
    if data.get("meaning", {}).get("en"):
        lines.append("For the native: " + data["meaning"]["en"])
    for row in (data.get("sitting") or {}).get("answers") or []:
        lines.append(f"Q {row['question']} → {row['answer']}. {row['why']}")
    indu = data.get("indu")
    if indu:
        lines.append(f"Indu snapshot: {indu.get('sign')} lord {indu.get('lord')} · {indu.get('verdict')}")
    for row in data.get("topics") or []:
        lines.append(
            f"• {row['label']} [{row['promise']}]: D1 H{row['d1_house']} / D2 H{row['d2_house']}. {row['fruit']}"
        )
    return "\n".join(lines)
