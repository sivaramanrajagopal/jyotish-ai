"""D7 (Saptamsa) — BPHS: 7 parts of 30°/7, odd from the same sign, even from the 7th."""

from __future__ import annotations

from agents.natal_agent import SIGNS, SIGN_LORDS, _house_number, _lon_to_nakshatra

PLANETS = [
    "Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu",
]
SPAN = 30.0 / 7.0


def d1_longitude_to_d7(longitude: float) -> float:
    longitude = float(longitude) % 360.0
    rasi_index = int(longitude // 30) % 12
    degrees_in_rasi = longitude % 30.0
    part = min(int(degrees_in_rasi / SPAN), 6)
    if rasi_index % 2 == 0:
        d7_rasi = (rasi_index + part) % 12
    else:
        d7_rasi = (rasi_index + 6 + part) % 12
    d7_degrees = (degrees_in_rasi % SPAN) * 7.0
    return d7_rasi * 30.0 + d7_degrees


def build_saptamsa_from_natal(natal_chart: dict) -> tuple[dict, dict]:
    asc = natal_chart.get("ascendant") or {}
    pp = natal_chart.get("planet_positions") or {}

    bodies: dict[str, float] = {}
    for name in PLANETS:
        if name in pp and pp[name].get("longitude") is not None:
            bodies[name] = float(pp[name]["longitude"])
    if asc.get("longitude") is not None:
        bodies["Ascendant"] = float(asc["longitude"])

    d7_lons = {name: d1_longitude_to_d7(lon) for name, lon in bodies.items()}
    asc_d7_lon = d7_lons.get("Ascendant", d1_longitude_to_d7(float(asc.get("longitude", 0))))
    asc_d7_idx = int(asc_d7_lon // 30) % 12
    asc_d7_sign = SIGNS[asc_d7_idx]
    naks, naks_lord, pada = _lon_to_nakshatra(asc_d7_lon)

    saptamsa_ascendant = {
        "sign": asc_d7_sign,
        "sign_index": asc_d7_idx,
        "sign_lord": SIGN_LORDS[asc_d7_sign],
        "longitude": round(asc_d7_lon, 4),
        "degree_in_sign": round(asc_d7_lon % 30, 4),
        "nakshatra": naks,
        "nakshatra_lord": naks_lord,
        "pada": pada,
        "odd_lagna": asc_d7_idx % 2 == 0,
    }

    saptamsa_positions: dict[str, dict] = {}
    for pname in PLANETS:
        if pname not in pp or pname not in d7_lons:
            continue
        pdata = pp[pname]
        d7_lon = d7_lons[pname]
        sign_idx = int(d7_lon // 30) % 12
        sign = SIGNS[sign_idx]
        pnaks, pnaks_lord, ppada = _lon_to_nakshatra(d7_lon)
        saptamsa_positions[pname] = {
            "sign": sign,
            "sign_index": sign_idx,
            "sign_lord": SIGN_LORDS[sign],
            "house": _house_number(sign_idx, asc_d7_idx),
            "longitude": round(d7_lon, 4),
            "degree_in_sign": round(d7_lon % 30, 4),
            "nakshatra": pnaks,
            "nakshatra_lord": pnaks_lord,
            "pada": ppada,
            "retrograde": bool(pdata.get("retrograde")),
        }
    return saptamsa_ascendant, saptamsa_positions


def child_houses(d7_odd_lagna: bool) -> list[tuple[int, int, int]]:
    """(child_n, d1_house, d7_house) for children 1–5."""
    d1 = (5, 7, 9, 11, 1)
    d7 = (5, 7, 9, 11, 1) if d7_odd_lagna else (9, 7, 5, 3, 1)
    return [(i + 1, d1[i], d7[i]) for i in range(5)]
