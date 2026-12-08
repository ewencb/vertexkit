import pytest

from vertexkit.engine.health import Health


class TestStartState:
    def test_current_is_maximum_by_default(self):
        health = Health(10)
        assert health.current_hp == 10
        assert health.max_hp == 10

    def test_current_above_max_is_error(self):
        with pytest.raises(ValueError):
            Health(10, current_hp=12)

    def test_start_wounded(self):
        health = Health(10, current_hp=4)
        assert health.current_hp == 4
        assert health.max_hp == 10

    def test_negative_current_is_error(self):
        with pytest.raises(ValueError):
            Health(10, current_hp=-1)

    def test_maximum_must_be_positive(self):
        with pytest.raises(ValueError):
            Health(0)


class TestDamage:
    def test_reduces_hp(self):
        health = Health(10)
        health.take_damage(3)
        assert health.current_hp == 7

    def test_stops_at_zero(self):
        health = Health(10)
        health.take_damage(15)
        assert health.current_hp == 0

    def test_negative_is_error(self):
        with pytest.raises(ValueError):
            Health(10).take_damage(-5)

    def test_zero_changes_nothing(self):
        health = Health(10)
        health.take_damage(0)
        assert health.current_hp == 10


class TestHealing:
    def test_restores_hp(self):
        health = Health(10)
        health.take_damage(6)
        health.heal(4)
        assert health.current_hp == 8

    def test_stops_at_maximum(self):
        health = Health(10)
        health.take_damage(2)
        health.heal(10)
        assert health.current_hp == 10

    def test_negative_is_error(self):
        with pytest.raises(ValueError):
            Health(10).heal(-3)


class TestTempHP:
    def test_starts_with_zero_by_default(self):
        health = Health(10)
        assert health.temp_hp == 0

    def test_negative_is_error(self):
        with pytest.raises(ValueError):
            Health(10, temp_hp=-1)

    def test_start_with_temp(self):
        health = Health(10, temp_hp=5)
        assert health.temp_hp == 5

    def test_absorbs_damage_first(self):
        health = Health(10)
        health.gain_temp_hp(5)
        health.take_damage(3)
        assert health.temp_hp == 2
        assert health.current_hp == 10

    def test_damage_spills_over(self):
        health = Health(10)
        health.gain_temp_hp(5)
        health.take_damage(8)
        assert health.temp_hp == 0
        assert health.current_hp == 7

    def test_keeps_the_higher_amount(self):
        health = Health(10)
        health.gain_temp_hp(5)
        health.gain_temp_hp(3)
        assert health.temp_hp == 5

    def test_does_not_stack(self):
        health = Health(10)
        health.gain_temp_hp(3)
        health.gain_temp_hp(5)
        assert health.temp_hp == 5

    def test_healing_does_not_restore(self):
        health = Health(10)
        health.gain_temp_hp(5)
        health.take_damage(8)  # temp 0, current 7
        health.heal(5)
        assert health.current_hp == 10
        assert health.temp_hp == 0

    def test_negative_gain_is_error(self):
        with pytest.raises(ValueError):
            Health(10).gain_temp_hp(-2)


class TestDownAndDead:
    def test_start_down(self):
        health = Health(10, current_hp=0)
        assert health.is_down

    def test_start_dead(self):
        health = Health(10, dead=True)
        assert health.is_dead
        assert health.current_hp == 0

    def test_dead_with_hp_is_error(self):
        with pytest.raises(ValueError):
            Health(10, current_hp=5, dead=True)

    def test_down_at_zero(self):
        health = Health(10)
        health.take_damage(10)
        assert health.is_down

    def test_not_down_above_zero(self):
        health = Health(10)
        health.take_damage(9)
        assert not health.is_down

    def test_healing_gets_creature_up(self):
        health = Health(10)
        health.take_damage(10)
        health.heal(1)
        assert not health.is_down

    def test_leftover_damage_equal_to_max_kills(self):
        health = Health(10, current_hp=4)
        health.take_damage(14)
        assert health.is_dead

    def test_leftover_damage_below_max_does_not_kill(self):
        health = Health(10, current_hp=4)
        health.take_damage(13)
        assert health.is_down
        assert not health.is_dead

    def test_temporary_absorbs_before_massive_damage(self):
        health = Health(10, current_hp=4, temp_hp=5)
        health.take_damage(14)  # 5 to temp, 9 left over to HP
        assert health.is_down
        assert not health.is_dead

    def test_down_even_with_temporary(self):
        health = Health(10)
        health.take_damage(10)
        health.gain_temp_hp(5)
        assert health.is_down

    def test_healing_does_not_revive_dead(self):
        health = Health(10, current_hp=4)
        health.take_damage(14)
        health.heal(5)
        assert health.is_dead
        assert health.current_hp == 0

    def test_damage_does_nothing_to_the_dead(self):
        health = Health(10, dead=True, temp_hp=3)
        health.take_damage(5)
        assert health.temp_hp == 3
