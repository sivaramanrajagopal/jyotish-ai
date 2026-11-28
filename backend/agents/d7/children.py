"""Per-child promise from D1 and D7. Qualitative fruit, not a diagnosis."""

from __future__ import annotations

from agents.avastha_agent import classify_sign_dignity
from agents.bhavat_bhavam.core import lord_of_house, planets_in_house, whole_sign_house
from agents.classical.facts import planet_natures
from agents.dosha_radar.afflictions import check_combustion
from agents.house_connections.core import planets_aspecting_house
from agents.reading_house import house_fruit
from agents.transit_score_agent import _planet_aspects

DUSTHANA = frozenset({6, 8, 12})
KENDRA = frozenset({1, 4, 7, 10})
TRIKONA = frozenset({1, 5, 9})
ORD = {1: "1st", 2: "2nd", 3: "3rd", 4: "4th", 5: "5th"}


def _nth(n: int) -> str:
    if n in (11, 12):
        return f"{n}th"
    return {1: "1st", 2: "2nd", 3: "3rd"}.get(n % 10 if n % 100 not in (11, 12, 13) else 0, f"{n}th")


def _join(names: list[str]) -> str:
    names = [n for n in names if n]
    if not names:
        return ""
    if len(names) == 1:
        return names[0]
    if len(names) == 2:
        return f"{names[0]} and {names[1]}"
    return ", ".join(names[:-1]) + ", and " + names[-1]


def _combust(name: str, positions: dict) -> bool:
    if name in ("Sun", "Rahu", "Ketu"):
        return False
    sun = (positions.get("Sun") or {}).get("longitude")
    lon = (positions.get(name) or {}).get("longitude")
    if sun is None or lon is None:
        return False
    retro = bool((positions.get(name) or {}).get("retrograde"))
    return bool(check_combustion(float(sun), float(lon), name, retro).get("combust"))


def _papakartari(house: int, positions: dict, asc_idx: int, natures: dict) -> bool:
    before = 12 if house == 1 else house - 1
    after = 1 if house == 12 else house + 1
    def malefics(h: int) -> bool:
        return any(natures.get(p) == "malefic" for p in planets_in_house(positions, asc_idx, h))
    return malefics(before) and malefics(after)


PROMISE_EN = {
    "holds": "Supported",
    "available": "Some support",
    "ordinary": "Ordinary",
    "careful": "Extra care",
    "thinner": "Weaker promise",
}


def _jupiter_links(house: int, lord: str, positions: dict, asc_idx: int, chart: str) -> list[str]:
    jup = positions.get("Jupiter") or {}
    if jup.get("sign_index") is None:
        return []
    jh = whole_sign_house(jup["sign_index"], asc_idx)
    links = []
    if jh == house:
        links.append(f"Jupiter sits in this {chart} house")
    if house in _planet_aspects("Jupiter", jh):
        links.append(f"Jupiter aspects this {chart} house")
    lord_h = int((positions.get(lord) or {}).get("house") or 0)
    if lord and lord != "Jupiter":
        if jh == lord_h:
            links.append(f"Jupiter sits with {lord} in the {chart} {_nth(lord_h)}")
        elif lord_h and lord_h in _planet_aspects("Jupiter", jh):
            links.append(f"Jupiter aspects {lord} in the {chart} {_nth(lord_h)}")
    return links


def _layer(
    house: int,
    positions: dict,
    asc_idx: int,
    natures: dict,
    fruit: dict | None,
    natal_positions: dict | None = None,
    chart: str = "D1",
) -> dict:
    occ = planets_in_house(positions, asc_idx, house)
    asp = planets_aspecting_house(positions, asc_idx, house)
    lord = lord_of_house(asc_idx, house)
    lord_data = positions.get(lord) or {}
    lord_house = int(lord_data.get("house") or 0)
    lord_sign = lord_data.get("sign") or ""
    dignity = classify_sign_dignity(lord, lord_sign, float(lord_data.get("degree_in_sign") or 0))
    combust = _combust(lord, natal_positions or positions)
    dusthana = lord_house in DUSTHANA
    papa = _papakartari(house, positions, asc_idx, natures)
    ben_occ = [p for p in occ if natures.get(p) == "benefic"]
    ben_asp = [p for p in asp if natures.get(p) == "benefic"]
    mal_occ = [p for p in occ if natures.get(p) == "malefic"]
    jup = _jupiter_links(house, lord, positions, asc_idx, chart)

    if papa or (dusthana and mal_occ and not jup):
        tone = "thinner"
    elif dusthana or combust or dignity == "Debilitated" or (mal_occ and not jup and not ben_occ):
        tone = "careful"
    elif jup and (ben_occ or ben_asp) and not dusthana and not combust:
        tone = "holds"
    elif jup or ben_occ or ben_asp:
        tone = "available"
    else:
        tone = "ordinary"

    dig = f", {dignity.lower()} in {lord_sign}" if dignity in ("Exalted", "Own", "Debilitated", "Moolatrikona") and lord_sign else ""
    bits = [
        f"In {chart}, the {_nth(house)} lord is {lord}, sitting in the {chart} {_nth(lord_house)}{dig}."
    ]
    if combust:
        bits.append(f"In the natal chart, {lord} is combust.")
    if occ:
        verb = "occupies" if len(occ) == 1 else "occupy"
        bits.append(_join(occ) + f" {verb} this {chart} house.")
    else:
        bits.append(f"This {chart} house is empty.")
    if ben_asp:
        bits.append("Benefics aspect it from " + chart + ": " + _join(ben_asp) + ".")
    if jup:
        bits.append(_join(jup) + ".")
    if papa:
        bits.append(f"Malefics hem this {chart} house (Papa Kartari).")

    return {
        "house": house,
        "lord": lord,
        "lord_house": lord_house,
        "lord_sign": lord_sign,
        "dignity": dignity,
        "occupants": occ,
        "aspecting": asp,
        "jupiter": jup,
        "papakartari": papa,
        "tone": tone,
        "line": " ".join(bits),
        "navamsa_fruit": (fruit or {}).get("fruit") or "",
    }


