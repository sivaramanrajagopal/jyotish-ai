"""D9 Navamsa longitudes. Fire/Earth/Air/Water starts [0, 9, 6, 3]."""

from __future__ import annotations

from agents.natal_agent import _navamsa_degree_in_sign, _navamsa_sign_idx
from agents.varga_map import build_varga_from_natal


def d1_longitude_to_d9(longitude: float) -> float:
    longitude = float(longitude) % 360.0
    idx = _navamsa_sign_idx(longitude)
    deg = min(float(_navamsa_degree_in_sign(longitude)), 29.9999)
    return idx * 30.0 + deg


def build_navamsa_from_natal(natal_chart: dict) -> tuple[dict, dict]:
    return build_varga_from_natal(natal_chart, d1_longitude_to_d9)
