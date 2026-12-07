import random


class Dice:
    def __init__(self, seed: int | None = None) -> None:
        self.rng = random.Random(seed)

    def roll(self, count: int, sides: int) -> int:
        return sum(self.rng.randint(1, sides) for _ in range(count))
