import itertools

from vertexkit.engine.creature import Creature, CreatureID, FixedStats


class Encounter:
    def __init__(self) -> None:
        self._ids = itertools.count(1)
        self.creatures: dict[CreatureID, Creature] = {}

    def add(self, name: str, stats: FixedStats) -> Creature:
        creature = Creature(CreatureID(next(self._ids)), name=name, stats=stats)
        self.creatures[creature.id] = creature
        return creature
