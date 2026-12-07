from dataclasses import dataclass


@dataclass(frozen=True)
class Part:
    label: str
    value: int


def total(parts: list[Part]) -> int:
    return sum(p.value for p in parts)
