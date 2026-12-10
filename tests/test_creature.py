import pytest
from helpers import DAGGER, make_goblin

from vertexkit.engine.creature import Attack, FixedStats
from vertexkit.engine.dice import Die

# Test goblin (from tests/helpers.py)
# ------------------------------------
# HP 7
# AC 12
# Initiative +2
# Dagger: +4 attack bonus, 1d4 + 2 damage


class TestStartingState:
    def test_defaults_to_max_hp(self):
        goblin = make_goblin(1)
        assert goblin.health.current_hp == 7

    def test_has_a_name(self):
        assert make_goblin(1).name == "Goblin"

    def test_ac_comes_from_stats(self):
        assert make_goblin(1).ac == 12

    def test_creatures_do_not_share_health(self):
        a = make_goblin(1)
        b = make_goblin(2)
        a.take_damage(3)
        assert b.health.current_hp == 7


class TestAttack:
    def test_zero_dice_is_error(self):
        with pytest.raises(ValueError):
            Attack("Dagger", attack_bonus=4, die_count=0, die=Die.D4)


class TestFixedStats:
    def test_zero_ac_is_error(self):
        with pytest.raises(ValueError):
            FixedStats(max_hp=7, ac=0, initiative_bonus=2, attacks=(DAGGER,))

    def test_no_attacks_is_error(self):
        with pytest.raises(ValueError):
            FixedStats(max_hp=7, ac=12, initiative_bonus=2, attacks=())


class TestHealth:
    def test_take_damage(self):
        goblin = make_goblin(1)
        goblin.take_damage(3)
        assert goblin.health.current_hp == 4

    def test_can_start_wounded(self):
        goblin = make_goblin(1, current_hp=3)
        assert goblin.health.current_hp == 3

    def test_can_heal(self):
        goblin = make_goblin(1, current_hp=3)
        goblin.heal(2)
        assert goblin.health.current_hp == 5

    def test_is_down_at_zero_hp(self):
        goblin = make_goblin(1)
        goblin.take_damage(7)
        assert goblin.is_down

    def test_can_start_dead(self):
        goblin = make_goblin(dead=True)
        assert goblin.is_dead
        assert goblin.health.current_hp == 0
