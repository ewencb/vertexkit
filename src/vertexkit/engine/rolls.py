from collections.abc import Sequence
from dataclasses import dataclass

from vertexkit.engine.dice import Dice, Die


@dataclass(frozen=True)
class Part:
    label: str
    value: int
    faces: tuple[int, ...] = ()


def total(parts: Sequence[Part]) -> int:
    return sum(p.value for p in parts)


def roll_part(dice: Dice, count: int, die: Die) -> Part:
    faces = dice.roll(count, die)
    return Part(f"{count}d{die.value}", sum(faces), faces)
