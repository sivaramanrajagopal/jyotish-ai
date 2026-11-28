"""Beeja (male) and Kshetra (female) sphuta — fertility points, not a medical test."""

from __future__ import annotations

from agents.natal_agent import SIGNS, _navamsa_sign_idx


def _sum_lon(positions: dict, names: tuple[str, ...]) -> float | None:
    total = 0.0
    for name in names:
        lon = (positions.get(name) or {}).get("longitude")
        if lon is None:
            return None
        total += float(lon)
    return total % 360.0


def _point(lon: float, want_even: bool) -> dict:
    sign_idx = int(lon // 30) % 12
    nav_idx = _navamsa_sign_idx(lon)
    even_sign = sign_idx % 2 == 1
    even_nav = nav_idx % 2 == 1
    sign_ok = even_sign if want_even else not even_sign
    nav_ok = even_nav if want_even else not even_nav
    if sign_ok and nav_ok:
        fruit = "The fruit holds."
        tone = "holds"
    elif sign_ok or nav_ok:
        fruit = "The fruit is ordinary."
        tone = "ordinary"
    else:
        fruit = "The fruit is thinner."
        tone = "thinner"
    return {
        "longitude": round(lon, 4),
        "sign": SIGNS[sign_idx],
        "sign_index": sign_idx,
        "navamsa": SIGNS[nav_idx],
        "navamsa_index": nav_idx,
        "even_sign": even_sign,
        "even_navamsa": even_nav,
        "tone": tone,
        "fruit": fruit,
    }


def build_sphutas(natal_chart: dict, gender: str) -> dict:
    pp = natal_chart.get("planet_positions") or {}
    beeja_lon = _sum_lon(pp, ("Sun", "Venus", "Jupiter"))
    kshetra_lon = _sum_lon(pp, ("Moon", "Mars", "Jupiter"))
    beeja = _point(beeja_lon, want_even=False) if beeja_lon is not None else None
    kshetra = _point(kshetra_lon, want_even=True) if kshetra_lon is not None else None
    if beeja:
        beeja["formula"] = "Sun + Venus + Jupiter"
        beeja["rule"] = "Strong when the point is in an odd sign and an odd Navamsa."
    if kshetra:
        kshetra["formula"] = "Moon + Mars + Jupiter"
        kshetra["rule"] = "Strong when the point is in an even sign and an even Navamsa."
    show = []
    if gender == "female":
        show = [("kshetra", kshetra)]
    elif gender == "other":
        show = [("beeja", beeja), ("kshetra", kshetra)]
    else:
        show = [("beeja", beeja)]
    return {
        "gender": gender,
        "beeja": beeja,
        "kshetra": kshetra,
        "shown": [{"id": i, **(row or {})} for i, row in show if row],
    }
