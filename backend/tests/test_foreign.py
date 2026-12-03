"""D1 12th + D9 12th away: no visa, no country, D9 7th never this tab."""

from agents.foreign_agent import compute_foreign_analysis
from agents.natal_agent import SIGNS, calculate_natal_chart


def test_chennai_away_houses_and_disclaimer():
    chart = calculate_natal_chart("1978-09-18", "17:35", 13.0827, 80.2707, "Asia/Kolkata")
    data = compute_foreign_analysis(chart)
    assert data["navamsa_ascendant"]["sign"] in SIGNS
    ids = [t["id"] for t in data["topics"]]
    assert ids == ["h12", "h9"]
    away = data["topics"][0]
    assert away["d1_house"] == 12 and away["d9_house"] == 12
    assert 7 not in data["highlight_d1"]
    assert 7 not in data["highlight_d9"]
    assert "visa" in data["disclaimer"].lower()
    blob = " ".join(row["answer"] + " " + row["why"] for row in data["sitting"]["answers"]).lower()
    assert "visa" in data["sitting"]["limit"].lower() or "visa" in blob
    assert "canada" not in blob and "chennai" not in blob
    ids = [row["id"] for row in data["sitting"]["answers"]]
    assert ids[:4] == ["away", "stay", "travel", "spend"]
    assert "when" in ids
    assert all((row.get("plain") or "").strip() for row in data["sitting"]["answers"])
