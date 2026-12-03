"""D16 Shodashamsa: movable from Aries, fixed from Leo, dual from Sagittarius."""

from agents.d16.shodashamsa import d1_longitude_to_d16
from agents.d16_agent import compute_d16_analysis
from agents.natal_agent import SIGNS, calculate_natal_chart


def _sign(lon: float) -> str:
    return SIGNS[int(d1_longitude_to_d16(lon) // 30) % 12]


def test_shodashamsa_starts():
    aries = [_sign(0.01 + i * (30 / 16)) for i in range(4)]
    assert aries == ["Aries", "Taurus", "Gemini", "Cancer"]
    taurus = [_sign(30.01 + i * (30 / 16)) for i in range(3)]
    assert taurus == ["Leo", "Virgo", "Libra"]
    gemini = [_sign(60.01 + i * (30 / 16)) for i in range(3)]
    assert gemini == ["Sagittarius", "Capricorn", "Aquarius"]


def test_chennai_d16_sitting():
    chart = calculate_natal_chart("1978-09-18", "17:35", 13.0827, 80.2707, "Asia/Kolkata")
    data = compute_d16_analysis(chart)
    assert data["shodashamsa_ascendant"]["sign"] in SIGNS
    assert [t["id"] for t in data["topics"]] == ["h4", "sukha"]
    ids = [row["id"] for row in data["sitting"]["answers"]]
    assert ids[:5] == ["have", "own", "kind", "count", "care"]
    assert "when" in ids
    blob = " ".join(row["answer"] + " " + row["why"] for row in data["sitting"]["answers"]).lower()
    assert "crash" in data["sitting"]["limit"].lower() or "crash" in blob
    assert "property" in data["sitting"]["limit"].lower() or "d4" in data["sitting"]["limit"].lower()
    assert data["highlight_d1"] == [4]
    assert 7 not in data["highlight_d1"]
