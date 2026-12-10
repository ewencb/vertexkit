import argparse
from typing import assert_never

from vertexkit.engine.actions import Attack, AttackAction
from vertexkit.engine.creature import CreatureID, FixedStats
from vertexkit.engine.dice import Dice, Die
from vertexkit.engine.encounter import Encounter
from vertexkit.engine.events import (
    CheckEvent,
    DamageEvent,
    DeathEvent,
    DownEvent,
    GameEvent,
    RollEvent,
    TextEvent,
)

DAGGER = Attack("Dagger", attack_bonus=4, die_count=1, die=Die.D4, damage_bonus=2)
GOBLIN_STATS = FixedStats(max_hp=7, ac=12, initiative_bonus=2, attacks=(DAGGER,))


def name(encounter: Encounter, creature: CreatureID) -> str:
    return f"{encounter.creatures[creature].name} {creature.value}"


def render(event: GameEvent, encounter: Encounter) -> str:
    match event:
        case CheckEvent():
            result = "hits" if event.success else "misses"
            if event.critical:
                result = "CRITICAL HIT"
            return (
                f"{name(encounter, event.actor)}: {event.label} "
                f"{event.total} vs AC {event.target_number} — {result}"
            )
        case RollEvent():
            return f"{name(encounter, event.actor)}: {event.label} {event.total}"
        case DamageEvent():
            return (
                f"{name(encounter, event.target)} takes {event.amount} damage "
                f"({event.hp_left} HP left)"
            )
        case DownEvent():
            return f"{name(encounter, event.creature)} falls!"
        case DeathEvent():
            return f"{name(encounter, event.creature)} dies."
        case TextEvent():
            return event.text
        case _:
            assert_never(event)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Two goblins fight.")
    parser.add_argument("--seed", type=int, help="repeat a fight exactly")
    args = parser.parse_args(argv)

    dice = Dice(args.seed)
    encounter = Encounter()
    a = encounter.add("Goblin", GOBLIN_STATS)
    b = encounter.add("Goblin", GOBLIN_STATS)

    attacker, target = a, b
    while True:
        action = AttackAction(attacker.stats.attacks[0])
        for event in action.execute(attacker, target, dice):
            print(render(event, encounter))
        if target.is_down:
            break
        attacker, target = target, attacker

    print(f"{name(encounter, attacker.id)} wins!")
