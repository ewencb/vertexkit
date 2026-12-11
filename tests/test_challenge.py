import pytest

from vertexkit.engine.challenge import ChallengeRating as CR


@pytest.mark.parametrize(
    ("cr", "bonus"),
    [
        (CR.CR_0, 2),
        (CR.CR_1_8, 2),
        (CR.CR_4, 2),
        (CR.CR_5, 3),
        (CR.CR_8, 3),
        (CR.CR_9, 4),
        (CR.CR_13, 5),
        (CR.CR_17, 6),
        (CR.CR_21, 7),
        (CR.CR_25, 8),
        (CR.CR_29, 9),
        (CR.CR_30, 9),
    ],
)
def test_proficiency_bonus(cr: CR, bonus: int):
    assert cr.proficiency_bonus == bonus


def test_xp():
    assert CR.CR_1_4.xp == 50
    assert CR.CR_1.xp == 200
    assert CR.CR_30.xp == 155000


def test_displays_as_a_fraction():
    assert str(CR.CR_1_4) == "1/4"
    assert str(CR.CR_10) == "10"


def test_sorts_by_value():
    assert sorted([CR.CR_10, CR.CR_1_8, CR.CR_1]) == [CR.CR_1_8, CR.CR_1, CR.CR_10]


def test_looked_up_by_number():
    assert CR(0.25) is CR.CR_1_4
    assert CR(1) is CR.CR_1
