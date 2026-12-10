from collections.abc import Sequence

from vertexkit.engine.creature import Attack, Creature, CreatureID, FixedStats
from vertexkit.engine.dice import Dice, Die
from vertexkit.engine.events import GameEvent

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


def first[T](events: Sequence[GameEvent], kind: type[T]) -> T:
    found = next((e for e in events if isinstance(e, kind)), None)
    assert found is not None, f"no {kind.__name__} in {events}"
    return found


def has(events: Sequence[GameEvent], kind: type[GameEvent]) -> bool:
    return any(isinstance(e, kind) for e in events)


class LoadedDice(Dice):
    def __init__(self, *faces: int) -> None:
        super().__init__()
        self._faces = list(faces)
        self.rolls: list[tuple[int, Die]] = []

    def roll(self, count: int, die: Die) -> tuple[int, ...]:
        if count > len(self._faces):
            raise AssertionError(
                f"Asked for {count}d{die.value}, only {len(self._faces)} faces left"
            )
        faces = tuple(self._faces.pop(0) for _ in range(count))
        for face in faces:
            if not 1 <= face <= die:
                raise AssertionError(f"Face {face} isn't possible on a d{die.value}")
        self.rolls.append((count, die))
        return faces

    @property
    def used_up(self) -> bool:
        return not self._faces
