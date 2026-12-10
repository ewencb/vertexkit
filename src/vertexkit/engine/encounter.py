import itertools
from collections.abc import Mapping
from types import MappingProxyType

from vertexkit.engine.creature import Creature, CreatureID


class Encounter:
    def __init__(self) -> None:
        self._ids = itertools.count(1)
        self._creatures: dict[CreatureID, Creature] = {}

    @property
    def creatures(self) -> Mapping[CreatureID, Creature]:
        return MappingProxyType(self._creatures)
