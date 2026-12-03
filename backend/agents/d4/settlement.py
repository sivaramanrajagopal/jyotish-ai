"""Client questions on D4: own vs rent, land vs built, one place, homeland vs away.

Does not name a country or count houses as a number.
"""

from __future__ import annotations

from agents.bhavat_bhavam.core import lord_of_house, planets_in_house
from agents.natal_agent import SIGNS
from agents.sitting_qa import finish
from agents.transit_score_agent import _planet_aspects

DUSTHANA = frozenset({6, 8, 12})
KENDRA = frozenset({1, 4, 7, 10})
LAND = frozenset({"Mars"})
BUILT = frozenset({"Venus", "Moon", "Jupiter"})
SHARED = frozenset({"Saturn", "Rahu", "Ketu"})
# Kalapurusha directions by sign index 0–11
DIRECTION = (
    "East", "South", "West", "North",
    "East", "South", "West", "North",
    "East", "South", "West", "North",
)


def _dir(sign_index: int) -> str:
    return DIRECTION[int(sign_index) % 12]


def _in_or_aspects(planet: str, positions: dict, asc: int, house: int) -> bool:
    data = positions.get(planet) or {}
    if data.get("sign_index") is None:
        return False
    at = int(data.get("house") or 0)
    if not at:
        return False
    if at == house:
        return True
    return house in _planet_aspects(planet, at)


