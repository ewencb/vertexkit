import random
from enum import IntEnum


class Die(IntEnum):
    D4 = 4
    D6 = 6
    D8 = 8
    D10 = 10
    D12 = 12
    D20 = 20
    D100 = 100


class Dice:
    def __init__(self, seed: int | None = None) -> None:
        self.rng = random.Random(seed)

    def roll(self, count: int, die: Die) -> tuple[int, ...]:
        if count < 1:
            raise ValueError(f"Can't roll {count} dice")
        return tuple(self.rng.randint(1, die) for _ in range(count))
