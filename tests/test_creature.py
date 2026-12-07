from solo_srd.engine.creature import Attack, Creature, FixedStats


def make_goblin(max_hp: int = 7) -> Creature:
    dagger = Attack("Dagger", to_hit=4, die_count=1, die_sides=4, damage_bonus=2)
    stats = FixedStats(max_hp=max_hp, ac=12, initiative_bonus=2, attacks=(dagger,))
    return Creature(name="Goblin", stats=stats)


class TestStartingState:
    def test_defaults_to_max_hp(self):
        goblin = make_goblin(max_hp=7)
        assert goblin.health.current == 7

    def test_has_a_name(self):
        assert make_goblin().name == "Goblin"

    def test_ac_comes_from_stats(self):
        assert make_goblin().ac == 12
