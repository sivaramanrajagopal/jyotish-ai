"""D2 Hora: Parasara 15° halves, matches shadbala, Indu snapshot is extra."""

from agents.d2.hora import d1_longitude_to_d2, hora_lord
from agents.d2_agent import compute_d2_analysis
from agents.natal_agent import SIGNS, calculate_natal_chart
from agents.shadbala.calc import _hora_sign


def test_hora_odd_even_halves():
    # Aries (odd) 0–15 → Leo, 15–30 → Cancer
    assert SIGNS[int(d1_longitude_to_d2(0.01) // 30) % 12] == "Leo"
    assert SIGNS[int(d1_longitude_to_d2(20.0) // 30) % 12] == "Cancer"
    # Taurus (even) 0–15 → Cancer, 15–30 → Leo
    assert SIGNS[int(d1_longitude_to_d2(30.01) // 30) % 12] == "Cancer"
    assert SIGNS[int(d1_longitude_to_d2(50.0) // 30) % 12] == "Leo"
    assert hora_lord(0.01) == "Sun"
    assert hora_lord(20.0) == "Moon"


def test_hora_matches_shadbala():
    for step in range(0, 3600, 5):
        lon = step * 0.1
        assert int(d1_longitude_to_d2(lon) // 30) % 12 == _hora_sign(lon)


def test_chennai_d2_and_indu_snapshot():
    chart = calculate_natal_chart("1978-09-18", "17:35", 13.0827, 80.2707, "Asia/Kolkata")
    data = compute_d2_analysis(chart)
    assert data["hora_ascendant"]["sign"] in ("Cancer", "Leo")
    for body in data["hora_positions"].values():
        assert body["sign"] in ("Cancer", "Leo")
    ids = [t["id"] for t in data["topics"]]
    assert "h2" in ids and "h11" in ids and "hora_lagna" in ids
    assert data["highlight_d1"] == [2, 11]
    assert "financial advice" in data["disclaimer"].lower()
    assert data["indu"] is None or data["indu"].get("sign")
    assert "My Chart" in data["meaning"]["en"] or (data["indu"] and data["indu"].get("sign"))
    ids = [row["id"] for row in data["sitting"]["answers"]]
    assert ids[:7] == ["save", "gains", "style", "source", "flow", "career", "debt"]
    assert "when" in ids
    assert all((row.get("plain") or "").strip() for row in data["sitting"]["answers"])
    blob = " ".join(row["answer"] for row in data["sitting"]["answers"]).lower()
    assert "rupee" not in blob
    assert "financial advice" in data["sitting"]["limit"].lower()
