import itertools
from collections.abc import Mapping
from types import MappingProxyType

from vertexkit.engine.creature import Creature, CreatureID, FixedStats


class Encounter:
    def __init__(self) -> None:
        self._ids = itertools.count(1)
        self._creatures: dict[CreatureID, Creature] = {}

    @property
    def creatures(self) -> Mapping[CreatureID, Creature]:
        return MappingProxyType(self._creatures)

    def add(
        self,
        name: str,
        stats: FixedStats,
        *,
        current_hp: int | None = None,
        dead: bool = False,
    ) -> Creature:
        creature = Creature(
            CreatureID(next(self._ids)),
            name=name,
            stats=stats,
            current_hp=current_hp,
            dead=dead,
        )
        self._creatures[creature.id] = creature
        return creature
