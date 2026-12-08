from helpers import DAGGER, LoadedDice, make_goblin

from vertexkit.engine.actions import AttackAction


class TestAttackAction:
    def test_hit_reduces_hp(self):
        attacker = make_goblin()
        target = make_goblin(max_hp=10, ac=12)
        dice = LoadedDice(15, 3)
        AttackAction(DAGGER).execute(attacker, target, dice)
        assert target.health.current_hp == 5
