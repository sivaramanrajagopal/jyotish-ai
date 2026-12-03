"""D9 Navamsa union: mapping matches shadbala, D7 7th never used, gender karaka."""

from agents.d9.navamsa import d1_longitude_to_d9
from agents.d9.union import karakas_for
from agents.d9_agent import compute_d9_analysis
from agents.natal_agent import SIGNS, calculate_natal_chart
from agents.shadbala.calc import _navamsa_sign


def _chennai_man():
    chart = calculate_natal_chart("1978-09-18", "17:35", 13.0827, 80.2707, "Asia/Kolkata")
    chart["birth_data"]["gender"] = "male"
    return chart


def test_navamsa_matches_shadbala():
    for step in range(0, 3600, 5):
        lon = step * 0.1
        assert int(d1_longitude_to_d9(lon) // 30) % 12 == _navamsa_sign(lon)


def test_karakas_by_gender():
    assert karakas_for("male") == ["Venus"]
    assert karakas_for("female") == ["Mars"]
    assert karakas_for("other") == ["Venus", "Mars"]


def test_male_union_uses_venus_not_d7():
    data = compute_d9_analysis(_chennai_man(), gender="male")
    assert data["summary"]["karakas"] == ["Venus"]
    assert any(t["id"] == "partnership" and t["d1_house"] == 7 and t["d9_house"] == 7 for t in data["topics"])
    assert "never marriage" in data["disclaimer"].lower() or "2nd child" in data["disclaimer"]
    text = data["meaning"]["en"].lower() + data["disclaimer"].lower()
    assert "d7 7th" in text
    ids = [t["id"] for t in data["topics"]]
    assert "karaka_venus" in ids
    assert "karaka_mars" not in ids
    assert data["navamsa_ascendant"]["sign"] in SIGNS
    assert data["navamsa_positions"]["Venus"]["house"]
    for row in data["timing"]["all"]:
        assert row["start"] >= "1996-09-18"  # age 18 from 1978-09-18
    ids = [row["id"] for row in data["sitting"]["answers"]]
    assert ids[:7] == ["have", "delay", "kind", "path", "count", "far", "karaka"]
    assert "when" in ids
    blob = " ".join(row["answer"] + " " + row["why"] for row in data["sitting"]["answers"]).lower()
    assert "caste" in blob  # we name the limit, not a community
    assert "brahmin" not in blob and "dalit" not in blob
    assert "say_en" in (data["timing"]["current"][0] if data["timing"]["current"] else {"say_en": "x"})


def test_female_uses_mars():
    chart = calculate_natal_chart("1991-12-15", "05:40", 13.0827, 80.2707, "Asia/Kolkata")
    data = compute_d9_analysis(chart, gender="female")
    assert data["summary"]["karakas"] == ["Mars"]
    assert any(t["id"] == "karaka_mars" for t in data["topics"])
    assert data["topics"][0]["d1"]["line"].startswith("In D1,")
    assert data["topics"][0]["d9"]["line"].startswith("In D9,")


def test_other_shows_both_karakas():
    data = compute_d9_analysis(_chennai_man(), gender="other")
    ids = [t["id"] for t in data["topics"]]
    assert "karaka_venus" in ids and "karaka_mars" in ids
