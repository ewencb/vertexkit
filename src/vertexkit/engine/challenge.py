from enum import Enum
from fractions import Fraction


class ChallengeRating(Enum):
    """The 34 challenge ratings in the SRD"""

    CR_0 = 0.0
    CR_1_8 = 0.125
    CR_1_4 = 0.25
    CR_1_2 = 0.5
    CR_1 = 1.0
    CR_2 = 2.0
    CR_3 = 3.0
    CR_4 = 4.0
    CR_5 = 5.0
    CR_6 = 6.0
    CR_7 = 7.0
    CR_8 = 8.0
    CR_9 = 9.0
    CR_10 = 10.0
    CR_11 = 11.0
    CR_12 = 12.0
    CR_13 = 13.0
    CR_14 = 14.0
    CR_15 = 15.0
    CR_16 = 16.0
    CR_17 = 17.0
    CR_18 = 18.0
    CR_19 = 19.0
    CR_20 = 20.0
    CR_21 = 21.0
    CR_22 = 22.0
    CR_23 = 23.0
    CR_24 = 24.0
    CR_25 = 25.0
    CR_26 = 26.0
    CR_27 = 27.0
    CR_28 = 28.0
    CR_29 = 29.0
    CR_30 = 30.0

    def __lt__(self, other: "ChallengeRating") -> bool:
        return self.value < other.value

    def __str__(self) -> str:
        return str(Fraction(self.value))  # 0.25 -> "1/4"

    @property
    def xp(self) -> int:
        return _XP[self.value]

    @property
    def proficiency_bonus(self) -> int:
        # +2 up to CR 4, then +1 for every 4 CR after that
        return max(2, 2 + (int(self.value) - 1) // 4)


_XP: dict[float, int] = {
    0: 10,
    0.125: 25,
    0.25: 50,
    0.5: 100,
    1: 200,
    2: 450,
    3: 700,
    4: 1100,
    5: 1800,
    6: 2300,
    7: 2900,
    8: 3900,
    9: 5000,
    10: 5900,
    11: 7200,
    12: 8400,
    13: 10000,
    14: 11500,
    15: 13000,
    16: 15000,
    17: 18000,
    18: 20000,
    19: 22000,
    20: 25000,
    21: 33000,
    22: 41000,
    23: 50000,
    24: 62000,
    25: 75000,
    26: 90000,
    27: 105000,
    28: 120000,
    29: 135000,
    30: 155000,
}
