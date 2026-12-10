import pytest
from helpers import DAGGER

from vertexkit.engine.creature import CreatureID, FixedStats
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

    def test_creatures_number_from_one(self):
        Encounter().add("Goblin", STATS)
        goblin = Encounter().add("Goblin", STATS)
        assert goblin.id == CreatureID(1)

    def test_creatures_cannot_be_modified(self):
        encounter = Encounter()
        goblin = encounter.add("Goblin", STATS)
        with pytest.raises(TypeError):
            encounter.creatures[goblin.id] = goblin  # type: ignore[index]

    def test_failed_add_stores_nothing(self):
        encounter = Encounter()
        with pytest.raises(ValueError):
            encounter.add("Goblin", STATS, current_hp=99)  # above max HP
        assert len(encounter.creatures) == 0

    def test_add_passes_creature_details_through(self):
        encounter = Encounter()
        goblin = encounter.add("Goblin", STATS, current_hp=3)
        assert goblin.name == "Goblin"
        assert goblin.stats is STATS
        assert goblin.health.current_hp == 3

    def test_creature_can_be_added_dead(self):
        encounter = Encounter()
        corpse = encounter.add("Goblin", STATS, dead=True)
        assert encounter.creatures[corpse.id].is_dead
