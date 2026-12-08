from dataclasses import dataclass

from vertexkit.engine.rolls import Part, total


@dataclass(frozen=True)
class RollEvent:
    actor: str
    label: str
    parts: tuple[Part, ...]

    @property
    def total(self) -> int:
        return total(self.parts)


@dataclass(frozen=True)
class CheckEvent:
    actor: str
    label: str
    parts: tuple[Part, ...]
    target_number: int
    success: bool
    critical: bool = False

    @property
    def total(self) -> int:
        return total(self.parts)


@dataclass(frozen=True)
class DamageEvent:
    target: str
    amount: int
    hp_left: int


@dataclass(frozen=True)
class DownEvent:
    name: str


@dataclass(frozen=True)
class TextEvent:
    text: str


GameEvent = RollEvent | CheckEvent | DamageEvent | DownEvent | TextEvent
