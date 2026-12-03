"""D12: 12 parts of 2.5°. Count from the same sign (BPHS / this app's Shadbala)."""

from __future__ import annotations

from agents.varga_map import build_varga_from_natal

SPAN = 2.5


def d1_longitude_to_d12(longitude: float) -> float:
    longitude = float(longitude) % 360.0
    rasi = int(longitude // 30) % 12
    deg = longitude % 30.0
    part = min(int(deg / SPAN), 11)
    d12_rasi = (rasi + part) % 12
    d12_deg = min((deg % SPAN) * 12.0, 29.9999)
    return d12_rasi * 30.0 + d12_deg


def build_dwadasamsa_from_natal(natal_chart: dict) -> tuple[dict, dict]:
    return build_varga_from_natal(natal_chart, d1_longitude_to_d12)
