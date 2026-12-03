"""This year’s sitting clock: Open now / Next / this month’s sky. Qualitative."""

from __future__ import annotations

from time_utils import today_ist

DISCLAIMER = (
    "Dasha is the clock. This month’s sky is weather. Natal capacity stays. "
    "Not a dated event as fact. No 0–100 score."
)


def _win(row: dict, area: str, tab: str) -> dict:
    return {
        "area": area,
        "tab": tab,
        "label": row.get("label") or "",
        "start": row.get("start") or "",
        "end": row.get("end") or "",
        "say_en": row.get("say_en") or row.get("read_en") or "",
        "read": row.get("read") or "watch",
        "read_en": row.get("read_en") or "",
    }


def _load(area: str, tab: str, fn, natal_chart: dict) -> dict | None:
    try:
        data = fn(natal_chart)
    except Exception:
        return None
    timing = data.get("timing") or {}
    go = data.get("gochara") or {}
    return {
        "area": area,
        "tab": tab,
        "sky": {
            "read": go.get("read") or "watch",
            "read_en": go.get("read_en") or "",
            "line_en": go.get("line_en") or go.get("now_en") or "",
        },
        "open": [_win(r, area, tab) for r in (timing.get("current") or [])],
        "next": [_win(r, area, tab) for r in (timing.get("upcoming") or [])[:2]],
    }


def compute_year_clock(natal_chart: dict) -> dict:
    from agents.d2_agent import compute_d2_analysis
    from agents.d4_agent import compute_d4_analysis
    from agents.d6_agent import compute_d6_analysis
    from agents.d7_agent import compute_d7_analysis
    from agents.d9_agent import compute_d9_analysis
    from agents.d12_agent import compute_d12_analysis
    from agents.d16_agent import compute_d16_analysis
    from agents.d24_agent import compute_d24_analysis
    from agents.foreign_agent import compute_foreign_analysis

    engines = [
        ("Wealth", "d2", compute_d2_analysis),
        ("Ripu", "d6", compute_d6_analysis),
        ("Children", "d7", compute_d7_analysis),
        ("Union", "d9", compute_d9_analysis),
        ("Parents", "d12", compute_d12_analysis),
        ("Property", "d4", compute_d4_analysis),
        ("Vehicles", "d16", compute_d16_analysis),
        ("Education", "d24", compute_d24_analysis),
        ("Away", "foreign", compute_foreign_analysis),
    ]
    areas = []
    open_rows: list[dict] = []
    next_rows: list[dict] = []
    busy_sky = []
    for area, tab, fn in engines:
        block = _load(area, tab, fn, natal_chart)
        if not block:
            continue
        areas.append(block)
        open_rows.extend(block["open"])
        next_rows.extend(block["next"])
        sky = block["sky"]
        if sky.get("read") in ("careful", "challenging") and sky.get("line_en"):
            busy_sky.append(f"{area}: {sky['line_en']}")
    seen = set()
    uniq_next = []
    for row in next_rows:
        key = (row["tab"], row["label"], row["start"])
        if key in seen:
            continue
        seen.add(key)
        uniq_next.append(row)
    if busy_sky:
        sky = {
            "read": "careful",
            "read_en": "Busy sky",
            "line_en": "Jupiter and Saturn are loud on more than one sitting house this month. That is weather. The dasha is still the clock.",
        }
    else:
        sky = {
            "read": "watch",
            "read_en": "Quiet sky",
            "line_en": "The sky is quieter on sitting houses this month. Dasha is still the clock.",
        }
    return {
        "disclaimer": DISCLAIMER,
        "as_of": today_ist().isoformat(),
        "sky": sky,
        "open": open_rows,
        "next": uniq_next[:8],
        "areas": [{"area": a["area"], "tab": a["tab"], "sky": a["sky"]} for a in areas],
        "layers": {
            "clock": "Natal first. Open now is the running chapter. Next is the coming bhukti. The sky is weather.",
        },
    }


def year_clock_context_for_narrator(natal_chart: dict) -> str:
    try:
        data = compute_year_clock(natal_chart)
    except Exception:
        return ""
    lines = ["=== Year clock ===", f"DISCLAIMER: {DISCLAIMER}", data["sky"].get("line_en") or ""]
    for row in data.get("open") or []:
        lines.append(f"Open now {row['area']} {row['label']} {row['start']} to {row['end']}. {row['say_en']}")
    for row in (data.get("next") or [])[:4]:
        lines.append(f"Next {row['area']} {row['label']} {row['start']} to {row['end']}. {row['say_en']}")
    return "\n".join(l for l in lines if l)
