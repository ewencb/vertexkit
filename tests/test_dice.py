import pytest

from solo_srd.engine.dice import Dice


def test_d20_stays_in_range():
    dice = Dice(seed=1)
    for _ in range(1000):
        result = dice.roll(1, 20)
        assert 1 <= result <= 20


def test_same_seed_gives_same_rolls():
    a = Dice(seed=42)
    b = Dice(seed=42)
    rolls_a = [a.roll(1, 20) for _ in range(10)]
    rolls_b = [b.roll(1, 20) for _ in range(10)]
    assert rolls_a == rolls_b


def test_3d6_stays_in_range():
    dice = Dice(seed=1)
    for _ in range(1000):
        assert 3 <= dice.roll(3, 6) <= 18


def test_zero_sides_is_an_error():
    with pytest.raises(ValueError):
        Dice().roll(1, 0)


def test_zero_dice_is_an_error():
    with pytest.raises(ValueError):
        Dice().roll(0, 6)
