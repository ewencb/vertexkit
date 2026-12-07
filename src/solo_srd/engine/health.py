class Health:
    def __init__(self, maximum: int, current: int | None = None, temporary: int
                 = 0) -> None:
        if current is None:
            current = maximum

        if maximum < 1:
            raise ValueError(f"Maximum health must be positive, got {maximum}")
        if not 0 <= current <= maximum:
            raise ValueError(f"Current health must be between 0 and {maximum}, got {current}")
        if temporary < 0:
            raise ValueError(f"Temporary HP can't be negative, got {temporary}")
        
        self.maximum = maximum     
        self.current = current
        self.temporary = temporary

    def take_damage(self, amount: int) -> None:
        if amount < 0:
            raise ValueError(f"Damage amount can't be negative, got {amount}")
        if self.current - amount < 0:
            self.current = 0
        else:
            self.current -= amount

    def heal(self, amount: int) -> None:
        if amount < 0:
            raise ValueError(f"Healing amount can't be negative, got {amount}")
        if self.current + amount > self.maximum:
            self.current = self.maximum
        else:
            self.current += amount
