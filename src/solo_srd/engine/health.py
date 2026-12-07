class Health:
    def __init__(
        self,
        max_hp: int,
        current_hp: int | None = None,
        temp_hp: int = 0,
        dead: bool = False,
    ) -> None:
        if max_hp < 1:
            raise ValueError(f"Maximum HP must be positive, got {max_hp}")

        if current_hp is None:
            current_hp = 0 if dead else max_hp
        
        if not 0 <= current_hp <= max_hp:
            raise ValueError(
                f"Current HP must be between 0 and {max_hp}, got {current_hp}"
            )
        if dead and current_hp != 0:
            raise ValueError("A dead creature must have 0 HP")
        if temp_hp < 0:
            raise ValueError(f"Temporary HP can't be negative, got {temp_hp}")

        self.max_hp = max_hp
        self.current_hp = current_hp
        self.temp_hp = temp_hp
        self._dead = dead

    @property
    def is_down(self) -> bool:
        return self.current_hp == 0

    @property
    def is_dead(self) -> bool:
        return self._dead

    def take_damage(self, amount: int) -> None:
        if amount < 0:
            raise ValueError(f"Damage amount can't be negative, got {amount}")
        if self._dead:
            return

        absorbed = min(self.temp_hp, amount)
        self.temp_hp -= absorbed
        remaining = amount - absorbed

        overflow = remaining - self.current_hp
        self.current_hp = max(0, self.current_hp - remaining)

        if overflow >= self.max_hp:
            self._dead = True

    def heal(self, amount: int) -> None:
        if amount < 0:
            raise ValueError(f"Healing amount can't be negative, got {amount}")
        if self._dead:
            return
        self.current_hp = min(self.max_hp, self.current_hp + amount)

    def gain_temp_hp(self, amount: int) -> None:
        if amount < 0:
            raise ValueError(f"Temporary HP gain can't be negative, got {amount}")
        self.temp_hp = max(self.temp_hp, amount)
