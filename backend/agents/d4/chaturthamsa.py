"""D4: 4 parts of 7°30'. Movable from the same sign, fixed from the 5th, dual from the 9th."""

from __future__ import annotations

from agents.varga_map import build_varga_from_natal

SPAN = 7.5
# sign % 3: 0 movable +0, 1 fixed +4 (5th), 2 dual +8 (9th)
STARTS = (0, 4, 8)


def d1_longitude_to_d4(longitude: float) -> float:
    longitude = float(longitude) % 360.0
    rasi = int(longitude // 30) % 12
    deg = longitude % 30.0
    part = min(int(deg / SPAN), 3)
    d4_rasi = (rasi + STARTS[rasi % 3] + part) % 12
    d4_deg = min((deg % SPAN) * 4.0, 29.9999)
    return d4_rasi * 30.0 + d4_deg


def build_chaturthamsa_from_natal(natal_chart: dict) -> tuple[dict, dict]:
    return build_varga_from_natal(natal_chart, d1_longitude_to_d4)
