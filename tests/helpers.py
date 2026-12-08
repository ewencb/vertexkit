from vertexkit.engine.creature import Attack, Creature, FixedStats
from vertexkit.engine.dice import Dice, Die

DAGGER = Attack("Dagger", attack_bonus=4, die_count=1, die=Die.D4, damage_bonus=2)


def make_goblin(
    max_hp: int = 7, ac: int = 12, current_hp: int | None = None
) -> Creature:
    stats = FixedStats(max_hp=max_hp, ac=ac, initiative_bonus=2, attacks=(DAGGER,))
    return Creature(name="Goblin", stats=stats, current_hp=current_hp)


class LoadedDice(Dice):
    def __init__(self, *faces: int) -> None:
        super().__init__()
        self._faces = list(faces)

    def roll(self, count: int, die: Die) -> tuple[int, ...]:
        return tuple(self._faces.pop(0) for _ in range(count))
