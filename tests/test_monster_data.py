"""Checks on the generated src/vertexkit/data/monsters.json."""

from functools import cache
from importlib.resources import files

from vertexkit.schema import MonsterFile


@cache
def monster_file() -> MonsterFile:
    data = files("vertexkit").joinpath("data", "monsters.json").read_bytes()
    return MonsterFile.model_validate_json(data)


def test_shipped_monsters_fit_the_schema():
    assert len(monster_file().monsters) > 300


def test_saving_throw_proficiency_matches_challenge_rating():
    # Proficient saves are ability modifier + proficiency bonus, and the bonus
    # follows from CR: this checks the data and ChallengeRating against each other.
    wrong = []
    for key, monster in monster_file().monsters.items():
        for ability, save in monster.saving_throws.items():
            modifier = (getattr(monster.abilities, ability) - 10) // 2
            proficiency = save - modifier
            if (
                proficiency
                and proficiency != monster.challenge_rating.proficiency_bonus
            ):
                wrong.append(f"{key} {ability}: +{proficiency}")
    assert wrong == []
