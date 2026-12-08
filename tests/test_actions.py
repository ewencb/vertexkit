from helpers import DAGGER, LoadedDice, make_goblin

from vertexkit.engine.actions import AttackAction
from vertexkit.engine.events import RollEvent


class TestAttackAction:
    def test_hit_reduces_hp(self):
        attacker = make_goblin()
        target = make_goblin(max_hp=10, ac=12)
        dice = LoadedDice(15, 3)
        AttackAction(DAGGER).execute(attacker, target, dice)
        assert target.health.current_hp == 5

    def test_damage_part_keeps_the_faces(self):
        attacker = make_goblin()
        target = make_goblin(max_hp=20)
        dice = LoadedDice(20, 3, 4)   # crit, then two d4s
        events = AttackAction(DAGGER).execute(attacker, target, dice)
        roll = next(e for e in events if isinstance(e, RollEvent))
        assert roll.parts[0].faces == (3, 4)
