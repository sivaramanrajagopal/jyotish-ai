"""D16: 16 parts of 1°52′30″. Movable from Aries, fixed from Leo, dual from Sagittarius (BPHS)."""

from __future__ import annotations

from agents.varga_map import build_varga_from_natal

SPAN = 30.0 / 16.0
# sign % 3: 0 movable from Aries, 1 fixed from Leo, 2 dual from Sagittarius
STARTS = (0, 4, 8)


def d1_longitude_to_d16(longitude: float) -> float:
    longitude = float(longitude) % 360.0
    rasi = int(longitude // 30) % 12
    deg = longitude % 30.0
    part = min(int(deg / SPAN), 15)
    d16_rasi = (STARTS[rasi % 3] + part) % 12
    d16_deg = min((deg % SPAN) * 16.0, 29.9999)
    return d16_rasi * 30.0 + d16_deg


def build_shodashamsa_from_natal(natal_chart: dict) -> tuple[dict, dict]:
    return build_varga_from_natal(natal_chart, d1_longitude_to_d16)
