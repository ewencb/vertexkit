import pytest
from helpers import DAGGER

from vertexkit.engine.combat import Combat
from vertexkit.engine.creature import CreatureID, FixedStats

STATS = FixedStats(max_hp=7, ac=12, initiative_bonus=2, attacks=(DAGGER,))


class TestCombat:
    def test_creature_can_be_added(self):
        combat = Combat()
        goblin = combat.add("Goblin", STATS)
        target = combat.add("Goblin", STATS)

        assert goblin.id != target.id
        assert combat.creatures[goblin.id] is goblin
        assert combat.creatures[target.id] is target
        assert len(combat.creatures) == 2

    def test_creatures_number_from_one(self):
        Combat().add("Goblin", STATS)
        goblin = Combat().add("Goblin", STATS)
        assert goblin.id == CreatureID(1)

    def test_creatures_cannot_be_modified(self):
        combat = Combat()
        goblin = combat.add("Goblin", STATS)
        with pytest.raises(TypeError):
            combat.creatures[goblin.id] = goblin  # type: ignore[index]

    def test_failed_add_stores_nothing(self):
        combat = Combat()
        with pytest.raises(ValueError):
            combat.add("Goblin", STATS, current_hp=99)  # above max HP
        assert len(combat.creatures) == 0

    def test_add_passes_creature_details_through(self):
        combat = Combat()
        goblin = combat.add("Goblin", STATS, current_hp=3)
        assert goblin.name == "Goblin"
        assert goblin.stats is STATS
        assert goblin.health.current_hp == 3

    def test_creature_can_be_added_dead(self):
        combat = Combat()
        corpse = combat.add("Goblin", STATS, dead=True)
        assert combat.creatures[corpse.id].is_dead
