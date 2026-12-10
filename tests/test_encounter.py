from helpers import DAGGER

from vertexkit.engine.creature import FixedStats
from vertexkit.engine.encounter import Encounter

STATS = FixedStats(max_hp=7, ac=12, initiative_bonus=2, attacks=(DAGGER,))


class TestEncounter:
    def test_creature_can_be_added(self):
        encounter = Encounter()
        goblin = encounter.add("Goblin", STATS)
        target = encounter.add("Goblin", STATS)

        assert goblin.id != target.id
        assert encounter.creatures[goblin.id] is goblin
        assert encounter.creatures[target.id] is target
        assert len(encounter.creatures) == 2
