from dataclasses import dataclass

from vertexkit.engine.dice import Die
from vertexkit.engine.health import Health


@dataclass(frozen=True)
class Attack:
    name: str
    attack_bonus: int
    die_count: int
    die: Die
    damage_bonus: int = 0

    def __post_init__(self) -> None:
        if self.die_count < 1:
            raise ValueError(
                f"{self.name}: die count must be positive, got {self.die_count}"
            )


@dataclass(frozen=True)
class FixedStats:
    max_hp: int
    ac: int
    initiative_bonus: int
    attacks: tuple[Attack, ...]

    def __post_init__(self) -> None:
        if self.ac < 1:
            raise ValueError(f"AC must be positive, got {self.ac}")
        if not self.attacks:
            raise ValueError("A creature needs at least one attack")


@dataclass(frozen=True)
class CreatureID:
    value: int

    def __post_init__(self) -> None:
        if self.value < 1:
            raise ValueError(f"Creature id must be positive, got {self.value}")


class Creature:
    def __init__(
        self,
        id: CreatureID,
        name: str,
        stats: FixedStats,
        *,
        current_hp: int | None = None,
        dead: bool = False,
    ) -> None:
        self.id = id
        self.name = name
        self.stats = stats
        self.health = Health(stats.max_hp, current_hp=current_hp, dead=dead)

    @property
    def ac(self) -> int:
        return self.stats.ac

    @property
    def is_down(self) -> bool:
        return self.health.is_down

    @property
    def is_dead(self) -> bool:
        return self.health.is_dead

    def take_damage(self, amount: int) -> None:
        self.health.take_damage(amount)

    def heal(self, amount: int) -> None:
        self.health.heal(amount)
