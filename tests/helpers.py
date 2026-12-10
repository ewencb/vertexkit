from vertexkit.engine.creature import Attack, Creature, CreatureID, FixedStats
from vertexkit.engine.dice import Dice, Die

DAGGER = Attack("Dagger", attack_bonus=4, die_count=1, die=Die.D4, damage_bonus=2)


def make_goblin(
    id: int = 1,
    *,
    current_hp: int | None = None,
    max_hp: int = 7,
    ac: int = 12,
    initiative_bonus: int = 2,
    dead: bool = False,
) -> Creature:
    stats = FixedStats(
        max_hp=max_hp, ac=ac, initiative_bonus=initiative_bonus, attacks=(DAGGER,)
    )
    return Creature(
        id=CreatureID(id), name="Goblin", stats=stats, current_hp=current_hp, dead=dead
    )


def first[T](events: list, kind: type[T]) -> T:
    return next(e for e in events if isinstance(e, kind))


def has(events, kind) -> bool:
    return any(isinstance(e, kind) for e in events)


class LoadedDice(Dice):
    def __init__(self, *faces: int) -> None:
        super().__init__()
        self._faces = list(faces)

    def roll(self, count: int, die: Die) -> tuple[int, ...]:
        return tuple(self._faces.pop(0) for _ in range(count))
