class Health:
    def __init__(
        self,
        maximum: int,
        current: int | None = None,
        temporary: int = 0,
        dead: bool = False,
    ) -> None:
        if current is None:
            current = 0 if dead else maximum
        if dead and current != 0:
            raise ValueError("A dead creature must have 0 HP")
        if maximum < 1:
            raise ValueError(f"Maximum health must be positive, got {maximum}")
        if not 0 <= current <= maximum:
            raise ValueError(
                f"Current health must be between 0 and {maximum}, got {current}"
            )
        if temporary < 0:
            raise ValueError(f"Temporary HP can't be negative, got {temporary}")

        self.maximum = maximum
        self.current = current
        self.temporary = temporary
        self._dead = dead

    @property
    def is_down(self) -> bool:
        return self.current == 0

    @property
    def is_dead(self) -> bool:
        return self._dead

    def take_damage(self, amount: int) -> None:
        if amount < 0:
            raise ValueError(f"Damage amount can't be negative, got {amount}")
        if self._dead:
            return
        
        absorbed = min(self.temporary, amount)
        self.temporary -= absorbed
        remaining = amount - absorbed

        overflow = remaining - self.current
        self.current = max(0, self.current - remaining)

        if overflow >= self.maximum:
            self._dead = True

    def heal(self, amount: int) -> None:
        if amount < 0:
            raise ValueError(f"Healing amount can't be negative, got {amount}")
        if self._dead:
            return
        self.current = min(self.maximum, self.current + amount)

    def gain_temporary(self, amount: int) -> None:
        if amount < 0:
            raise ValueError(f"Temporary HP gain can't be negative, got {amount}")
        self.temporary = max(self.temporary, amount)