def _cross_link(d1_lord: str, d1_house: int, d7_positions: dict) -> dict:
    seat = int((d7_positions.get(d1_lord) or {}).get("house") or 0)
    strong = seat in KENDRA or seat in TRIKONA
    return {
        "planet": d1_lord,
        "d7_house": seat,
        "kendra_or_trikona": strong,
        "line": (
            f"In D7, {d1_lord} (the D1 {_nth(d1_house)} lord) sits in the D7 {_nth(seat)}"
            + (" — a kendra or trikona, so this child is strongly promised" if strong else "")
            + "."
        ) if seat else f"{d1_lord} (the D1 {_nth(d1_house)} lord) has no D7 seat.",
    }


def _promise(d1: dict, d7: dict, cross: dict) -> tuple[str, str, str]:
    """Overall fruit. D7 kendra/trikona of the D1 lord strongly promises the child."""
    tones = {d1["tone"], d7["tone"]}
    strong = bool(cross.get("kendra_or_trikona"))
    if tones <= {"thinner"} and not strong:
        key = "thinner"
    elif strong and "thinner" in tones and "holds" not in tones:
        key = "available"
    elif strong or d1["tone"] == "holds" or d7["tone"] == "holds":
        key = "holds"
    elif "careful" in tones:
        key = "careful"
    elif "available" in tones:
        key = "available"
    else:
        key = "ordinary"
    label = PROMISE_EN[key]
    why = {
        "holds": "Supported: D1 or D7 backs this child, or the D1 lord sits well in D7.",
        "available": "Some support: a benefic or Jupiter link is there, with a weaker layer still in view.",
        "ordinary": "Ordinary: neither strongly backed nor clearly blocked.",
        "careful": "Extra care: delay or effort on this house — not a medical no.",
        "thinner": "Weaker promise: both layers are afflicted without a D7 kendra/trikona rescue.",
    }[key]
    return key, label, why


def build_children(
    natal_chart: dict,
    d7_asc: dict,
    d7_pos: dict,
) -> list[dict]:
    pp = natal_chart.get("planet_positions") or {}
    d1_asc = int((natal_chart.get("ascendant") or {}).get("sign_index") or 0)
    d7_idx = int(d7_asc.get("sign_index") or 0)
    odd = bool(d7_asc.get("odd_lagna"))
    natures_d1 = planet_natures(pp)
    natures_d7 = planet_natures(d7_pos)
    rows = []
    from agents.d7.saptamsa import child_houses
    for n, d1_h, d7_h in child_houses(odd):
        fruit = house_fruit(natal_chart, d1_h)
        d1 = _layer(d1_h, pp, d1_asc, natures_d1, fruit, natal_positions=pp, chart="D1")
        d7 = _layer(d7_h, d7_pos, d7_idx, natures_d7, None, natal_positions=pp, chart="D7")
        cross = _cross_link(d1["lord"], d1_h, d7_pos)
        promise, read_en, why = _promise(d1, d7, cross)
        rows.append({
            "n": n,
            "label": f"{ORD[n]} child",
            "d1_house": d1_h,
            "d7_house": d7_h,
            "logic": (
                f"Read the D1 {_nth(d1_h)} for this child, then the D7 {_nth(d7_h)}. "
                f"D7 counts {'forward from the 5th' if odd else 'backward from the 9th'} "
                f"because D7 lagna is {'odd' if odd else 'even'}."
            ),
            "d1": d1,
            "d7": d7,
            "cross": cross,
            "promise": promise,
            "read_en": read_en,
            "why": why,
            "fruit": why,
            "note": (
                "D7 7th is the 2nd child, never marriage. Planets named below under D7 are D7 placements only."
                if n == 2 else
                "Planets named under D1 are D1 only; under D7 are D7 only. Traditional Jyotish, not a medical result."
            ),
        })
    return rows
