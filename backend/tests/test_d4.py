"""D4 Chaturthamsa: movable from same, fixed from 5th, dual from 9th."""

from agents.d4.chaturthamsa import d1_longitude_to_d4
from agents.d4_agent import compute_d4_analysis
from agents.natal_agent import SIGNS, calculate_natal_chart


def _sign(lon: float) -> str:
    return SIGNS[int(d1_longitude_to_d4(lon) // 30) % 12]


def test_chaturthamsa_aries_taurus_gemini():
    # Movable Aries: 4 parts Aries–Cancer
    aries = [_sign(0.01 + i * 7.5) for i in range(4)]
    assert aries == ["Aries", "Taurus", "Gemini", "Cancer"]
    # Fixed Taurus: from the 5th = Virgo
    taurus = [_sign(30.01 + i * 7.5) for i in range(4)]
    assert taurus == ["Virgo", "Libra", "Scorpio", "Sagittarius"]
    # Dual Gemini: from the 9th = Aquarius
    gemini = [_sign(60.01 + i * 7.5) for i in range(4)]
    assert gemini == ["Aquarius", "Pisces", "Aries", "Taurus"]


def test_chennai_d4_home_not_mother():
    chart = calculate_natal_chart("1978-09-18", "17:35", 13.0827, 80.2707, "Asia/Kolkata")
    data = compute_d4_analysis(chart)
    assert data["chaturthamsa_ascendant"]["sign"] in SIGNS
    ids = [t["id"] for t in data["topics"]]
    assert ids == ["h4", "sukha"]
    home = data["topics"][0]
    assert home["d1_house"] == 4 and home["d4_house"] == 4
    assert home["d1"]["line"].startswith("In D1,")
    assert home["d4"]["line"].startswith("In D4,")
    assert "d12" in data["disclaimer"].lower() or "mother" in data["disclaimer"].lower()
    assert "real-estate" in data["disclaimer"].lower() or "legal" in data["disclaimer"].lower()
    text = data["meaning"]["en"].lower()
    assert "home" in text
    assert "mother" in text
    assert data["highlight_d1"] == [4]
    assert 7 not in data["highlight_d1"]
    assert 9 not in data["highlight_d1"]
    settle = data["settlement"]
    ids = [row["id"] for row in settle["answers"]]
    assert ids == ["own", "kind", "count", "where", "place", "when"]
    blob = " ".join(row["answer"] + " " + row["why"] for row in settle["answers"]).lower()
    assert "country" in blob
    assert "not a number" in blob or "does not count" in blob
    assert settle["own"] in ("own", "effort", "rent", "mixed")
    # Venus in D4 4th: own is supported on this native
    assert settle["own"] == "own"
    assert "canada" not in blob and "chennai" not in blob
    cur = data["timing"]["current"]
    if cur:
        assert "say_en" in cur[0]
