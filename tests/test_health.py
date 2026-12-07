import pytest

from solo_srd.engine.health import Health

# Starting State

def test_starts_at_maximum_by_default():
    health = Health(10)
    assert health.current == 10
    assert health.maximum == 10


def test_current_above_max_is_error():
    with pytest.raises(ValueError):
        Health(10, current=12)


def test_can_start_wounded():
    health = Health(10, current=4)
    assert health.current == 4
    assert health.maximum == 10


def test_negative_current_is_error():
    with pytest.raises(ValueError):
        Health(10, current=-1)


def test_maximum_must_be_positive():
    with pytest.raises(ValueError):
        Health(0)


# Damage

def test_damage_reduces_hp():
    health = Health(10)
    health.take_damage(3)
    assert health.current == 7


def test_damage_stops_at_zero():
    health = Health(10)
    health.take_damage(15)
    assert health.current == 0


def test_negative_damage_is_error():
    with pytest.raises(ValueError):
        Health(10).take_damage(-5)


def test_zero_damage_changes_nothing():
    health = Health(10)
    health.take_damage(0)
    assert health.current == 10


# Healing

def test_healing_restores_hp():
    health = Health(10)
    health.take_damage(6)
    health.heal(4)
    assert health.current == 8


def test_healing_stops_at_maximum():
    health = Health(10)
    health.take_damage(2)
    health.heal(10)
    assert health.current == 10


def test_negative_healing_is_an_error():
    with pytest.raises(ValueError):
        Health(10).heal(-3)


# Temporary HP

def test_starts_with_no_temp_by_default():
    health = Health(10)
    assert health.temporary == 0


def test_negative_temporary_is_error():
    with pytest.raises(ValueError):
        Health(10, temporary=-1)


def test_can_start_with_temp():
    health = Health(10, temporary=5)
    assert health.temporary == 5


def test_temporary_absorbs_damage_first():
    health = Health(10)
    health.gain_temporary(5)
    health.take_damage(3)
    assert health.temporary == 2
    assert health.current == 10


def test_damage_spills_over_temporary():
    health = Health(10)
    health.gain_temporary(5)
    health.take_damage(8)
    assert health.temporary == 0
    assert health.current == 7


def test_temporary_keeps_the_higher_amount():
    health = Health(10)
    health.gain_temporary(5)
    health.gain_temporary(3)
    assert health.temporary == 5


def test_temporary_does_not_stack():
    health = Health(10)
    health.gain_temporary(3)
    health.gain_temporary(5)
    assert health.temporary == 5


def test_healing_does_not_restore_temporary():
    health = Health(10)
    health.gain_temporary(5)
    health.take_damage(8)   # temp 0, current 7
    health.heal(5)
    assert health.current == 10
    assert health.temporary == 0


# Down & Dead

def test_can_start_down():
    health = Health(10, current=0)
    assert health.is_down


def test_is_down_at_zero():
    health = Health(10)
    health.take_damage(10)
    assert health.is_down


def test_not_down_above_zero():
    health = Health(10)
    health.take_damage(9)
    assert not health.is_down


def test_healing_gets_you_up():
    health = Health(10)
    health.take_damage(10)
    health.heal(1)
    assert not health.is_down


def test_leftover_damage_equal_to_max_kills():
    health = Health(10, current=4)
    health.take_damage(14)
    assert health.is_dead


def test_leftover_damage_below_max_does_not_kill():
    health = Health(10, current=4)
    health.take_damage(13)
    assert health.is_down
    assert not health.is_dead


def test_temporary_absorbs_before_massive_damage():
    health = Health(10, current=4, temporary=5)
    health.take_damage(14)         # 5 to temp, 9 left over to HP
    assert health.is_down
    assert not health.is_dead


def test_down_even_with_temporary():
    health = Health(10)
    health.take_damage(10)
    health.gain_temporary(5)
    assert health.is_down


def test_healing_does_not_revive_dead():
    health = Health(10, current=4)
    health.take_damage(14)
    health.heal(5)
    assert health.is_dead
    assert health.current == 0
