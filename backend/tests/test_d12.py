"""D12 Dwadasamsa parents: 2.5° parts match Shadbala, 4th/9th never mixed with D7 7th."""

from agents.d12.dwadasamsa import d1_longitude_to_d12
from agents.d12_agent import compute_d12_analysis
from agents.natal_agent import SIGNS, calculate_natal_chart
from agents.shadbala.calc import _dwadasamsa_sign


def test_dwadasamsa_parts_from_aries():
    # 0–2.5 Aries → Aries, 2.5–5 → Taurus, … last 2.5 → Pisces
    signs = [SIGNS[int(d1_longitude_to_d12(0.01 + i * 2.5) // 30) % 12] for i in range(12)]
    assert signs == SIGNS


def test_dwadasamsa_matches_shadbala():
    for step in range(0, 3600, 5):
        lon = step * 0.1
        assert int(d1_longitude_to_d12(lon) // 30) % 12 == _dwadasamsa_sign(lon)


def test_chennai_parents_houses_and_disclaimer():
    chart = calculate_natal_chart("1978-09-18", "17:35", 13.0827, 80.2707, "Asia/Kolkata")
    data = compute_d12_analysis(chart)
    assert data["dwadasamsa_ascendant"]["sign"] in SIGNS
    ids = [t["id"] for t in data["topics"]]
    assert ids == ["h4", "h9", "lineage"]
    mother = data["topics"][0]
    father = data["topics"][1]
    assert mother["d1_house"] == 4 and mother["d12_house"] == 4
    assert father["d1_house"] == 9 and father["d12_house"] == 9
    assert mother["d1"]["line"].startswith("In D1,")
    assert mother["d12"]["line"].startswith("In D12,")
    assert "medical" in data["disclaimer"].lower()
    assert "0–100" in data["disclaimer"] or "0-100" in data["disclaimer"]
    text = data["meaning"]["en"].lower()
    assert "mother" in text and "father" in text
    sit = data["sitting"]
    ids = [row["id"] for row in sit["answers"]]
    assert ids == ["mother", "father", "bond", "support", "roof", "stronger", "duty", "lineage", "when"]
    blob = " ".join(row["answer"] + " " + row["why"] for row in sit["answers"]).lower()
    assert "lifespan" not in blob
    assert "karma exists" not in blob and "pitru" not in blob
    assert "supported" not in blob and "ordinary:" not in blob
    duty = next(row for row in sit["answers"] if row["id"] == "duty")
    assert duty["tone"] in ("mother", "father", "both", "quiet", "knot")
    assert data["highlight_d1"] == [4, 9]
    assert 7 not in data["highlight_d1"]
    cur = data["timing"]["current"]
    if cur:
        assert "say_en" in cur[0]
        assert "lights" not in (cur[0].get("say_en") or "").lower()
