from dataclasses import dataclass

from vertexkit.engine.creature import CreatureID
from vertexkit.engine.rolls import Part, total


@dataclass(frozen=True)
class RollEvent:
    actor: CreatureID
    label: str
    parts: tuple[Part, ...]

    @property
    def total(self) -> int:
        return total(self.parts)


@dataclass(frozen=True)
class CheckEvent:
    actor: CreatureID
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
    target: CreatureID
    amount: int
    hp_left: int


@dataclass(frozen=True)
class DownEvent:
    creature: CreatureID


@dataclass(frozen=True)
class DeathEvent:
    creature: CreatureID


@dataclass(frozen=True)
class TextEvent:
    text: str


GameEvent = RollEvent | CheckEvent | DamageEvent | DownEvent | DeathEvent | TextEvent
