"""Shoe Outfit Matcher — pick the right shoes for an outfit and occasion.

Scores candidate shoes on formality match, colour coordination with
the outfit palette, weather suitability and walking comfort, then
recommends the best pair with an explanation.
"""
from dataclasses import dataclass

NEUTRAL_COLOURS = {"black", "white", "brown", "tan", "nude", "grey", "navy"}
# Colours that clash when worn together in large blocks
CLASHES = [({"red", "orange"}), ({"pink", "red"}), ({"purple", "yellow"}),
           ({"green", "red"}), ({"orange", "pink"})]


@dataclass
class Shoe:
    name: str
    colour: str
    formality: int      # 1 sporty .. 5 black-tie
    weatherproof: bool
    comfort: int        # 1-10 for long walking
    open_toe: bool = False


@dataclass
class Outfit:
    description: str
    colours: list[str]
    formality: int
    raining: bool
    walking_km: float


def colour_score(shoe: Shoe, outfit: Outfit) -> tuple[int, str]:
    if shoe.colour in outfit.colours:
        return 30, "matches an outfit colour"
    if shoe.colour in NEUTRAL_COLOURS:
        return 26, "neutral goes with everything"
    for clash in CLASHES:
        if shoe.colour in clash and any(c in clash and c != shoe.colour
                                        for c in outfit.colours):
            return 2, f"{shoe.colour} clashes with the outfit palette"
    return 18, "adds a deliberate colour accent"


def score_shoe(shoe: Shoe, outfit: Outfit) -> tuple[int, list[str]]:
    score, notes = 0, []
    gap = abs(shoe.formality - outfit.formality)
    score += max(0, 35 - gap * 14)
    notes.append("formality spot-on" if gap == 0 else f"formality off by {gap}")
    c_score, c_note = colour_score(shoe, outfit)
    score += c_score
    notes.append(c_note)
    if outfit.raining:
        if shoe.weatherproof and not shoe.open_toe:
            score += 20
            notes.append("weatherproof for rain")
        else:
            notes.append("not suitable for rain")
    else:
        score += 15
    comfort_weight = min(15, outfit.walking_km * 2)
    score += round(shoe.comfort / 10 * comfort_weight)
    if outfit.walking_km >= 4:
        notes.append(f"comfort {shoe.comfort}/10 for {outfit.walking_km} km walking")
    return min(100, score), notes


def recommend(shoes: list[Shoe], outfit: Outfit) -> list[tuple[Shoe, int, list[str]]]:
    return sorted(((s, *score_shoe(s, outfit)) for s in shoes),
                  key=lambda t: t[1], reverse=True)


if __name__ == "__main__":
    shoes = [
        Shoe("White sneakers", "white", 2, False, 9),
        Shoe("Brown leather loafers", "brown", 4, True, 7),
        Shoe("Black oxford shoes", "black", 5, True, 5),
        Shoe("Red running shoes", "red", 1, False, 10),
        Shoe("Tan suede desert boots", "tan", 3, False, 8),
        Shoe("Navy canvas slip-ons", "navy", 2, False, 6),
    ]
    outfit = Outfit("Navy blazer, white shirt, beige chinos",
                    ["navy", "white", "beige"], formality=4,
                    raining=True, walking_km=5)
    print("=== Shoe Outfit Matcher ===")
    print(f"Outfit: {outfit.description}")
    print(f"Formality {outfit.formality}/5, raining: {outfit.raining}, "
          f"walking {outfit.walking_km} km\n")
    for shoe, score, notes in recommend(shoes, outfit):
        print(f"{shoe.name:28s} {score:3d}/100 — {'; '.join(notes)}")
    best = recommend(shoes, outfit)[0]
    print(f"\nRecommended: {best[0].name} ({best[1]}/100)")
