import pytest

from vertexkit.engine.dice import Dice, Die


def test_d20_stays_in_range():
    dice = Dice(seed=1)
    for _ in range(1000):
        (face,) = dice.roll(1, Die.D20)
        assert 1 <= face <= 20


def test_3d6_stays_in_range():
    dice = Dice(seed=1)
    for _ in range(1000):
        faces = dice.roll(3, Die.D6)
        assert len(faces) == 3
        assert all(1 <= face <= 6 for face in faces)


def test_same_seed_gives_same_rolls():
    a = Dice(seed=42)
    b = Dice(seed=42)
    rolls_a = [a.roll(1, Die.D20) for _ in range(10)]
    rolls_b = [b.roll(1, Die.D20) for _ in range(10)]
    assert rolls_a == rolls_b


def test_zero_dice_is_an_error():
    with pytest.raises(ValueError):
        Dice().roll(0, Die.D6)
