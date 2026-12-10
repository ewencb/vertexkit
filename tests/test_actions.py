import pytest
from helpers import DAGGER, LoadedDice, first, has, make_goblin

from vertexkit.engine.actions import AttackAction
from vertexkit.engine.errors import InvalidActionError
from vertexkit.engine.events import (
    CheckEvent,
    DamageEvent,
    DeathEvent,
    DownEvent,
    RollEvent,
)

# Test goblin (from tests/helpers.py)
# ------------------------------------
# HP 7
# AC 12
# Initiative +2
# Dagger: +4 attack bonus, 1d4 + 2 damage


class TestAttackAction:
    def test_total_above_ac_hits(self):
        attacker = make_goblin(1)
        target = make_goblin(2)
        dice = LoadedDice(15, 3)  # 15 + 4 = 19 hits AC 12; 3 + 2 = 5 damage
        AttackAction(DAGGER).execute(attacker, target, dice)
        assert target.health.current_hp == 2  # 7 - 5

    def test_total_equal_to_ac_hits(self):
        attacker = make_goblin(1)
        target = make_goblin(2)
        dice = LoadedDice(8, 3)  # 8 + 4 = 12 meets AC 12; 3 + 2 = 5 damage
        AttackAction(DAGGER).execute(attacker, target, dice)
        assert target.health.current_hp == 2  # 7 - 5

    def test_total_below_ac_misses(self):
        attacker = make_goblin(1)
        target = make_goblin(2)
        dice = LoadedDice(7)  # 7 + 4 = 11 misses AC 12
        AttackAction(DAGGER).execute(attacker, target, dice)
        assert target.health.current_hp == 7

    def test_natural_20_hits_even_above_total(self):
        attacker = make_goblin(1)
        target = make_goblin(2, ac=30)
        dice = LoadedDice(20, 1, 1)  # nat 20 hits AC 30; crit 2d4 (1, 1) + 2 = 4
        AttackAction(DAGGER).execute(attacker, target, dice)
        assert target.health.current_hp == 3  # 7 - 4

    def test_natural_1_misses_even_below_total(self):
        attacker = make_goblin(1)
        target = make_goblin(2, ac=2)
        dice = LoadedDice(1)  # nat 1 misses, though 1 + 4 = 5 beats AC 2
        AttackAction(DAGGER).execute(attacker, target, dice)
        assert target.health.current_hp == 7

    def test_miss_returns_only_check(self):
        attacker = make_goblin(1)
        target = make_goblin(2)
        dice = LoadedDice(7)  # 7 + 4 = 11 misses AC 12
        events = AttackAction(DAGGER).execute(attacker, target, dice)
        assert len(events) == 1
        assert isinstance(events[0], CheckEvent)

    def test_drop_to_zero_emits_down_event(self):
        attacker = make_goblin(1)
        target = make_goblin(2, current_hp=5)
        dice = LoadedDice(19, 3)  # 19 + 4 = 23 hits; 3 + 2 = 5 damage, 5 HP to 0
        events = AttackAction(DAGGER).execute(attacker, target, dice)
        assert has(events, DownEvent)
        assert not has(events, DeathEvent)

    def test_already_down_emits_no_down_event(self):
        attacker = make_goblin(1)
        target = make_goblin(2, current_hp=0)
        dice = LoadedDice(19, 3)  # 19 + 4 = 23 hits; 3 + 2 = 5 damage, 5 HP to 0
        events = AttackAction(DAGGER).execute(attacker, target, dice)
        assert not has(events, DownEvent)
        assert not has(events, DeathEvent)

    def test_massive_damage_emits_death_event(self):
        attacker = make_goblin(1)
        target = make_goblin(2, current_hp=0)
        dice = LoadedDice(20, 4, 4)  # 20 + 4 = 24 crit hits; 4 + 4 + 2 = 10 damage
        events = AttackAction(DAGGER).execute(attacker, target, dice)
        assert has(events, DeathEvent)

    def test_massive_damage_from_above_zero_emits_down_then_death(self):
        attacker = make_goblin(1)
        target = make_goblin(2, current_hp=3)
        # crit: 4 + 4 + 2 = 10; 3 to reach 0, 7 left = max HP
        dice = LoadedDice(20, 4, 4)
        events = AttackAction(DAGGER).execute(attacker, target, dice)
        assert events[-2:] == [DownEvent(target.id), DeathEvent(target.id)]

    def test_check_records_critical(self):
        attacker = make_goblin(1)
        target = make_goblin(2)
        dice = LoadedDice(20, 4, 4)  # nat 20; crit 2d4 (4, 4) + 2 = 10 damage
        events = AttackAction(DAGGER).execute(attacker, target, dice)
        check = first(events, CheckEvent)
        assert check.critical

    def test_ordinary_hit_is_not_critical(self):
        attacker = make_goblin(1)
        target = make_goblin(2)
        dice = LoadedDice(15, 3)  # 15 + 4 = 19 hits AC 12, not a nat 20
        events = AttackAction(DAGGER).execute(attacker, target, dice)
        check = first(events, CheckEvent)
        assert not check.critical

    def test_damage_part_keeps_the_faces(self):
        attacker = make_goblin(1)
        target = make_goblin(2)
        dice = LoadedDice(20, 3, 4)  # nat 20; crit 2d4 shows (3, 4)
        events = AttackAction(DAGGER).execute(attacker, target, dice)
        roll = first(events, RollEvent)
        assert roll.parts[0].faces == (3, 4)

    def test_events_name_attacker_and_target(self):
        attacker = make_goblin(1)
        target = make_goblin(2)
        events = AttackAction(DAGGER).execute(attacker, target, LoadedDice(15, 3))
        assert first(events, CheckEvent).actor == attacker.id
        assert first(events, DamageEvent) == DamageEvent(target.id, 5, 2)

    def test_dead_cant_attack(self):
        attacker = make_goblin(1, dead=True)
        target = make_goblin(2)
        with pytest.raises(InvalidActionError, match="can't attack: it's dead"):
            AttackAction(DAGGER).execute(attacker, target, LoadedDice(15, 3))

    def test_down_cant_attack(self):
        attacker = make_goblin(1, current_hp=0)
        target = make_goblin(2)
        with pytest.raises(InvalidActionError, match="can't attack: it's down"):
            AttackAction(DAGGER).execute(attacker, target, LoadedDice(15, 3))

    def test_cant_attack_dead(self):
        attacker = make_goblin(1)
        target = make_goblin(2, dead=True)
        with pytest.raises(InvalidActionError, match="Can't attack creature"):
            AttackAction(DAGGER).execute(attacker, target, LoadedDice())
