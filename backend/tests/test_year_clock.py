"""Year clock lists Open now / Next / sky without a 0–100 score."""

from agents.natal_agent import calculate_natal_chart
from agents.year_clock import compute_year_clock


def test_chennai_year_clock_has_sky_and_areas():
    chart = calculate_natal_chart("1978-09-18", "17:35", 13.0827, 80.2707, "Asia/Kolkata")
    data = compute_year_clock(chart)
    assert data["sky"]["line_en"]
    assert "0–100" in data["disclaimer"] or "0-100" in data["disclaimer"]
    tabs = [a["tab"] for a in data["areas"]]
    assert tabs == ["d2", "d6", "d7", "d9", "d12", "d4", "d16", "d24", "foreign"]
    for row in data["open"] + data["next"]:
        assert row["start"] and row["end"]
        assert "score" not in (row.get("say_en") or "").lower()
