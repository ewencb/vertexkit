from typing import Any

import pytest
from pydantic import ValidationError

from vertexkit.engine.challenge import ChallengeRating
from vertexkit.schema import Monster

BITE = {
    "name": "Bite",
    "desc": "Melee Attack Roll: +4, reach 5 ft. 5 (1d6 + 2) Piercing damage.",
    "parsed": True,
    "activation": {"type": "action"},
    "target": {"reach": 5},
    "resolution": {"type": "attack", "kind": "melee", "bonus": 4},
    "on_hit": [{"type": "damage", "roll": "1d6 + 2", "damage_type": "piercing"}],
}


def wolf(**changes: Any) -> dict[str, Any]:
    return {
        "name": "Wolf",
        "size": "medium",
        "type": "beast",
        "alignment": "unaligned",
        "challenge_rating": 0.25,
        "ac": 12,
        "max_hp": 11,
        "initiative_bonus": 2,
        "abilities": {
            "strength": 14,
            "dexterity": 15,
            "constitution": 12,
            "intelligence": 3,
            "wisdom": 12,
            "charisma": 6,
        },
        "speed": {"walk": 40},
        "senses": {"darkvision": 60, "passive_perception": 15},
        "actions": {"bite": BITE},
    } | changes


def test_valid_monster():
    monster = Monster.model_validate(wolf())
    assert monster.challenge_rating is ChallengeRating.CR_1_4
    assert monster.actions["bite"].on_hit[0].type == "damage"


def test_survives_a_json_round_trip():
    monster = Monster.model_validate(wolf())
    json = monster.model_dump_json(exclude_defaults=True)
    assert Monster.model_validate_json(json) == monster


def test_unknown_field_is_an_error():
    with pytest.raises(ValidationError, match="max_hpp"):
        Monster.model_validate(wolf(max_hpp=3))


def test_impossible_challenge_rating_is_an_error():
    with pytest.raises(ValidationError, match="challenge_rating"):
        Monster.model_validate(wolf(challenge_rating=0.3))


def test_impossible_dice_are_an_error():
    bite = BITE | {"on_hit": [{"type": "damage", "roll": "1d7", "damage_type": "fire"}]}
    with pytest.raises(ValidationError, match="roll"):
        Monster.model_validate(wolf(actions={"bite": bite}))


def test_outcomes_must_fit_the_resolution():
    bite = BITE | {"on_fail": [{"type": "half_damage"}]}
    with pytest.raises(ValidationError, match="on_fail needs a matching resolution"):
        Monster.model_validate(wolf(actions={"bite": bite}))


def test_multiattack_must_name_real_actions():
    multiattack = {
        "name": "Multiattack",
        "desc": "The wolf makes two Claw attacks.",
        "parsed": True,
        "activation": {"type": "action"},
        "sequence": [{"choose": ["claw"], "count": 2}],
    }
    with pytest.raises(ValidationError, match="unknown action 'claw'"):
        Monster.model_validate(wolf(actions={"bite": BITE, "multiattack": multiattack}))