def build_settlement(
    natal_chart: dict,
    d4_asc: dict,
    d4_pos: dict,
    home: dict,
) -> dict:
    pp = natal_chart.get("planet_positions") or {}
    d1_asc = int((natal_chart.get("ascendant") or {}).get("sign_index") or 0)
    d4_idx = int(d4_asc.get("sign_index") or 0)
    d1_4_sign = (d1_asc + 3) % 12
    d1_occ = planets_in_house(pp, d1_asc, 4)
    d4_occ = planets_in_house(d4_pos, d4_idx, 4)
    d1_lord_h = int(home["d1"].get("lord_house") or 0)
    d4_lord_h = int(home["d4"].get("lord_house") or 0)
    promise = home.get("promise") or "ordinary"
    strong_cross = bool(home.get("cross", {}).get("kendra_or_trikona"))
    papa = bool(home["d1"].get("papakartari") or home["d4"].get("papakartari"))
    twelfth_lord = lord_of_house(d1_asc, 12)
    twelfth_in_4 = twelfth_lord in d1_occ or twelfth_lord in d4_occ

    # Own vs rent
    both_dust = d1_lord_h in DUSTHANA and d4_lord_h in DUSTHANA
    one_dust = d1_lord_h in DUSTHANA or d4_lord_h in DUSTHANA
    if promise == "thinner" or (both_dust and not strong_cross):
        own_id, own_en = "rent", "Rent or delay is more likely"
        own_why = "The 4th lord is in a dusthana in both charts without a D4 kendra rescue."
    elif strong_cross or promise in ("holds", "available"):
        own_id, own_en = "own", "Own is supported"
        own_why = "The D1 4th lord sits well in D4, or the 4th is backed. That is capacity to hold a place, not a sale date."
    elif promise == "careful" or one_dust or papa:
        own_id, own_en = "effort", "Own after extra effort"
        own_why = "A place can be held, with delay, duty, or a spell of rent first."
    else:
        own_id, own_en = "mixed", "Own and rent both show"
        own_why = "The 4th is ordinary: a place is possible; rent and own can both appear in life."

    # Land vs built vs shared walls
    land = any(_in_or_aspects(p, pp, d1_asc, 4) or _in_or_aspects(p, d4_pos, d4_idx, 4) for p in LAND)
    built = any(_in_or_aspects(p, pp, d1_asc, 4) or _in_or_aspects(p, d4_pos, d4_idx, 4) for p in BUILT)
    shared = any(p in SHARED for p in d1_occ + d4_occ)
    if land and built:
        kind_id, kind_en = "both", "Land and a built home both show"
        kind_why = "Mars touches the 4th (plot / independent flavour) and Venus, Moon, or Jupiter touch it (built home / comfort)."
    elif land:
        kind_id, kind_en = "land", "Land or plot flavour"
        kind_why = "Mars touches the 4th. That leans land or an independent structure, not a floor-count."
    elif built:
        kind_id, kind_en = "built", "Built home flavour"
        kind_why = "Venus, Moon, or Jupiter touches the 4th. Comfort / a built house. Apartment vs independent is not a separate varga — Saturn or Rahu on the 4th can mean shared walls or delay."
    elif shared:
        kind_id, kind_en = "shared", "Shared or delayed structure"
        kind_why = "Saturn, Rahu, or Ketu on the 4th: flats, delay, or a place that is not fully yours at first. Not a legal building type."
    else:
        kind_id, kind_en = "unclear", "Kind of building is not clear"
        kind_why = "No Mars/Venus/Moon/Jupiter stamp on the 4th. Do not force apartment vs independent."

    # One place vs more — occupants, not a house-count
    n_occ = len(d1_occ) + len(d4_occ)
    if n_occ >= 2:
        count_id, count_en = "more", "More than one place is possible"
        count_why = "More than one planet sits in the D1 or D4 4th. That can mean more than one roof over a lifetime — not a number of title deeds."
    else:
        count_id, count_en = "one", "One main place is supported"
        count_why = "The 4th is not packed. One main settlement is the honest reading. This chart does not count houses or acres."

    # Homeland vs away
    away = []
    if d1_lord_h == 12:
        away.append("D1 4th lord in the 12th")
    if d4_lord_h == 12:
        away.append("D4 4th lord in the 12th")
    if twelfth_in_4:
        away.append("12th lord sits in the 4th")
    if "Rahu" in d1_occ or "Rahu" in d4_occ:
        away.append("Rahu on the 4th")
    d4_12 = planets_in_house(d4_pos, d4_idx, 12)
    if d4_12:
        away.append("Planets in the D4 12th")
    home_root = d1_lord_h in KENDRA or d4_lord_h in KENDRA or 4 in (d1_lord_h, d4_lord_h)
    if away and home_root:
        where_id, where_en = "both", "Homeland and away both show"
        where_why = "; ".join(away) + ". The 4th is still rooted. Time away, a house far from birth place, or property in two zones — not a country name."
    elif away:
        where_id, where_en = "away", "Away / abroad is stronger"
        where_why = "; ".join(away) + ". Settlement can be far from the birth place. The chart does not name a country."
    else:
        where_id, where_en = "home", "Homeland is stronger"
        where_why = "The 4th is not tied to the 12th. A place in the land of birth is the main reading."

    d1_dir = _dir(d1_4_sign)
    d4_dir = _dir(d4_idx)
    if d1_dir == d4_dir:
        place_en = f"Direction of the home (from the 4th sign) is {d1_dir}."
    else:
        place_en = f"D1 4th points {d1_dir}; D4 lagna points {d4_dir}."
    place_why = (
        f"D1 4th is {SIGNS[d1_4_sign]}; D4 rises in {d4_asc.get('sign') or SIGNS[d4_idx]}. "
        "Use direction, not a country or city name. This is not a visa or a pin code."
    )

    answers = [
        {"id": "own", "question": "Can I own, or will I rent?", "tone": own_id, "answer": own_en, "why": own_why},
        {"id": "kind", "question": "Land, independent house, or apartment?", "tone": kind_id, "answer": kind_en, "why": kind_why},
        {"id": "count", "question": "How many houses or lands?", "tone": count_id, "answer": count_en, "why": count_why},
        {"id": "where", "question": "Homeland or abroad?", "tone": where_id, "answer": where_en, "why": where_why},
        {"id": "place", "question": "Which country or place?", "tone": "direction", "answer": place_en, "why": place_why},
    ]
    answers = finish(answers, {
        "own": "Own versus rent is flavour, not a deed. Not legal advice.",
        "kind": "Land versus built is flavour from the occupants. Not a floor plan.",
        "count": "This is not a count of deeds or a price.",
        "where": "Near home versus away is flavour. Live-away chapters sit on Away (12th). Not a visa or a country name.",
        "place": "Use direction from the 4th sign, not a country or city.",
    })
    return {
        "own": own_id,
        "kind": kind_id,
        "count": count_id,
        "where": where_id,
        "direction_d1": d1_dir,
        "direction_d4": d4_dir,
        "answers": answers,
        "limit": (
            "Natal promise first. Dasha says when a buy or move can ripen. "
            "Live-away is Away (12th). No country name, no count of deeds, not legal advice."
        ),
    }
