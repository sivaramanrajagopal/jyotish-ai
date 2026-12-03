"""Parasara Hora: 15° halves. Odd: Sun (Leo) then Moon (Cancer). Even: reverse."""

from __future__ import annotations

from agents.varga_map import build_varga_from_natal


def d1_longitude_to_d2(longitude: float) -> float:
    longitude = float(longitude) % 360.0
    rasi = int(longitude // 30) % 12
    deg = longitude % 30.0
    first = deg < 15.0
    odd = rasi % 2 == 0
    if odd:
        hora_idx = 4 if first else 3  # Leo / Cancer
    else:
        hora_idx = 3 if first else 4
    hora_deg = (deg % 15.0) * 2.0
    return hora_idx * 30.0 + hora_deg


def hora_lord(longitude: float) -> str:
    lon = d1_longitude_to_d2(longitude)
    return "Sun" if int(lon // 30) % 12 == 4 else "Moon"


def build_hora_from_natal(natal_chart: dict) -> tuple[dict, dict]:
    return build_varga_from_natal(natal_chart, d1_longitude_to_d2)
