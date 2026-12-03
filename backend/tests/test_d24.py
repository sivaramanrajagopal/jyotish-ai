"""D24 Siddhamsa: odd signs from Leo, even from Cancer."""

from agents.d24.siddhamsa import d1_longitude_to_d24
from agents.d24_agent import compute_d24_analysis
from agents.natal_agent import SIGNS, calculate_natal_chart


def _sign(lon: float) -> str:
    return SIGNS[int(d1_longitude_to_d24(lon) // 30) % 12]


def test_siddhamsa_odd_even():
    aries = [_sign(0.01 + i * (30 / 24)) for i in range(3)]
    assert aries == ["Leo", "Virgo", "Libra"]
    taurus = [_sign(30.01 + i * (30 / 24)) for i in range(3)]
    assert taurus == ["Cancer", "Leo", "Virgo"]


def test_chennai_d24_sitting():
    chart = calculate_natal_chart("1978-09-18", "17:35", 13.0827, 80.2707, "Asia/Kolkata")
    data = compute_d24_analysis(chart)
    assert data["siddhamsa_ascendant"]["sign"] in SIGNS
    assert [t["id"] for t in data["topics"]] == ["h4", "h5", "h9"]
    ids = [row["id"] for row in data["sitting"]["answers"]]
    assert ids[:5] == ["have", "level", "kind", "far", "contest"]
    assert "when" in ids
    blob = " ".join(row["answer"] + " " + row["why"] for row in data["sitting"]["answers"]).lower()
    assert "pass mark" in data["sitting"]["limit"].lower() or "pass mark" in blob
    assert "d6" in blob or "ripu" in blob
    assert data["highlight_d1"] == [4, 5, 9]
