"""Build a varga chart (positions + lagna) from natal longitudes. Additive helper."""

from __future__ import annotations

from agents.natal_agent import SIGN_LORDS, SIGNS, _house_number, _lon_to_nakshatra

PLANETS = [
    "Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu",
]


def build_varga_from_natal(natal_chart: dict, mapper) -> tuple[dict, dict]:
    """mapper(longitude) -> varga longitude in 0–360."""
    asc = natal_chart.get("ascendant") or {}
    pp = natal_chart.get("planet_positions") or {}

    bodies: dict[str, float] = {}
    for name in PLANETS:
        if name in pp and pp[name].get("longitude") is not None:
            bodies[name] = float(pp[name]["longitude"])
    if asc.get("longitude") is not None:
        bodies["Ascendant"] = float(asc["longitude"])

    varga_lons = {name: float(mapper(lon)) % 360.0 for name, lon in bodies.items()}
    asc_lon = varga_lons.get("Ascendant", float(mapper(float(asc.get("longitude") or 0))) % 360.0)
    asc_idx = int(asc_lon // 30) % 12
    asc_sign = SIGNS[asc_idx]
    naks, naks_lord, pada = _lon_to_nakshatra(asc_lon)

    varga_asc = {
        "sign": asc_sign,
        "sign_index": asc_idx,
        "sign_lord": SIGN_LORDS[asc_sign],
        "longitude": round(asc_lon, 4),
        "degree_in_sign": round(asc_lon % 30, 4),
        "nakshatra": naks,
        "nakshatra_lord": naks_lord,
        "pada": pada,
        "odd_lagna": asc_idx % 2 == 0,
    }

    positions: dict[str, dict] = {}
    for pname in PLANETS:
        if pname not in pp or pname not in varga_lons:
            continue
        pdata = pp[pname]
        lon = varga_lons[pname]
        sign_idx = int(lon // 30) % 12
        sign = SIGNS[sign_idx]
        pnaks, pnaks_lord, ppada = _lon_to_nakshatra(lon)
        positions[pname] = {
            "sign": sign,
            "sign_index": sign_idx,
            "sign_lord": SIGN_LORDS[sign],
            "house": _house_number(sign_idx, asc_idx),
            "longitude": round(lon, 4),
            "degree_in_sign": round(lon % 30, 4),
            "nakshatra": pnaks,
            "nakshatra_lord": pnaks_lord,
            "pada": ppada,
            "retrograde": bool(pdata.get("retrograde")),
        }
    return varga_asc, positions
