import pytest

from solo_srd.engine.creature import Attack, Creature, FixedStats
from solo_srd.engine.dice import Die


def make_goblin(max_hp: int = 7) -> Creature:
    dagger = Attack("Dagger", attack_bonus=4, die_count=1, die=Die.D4, damage_bonus=2)
    stats = FixedStats(max_hp=max_hp, ac=12, initiative_bonus=2, attacks=(dagger,))
    return Creature(name="Goblin", stats=stats)


class TestStartingState:
    def test_defaults_to_max_hp(self):
        goblin = make_goblin(max_hp=7)
        assert goblin.health.current_hp == 7

    def test_has_a_name(self):
        assert make_goblin().name == "Goblin"

    def test_ac_comes_from_stats(self):
        assert make_goblin().stats.ac == 12

    def test_creatures_do_not_share_health(self):
        a = make_goblin()
        b = make_goblin()
        a.take_damage(3)
        assert b.health.current_hp == 7


class TestAttack:
    def test_zero_dice_is_error(self):
        with pytest.raises(ValueError):
            Attack("Dagger", attack_bonus=4, die_count=0, die=Die.D4)


DAGGER = Attack("Dagger", attack_bonus=4, die_count=1, die=Die.D4, damage_bonus=2)

class TestFixedStats:
    def test_zero_ac_is_error(self):
        with pytest.raises(ValueError):
            FixedStats(max_hp=7, ac=0, initiative_bonus=2, attacks=(DAGGER,))

    def test_no_attacks_is_error(self):
        with pytest.raises(ValueError):
            FixedStats(max_hp=7, ac=12, initiative_bonus=2, attacks=())
