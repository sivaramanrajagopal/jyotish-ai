"""D24: 24 parts of 1°15′. Odd signs from Leo, even from Cancer (BPHS Siddhamsa)."""

from __future__ import annotations

from agents.varga_map import build_varga_from_natal

SPAN = 30.0 / 24.0


def d1_longitude_to_d24(longitude: float) -> float:
    longitude = float(longitude) % 360.0
    rasi = int(longitude // 30) % 12
    deg = longitude % 30.0
    part = min(int(deg / SPAN), 23)
    start = 4 if rasi % 2 == 0 else 3  # Leo for odd signs, Cancer for even
    d24_rasi = (start + part) % 12
    d24_deg = min((deg % SPAN) * 24.0, 29.9999)
    return d24_rasi * 30.0 + d24_deg


def build_siddhamsa_from_natal(natal_chart: dict) -> tuple[dict, dict]:
    return build_varga_from_natal(natal_chart, d1_longitude_to_d24)
