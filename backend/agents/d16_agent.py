"""D1 + D16 Shodashamsa vehicles and comforts."""

from __future__ import annotations

from agents.classical.facts import planet_natures
from agents.d16.shodashamsa import build_shodashamsa_from_natal
from agents.d16.sitting import build_vehicle_sitting
from agents.d16.vehicles import build_vehicles
from agents.d7.children import _layer
from agents.varga_clock import build_varga_gochara, build_varga_timing
from agents.sitting_qa import brief_meaning, stamp_when
from dasha_core import find_current_dasha_bhukti
from time_utils import today_ist

DISCLAIMER = (
    "Traditional Jyotish notes on vehicles and comforts from D1 and D16 Shodashamsa. "
    "Not a loan, insurance, or crash as fact. Home is Property (D4). Mother is Parents (D12). No 0–100 score."
)

ASK_PROMPT = (
    "In sitting language: will a vehicle show; own vs using others; two-wheeler vs car flavour; "
    "one or more; extra care on the road; which dasha can open a vehicle chapter. "
    "Home is D4. Not a purchase date."
)

ABOUT = {
    "Vehicles (4th)": "vehicles",
    "D16 lagna (comforts)": "comforts",
    "Karaka": "a vehicle",
}


def compute_d16_analysis(natal_chart: dict, timing_years: int = 90) -> dict:
    d16_asc, d16_pos = build_shodashamsa_from_natal(natal_chart)
    topics = build_vehicles(natal_chart, d16_asc, d16_pos)
    extra = ["Venus", "Mars", d16_asc.get("sign_lord") or ""]
    timing = build_varga_timing(
        natal_chart, topics, d16_asc, extra,
        tag="D16", house_key="d16_house", about_map=ABOUT, fallback="a vehicle",
        say_open="This time is about {about}. The door is open for a vehicle chapter.",
        say_busy="This time is about {about}. It can feel busy or unfinished. Handle with care.",
        years=timing_years,
    )
    gochara = build_varga_gochara(
        natal_chart, topics, d16_asc, house_key="d16_house", about_map=ABOUT,
        fallback="a vehicle", quiet_line="The sky is quiet on vehicle houses this month.",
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

    natures = planet_natures(d16_pos)
    lagna_layer = _layer(
        1, d16_pos, int(d16_asc["sign_index"]), natures, None,
        natal_positions=pp, chart="D16",
    )
    current = [row for row in timing if row["start"] <= today.isoformat() <= row["end"]]
    upcoming = [row for row in timing if row["start"] > today.isoformat()][:6]
    sit = build_vehicle_sitting(natal_chart, d16_asc, d16_pos, topics)
    stamp_when(
        sit, current, upcoming,
        question="When can a vehicle chapter show?",
        empty="No vehicle dasha is listed in this window",
        default_say="A vehicle chapter can show.",
    )
    meaning = {
        "en": brief_meaning(
            chart="vehicle chart (D16)",
            sign=d16_asc["sign"],
            lord=d16_asc["sign_lord"],
            answers=sit["answers"],
        ),
        "ask_prompt": ASK_PROMPT,
    }

    return {
        "disclaimer": DISCLAIMER,
        "summary": {
            "d16_lagna": d16_asc["sign"],
            "d16_lagna_lord": d16_asc["sign_lord"],
            "maha_dasa": mahadasha["planet"],
            "bhukti": bhukti["planet"],
            "dasa_period": f"{bhukti['start'].strftime('%Y-%m-%d')} → {bhukti['end'].strftime('%Y-%m-%d')}" if dob else "",
        },
        "shodashamsa_ascendant": d16_asc,
        "shodashamsa_positions": d16_pos,
        "lagna": lagna_layer,
        "topics": topics,
        "sitting": sit,
        "meaning": meaning,
        "hero": {"headline": f"D16 {d16_asc['sign']} · {d16_asc['sign_lord']}"},
        "timing": {"current": current, "upcoming": upcoming, "all": [r for r in timing if r.get("in_window")]},
        "gochara": gochara,
        "highlight_d1": [4],
        "highlight_d16": [1, 4],
        "legend": [
            {"id": "holds", "title": "Supported", "body": "A benefic or Jupiter backs the vehicle house, or the D1 lord sits well in D16."},
            {"id": "available", "title": "Some support", "body": "A helpful link is there, with a weaker layer still in view."},
            {"id": "ordinary", "title": "Ordinary", "body": "Neither strongly backed nor clearly blocked."},
            {"id": "careful", "title": "Extra care", "body": "Delay or extra effort. Not a crash as fact."},
            {"id": "thinner", "title": "Weaker promise", "body": "Both D1 and D16 are afflicted without a D16 kendra/trikona rescue."},
            {"id": "mixed", "title": "Busy chapter", "body": "Rahu/Ketu, or more than one vehicle theme. Handle with care."},
        ],
        "layers": {
            "promise": "Left chart is D1 only. Right chart is D16 only. Fruit does not move with this year.",
            "clock": "Natal first. The list is when a vehicle chapter can show. Busy = extra care. The sky this month is weather.",
        },
    }


def d16_context_for_narrator(natal_chart: dict) -> str:
    try:
        data = compute_d16_analysis(natal_chart)
    except Exception:
        return ""
    s = data["summary"]
    lines = [
        "=== Vehicles (D1 + D16 Shodashamsa) ===",
        f"DISCLAIMER: {DISCLAIMER}",
        f"D16 Lagna: {s['d16_lagna']} lord {s['d16_lagna_lord']}",
        f"Dasa: {s['maha_dasa']}–{s['bhukti']}",
        "Home is D4. Mother is D12. No crash as fact. No 0-100 score.",
    ]
    if data.get("meaning", {}).get("en"):
        lines.append("For the native: " + data["meaning"]["en"])
    for row in (data.get("sitting") or {}).get("answers") or []:
        lines.append(f"Q {row['question']} → {row['answer']}. {row['why']}")
    return "\n".join(lines)
