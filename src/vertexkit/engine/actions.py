from vertexkit.engine.creature import Attack, Creature
from vertexkit.engine.dice import Dice, Die
from vertexkit.engine.events import (
    CheckEvent,
    DamageEvent,
    DownEvent,
    GameEvent,
    RollEvent,
)
from vertexkit.engine.rolls import Part, total


class AttackAction:
    def __init__(self, attack: Attack) -> None:
        self.attack = attack

    def execute(
        self, attacker: Creature, target: Creature, dice: Dice
    ) -> list[GameEvent]:
        events: list[GameEvent] = []

        (d20,) = dice.roll(1, Die.D20)
        attack_parts = (
            Part("d20", d20),
            Part("Attack bonus", self.attack.attack_bonus),
        )
        crit = d20 == 20
        hit = crit or (d20 != 1 and total(attack_parts) >= target.ac)

        events.append(
            CheckEvent(
                actor=attacker.name,
                label=f"{self.attack.name} attack",
                parts=attack_parts,
                target_number=target.ac,
                success=hit,
                critical=crit
            )
        )
        if not hit:
            return events

        count = self.attack.die_count * (2 if crit else 1)
        faces = dice.roll(count, self.attack.die)
        damage_parts = (
            Part(f"{count}d{self.attack.die.value}", sum(faces), faces),
            Part("Damage bonus", self.attack.damage_bonus),
        )
        damage = max(0, total(damage_parts))

        events.append(
            RollEvent(
                actor=attacker.name,
                label=f"{self.attack.name} damage",
                parts=damage_parts,
            )
        )

        target.take_damage(damage)
        events.append(DamageEvent(target.name, damage, target.health.current_hp))

        if target.is_down:
            events.append(DownEvent(target.name))

        return events
