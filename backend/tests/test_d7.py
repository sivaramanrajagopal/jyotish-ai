"""D7 Saptamsa children: BPHS parts, odd/even count, sphuta, male/female/other."""

from datetime import date

from agents.d7.saptamsa import child_houses, d1_longitude_to_d7
from agents.d7_agent import compute_d7_analysis
from agents.natal_agent import SIGNS, calculate_natal_chart


def _sign(lon: float) -> str:
    return SIGNS[int(d1_longitude_to_d7(lon) // 30) % 12]


def test_bphs_examples_gemini_and_taurus():
    # 10° Gemini (odd) 3rd part → Leo
    gemini = 2 * 30 + 10.0
    assert _sign(gemini) == "Leo"
    # 6° Taurus (even) 2nd part from Scorpio → Sagittarius
    taurus = 1 * 30 + 6.0
    assert _sign(taurus) == "Sagittarius"


def test_child_houses_odd_and_even():
    assert child_houses(True)[0] == (1, 5, 5)
    assert child_houses(True)[1] == (2, 7, 7)
    assert child_houses(True)[2] == (3, 9, 9)
    assert child_houses(False)[0] == (1, 5, 9)
    assert child_houses(False)[1] == (2, 7, 7)
    assert child_houses(False)[2] == (3, 9, 5)


def _chennai_man():
    chart = calculate_natal_chart("1978-09-18", "17:35", 13.0827, 80.2707, "Asia/Kolkata")
    chart["birth_data"]["gender"] = "male"
    return chart


def _muzaffarpur_woman():
    chart = calculate_natal_chart("1996-05-10", "10:54", 26.1482548, 85.3316097, "Asia/Kolkata")
    chart["birth_data"]["gender"] = "female"
    return chart


def test_male_uses_beeja_not_kshetra():
    data = compute_d7_analysis(_chennai_man())
    ids = [row["id"] for row in data["sphutas"]["shown"]]
    assert ids == ["beeja"]
    assert data["children"][1]["d7_house"]  # 2nd child
    assert "never marriage" in data["disclaimer"].lower() or "2nd child" in data["disclaimer"]
    assert data["children"][1]["note"].startswith("D7 7th")
    assert data["saptamsa_ascendant"]["sign"]
    assert data["saptamsa_positions"]["Jupiter"]["house"]
    assert data["meaning"]["en"]
    assert "0-100" not in data["meaning"]["en"]
    ids = [row["id"] for row in data["sitting"]["answers"]]
    assert ids[:6] == ["have", "count", "twins", "effort", "sphuta", "honour"]
    assert "when" in ids
    blob = " ".join(row["answer"] for row in data["sitting"]["answers"]).lower()
    assert "ivf" not in blob and "due date" not in blob
    assert "marriage" not in blob or "2nd child" in data["sitting"]["limit"].lower()


def test_female_uses_kshetra():
    data = compute_d7_analysis(_muzaffarpur_woman())
    ids = [row["id"] for row in data["sphutas"]["shown"]]
    assert ids == ["kshetra"]
    assert data["summary"]["gender"] == "female"
    first = data["children"][0]
    assert first["d1_house"] == 5
    assert first["promise"] in ("holds", "available", "ordinary", "careful", "thinner")


def test_other_gender_shows_both_sphutas():
    chart = _chennai_man()
    chart["birth_data"]["gender"] = "other"
    data = compute_d7_analysis(chart, gender="other")
    ids = [row["id"] for row in data["sphutas"]["shown"]]
    assert ids == ["beeja", "kshetra"]


def test_saptamsa_matches_shadbala_and_bphs_parts():
    from agents.shadbala.calc import _saptamsa_sign
    span = 30.0 / 7.0
    # Odd: Aries part 1–7 stays Aries…Libra. Even: Taurus starts at Scorpio.
    aries = [SIGNS[int(d1_longitude_to_d7(0.01 + i * span) // 30) % 12] for i in range(7)]
    taurus = [SIGNS[int(d1_longitude_to_d7(30.01 + i * span) // 30) % 12] for i in range(7)]
    assert aries == ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra"]
    assert taurus == [
        "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces", "Aries", "Taurus",
    ]
    for step in range(0, 3600, 5):
        lon = step * 0.1
        assert int(d1_longitude_to_d7(lon) // 30) % 12 == _saptamsa_sign(lon)


def test_chennai_d7_chart_and_no_false_combust():
    chart = _chennai_man()
    data = compute_d7_analysis(chart)
    assert data["saptamsa_ascendant"]["sign"] == "Cancer"
    assert data["saptamsa_ascendant"]["odd_lagna"] is False
    pos = data["saptamsa_positions"]
    assert pos["Sun"]["sign"] == "Pisces" and pos["Sun"]["house"] == 9
    assert pos["Jupiter"]["sign"] == "Pisces" and pos["Jupiter"]["house"] == 9
    assert pos["Venus"]["sign"] == "Capricorn" and pos["Venus"]["house"] == 7
    assert pos["Moon"]["sign"] == "Aquarius" and pos["Moon"]["house"] == 8
    first = data["children"][0]
    assert first["d1_house"] == 5 and first["d7_house"] == 9
    assert "sits with Jupiter" not in first["d7"]["line"]
    assert "Jupiter is combust" not in first["d7"]["line"]
    assert first["d7"]["line"].startswith("In D7,")
    assert data["highlight_d7"] == [9, 7, 5]


def _chennai_1991_woman():
    chart = calculate_natal_chart("1991-12-15", "05:40", 13.0827, 80.2707, "Asia/Kolkata")
    chart["birth_data"]["gender"] = "female"
    return chart


def test_chennai_1991_female_d1_d7_not_mixed():
    data = compute_d7_analysis(_chennai_1991_woman(), gender="female")
    assert data["saptamsa_ascendant"]["sign"] == "Virgo"
    assert data["saptamsa_ascendant"]["odd_lagna"] is False
    assert data["highlight_d7"] == [9, 7, 5]
    pos = data["saptamsa_positions"]
    assert pos["Mars"]["sign"] == "Virgo" and pos["Mars"]["house"] == 1
    assert pos["Jupiter"]["sign"] == "Sagittarius"
    assert pos["Venus"]["sign"] == "Capricorn" and pos["Venus"]["house"] == 5
    assert pos["Rahu"]["sign"] == "Pisces" and pos["Rahu"]["house"] == 7
    sph = [row["id"] for row in data["sphutas"]["shown"]]
    assert sph == ["kshetra"]
    assert data["sphutas"]["shown"][0]["sign"] == "Pisces"
    first, second, third = data["children"][:3]
    assert (first["d1_house"], first["d7_house"]) == (5, 9)
    assert (second["d1_house"], second["d7_house"]) == (7, 7)
    assert (third["d1_house"], third["d7_house"]) == (9, 5)
    assert first["d1"]["line"].startswith("In D1,")
    assert first["d7"]["line"].startswith("In D7,")
    assert "sits with Jupiter" not in first["d1"]["line"]
    assert "sits with Jupiter" not in second["d7"]["line"]
    assert first["cross"]["line"].startswith("In D7,")
    assert second["note"].startswith("D7 7th")
    assert {first["read_en"], second["read_en"], third["read_en"]} <= {
        "Supported", "Some support", "Ordinary", "Extra care", "Weaker promise",
    }
    assert data["summary"]["window"]["from_age"] == 16
    assert data["summary"]["window"]["to_age"] == 48
    assert "16–48" in data["summary"]["window"]["line"] or "16-48" in data["summary"]["window"]["line"].replace("–", "-")
    assert "Extra care" in " ".join(row["title"] for row in data["legend"])


def test_two_natives_are_not_the_same_script():
    a = compute_d7_analysis(_chennai_man())
    b = compute_d7_analysis(_muzaffarpur_woman())
    assert a["meaning"]["en"] != b["meaning"]["en"]
    assert a["saptamsa_ascendant"]["sign"] != b["saptamsa_ascendant"]["sign"]
