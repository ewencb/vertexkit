from vertexkit.engine.creature import Attack, Creature
from vertexkit.engine.dice import Dice, Die
from vertexkit.engine.events import (
    CheckEvent,
    DamageEvent,
    DeathEvent,
    DownEvent,
    GameEvent,
    RollEvent,
)
from vertexkit.engine.rolls import Part, roll_part, total


class AttackAction:
    def __init__(self, attack: Attack) -> None:
        self.attack = attack

    def execute(
        self, attacker: Creature, target: Creature, dice: Dice
    ) -> list[GameEvent]:
        was_down = target.is_down
        if target.is_dead:
            raise ValueError(f"Can't attack creature {target.id.value}: it's dead")
        check = self._roll_to_hit(attacker, target, dice)
        if not check.success:
            return [check]

        damage = self._roll_damage(attacker, dice, crit=check.critical)
        amount = max(0, damage.total)
        target.take_damage(amount)

        events: list[GameEvent] = [
            check,
            damage,
            DamageEvent(target.id, amount, target.health.current_hp),
        ]
        if target.is_dead:
            events.append(DeathEvent(target.id))
        if target.is_down and not was_down:
            events.append(DownEvent(target.id))
        return events

    def _roll_to_hit(
        self, attacker: Creature, target: Creature, dice: Dice
    ) -> CheckEvent:
        d20 = roll_part(dice, 1, Die.D20)
        parts = (d20, Part("Attack bonus", self.attack.attack_bonus))
        crit = d20.value == 20
        hit = crit or (d20.value != 1 and total(parts) >= target.ac)
        return CheckEvent(
            actor=attacker.id,
            label=f"{self.attack.name} attack",
            parts=parts,
            target_number=target.ac,
            success=hit,
            critical=crit,
        )

    def _roll_damage(self, attacker: Creature, dice: Dice, crit: bool) -> RollEvent:
        count = self.attack.die_count * (2 if crit else 1)
        parts = (
            roll_part(dice, count, self.attack.die),
            Part("Damage bonus", self.attack.damage_bonus),
        )
        return RollEvent(attacker.id, f"{self.attack.name} damage", parts)
