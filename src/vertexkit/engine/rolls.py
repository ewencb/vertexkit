from collections.abc import Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class Part:
    label: str
    value: int
    faces: tuple[int, ...] = ()


def total(parts: Sequence[Part]) -> int:
    return sum(p.value for p in parts)
