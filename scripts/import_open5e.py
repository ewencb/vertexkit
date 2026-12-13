import re
from collections import defaultdict
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, TypeAdapter, ValidationError

from vertexkit.schema import SCHEMA_VERSION, Monster, MonsterFile, Source

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "data" / "open5e"
RAW = SOURCE / "srd-2024"
OUTPUT = ROOT / "src" / "vertexkit" / "data" / "monsters.json"

REPOSITORY = "open5e/open5e-api"
DOCUMENT = "srd-2024"
ABILITIES = (
    "strength",
    "dexterity",
    "constitution",
    "intelligence",
    "wisdom",
    "charisma",
)
SKILLS = (
    "acrobatics",
    "animal_handling",
    "arcana",
    "athletics",
    "deception",
    "history",
    "insight",
    "intimidation",
    "investigation",
    "medicine",
    "nature",
    "perception",
    "performance",
    "persuasion",
    "religion",
    "sleight_of_hand",
    "stealth",
    "survival",
)
DICE = {"D4": 4, "D6": 6, "D8": 8, "D10": 10, "D12": 12, "D20": 20, "D100": 100}

Record = dict[str, Any]
DieName = Literal["D4", "D6", "D8", "D10", "D12", "D20", "D100"]


class Open5eModel(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True)


class CreatureFields(Open5eModel):
    document: str
    name: str
    size: str
    type: str
    alignment: str
    challenge_rating: float  # "0.125" and "10.000" both parse
    armor_class: int
    armor_detail: str
    hit_points: int
    hit_dice: str | None
    initiative_bonus: int
    passive_perception: int
    languages: list[str]
    languages_desc: str
    telepathy_range: int | None
    hover: bool
    damage_resistances: list[str]
    damage_immunities: list[str]
    damage_vulnerabilities: list[str]
    condition_immunities: list[str]

    ability_score_strength: int
    ability_score_dexterity: int
    ability_score_constitution: int
    ability_score_intelligence: int
    ability_score_wisdom: int
    ability_score_charisma: int

    saving_throw_strength: int | None
    saving_throw_dexterity: int | None
    saving_throw_constitution: int | None
    saving_throw_intelligence: int | None
    saving_throw_wisdom: int | None
    saving_throw_charisma: int | None

    skill_bonus_acrobatics: int | None
    skill_bonus_animal_handling: int | None
    skill_bonus_arcana: int | None
    skill_bonus_athletics: int | None
    skill_bonus_deception: int | None
    skill_bonus_history: int | None
    skill_bonus_insight: int | None
    skill_bonus_intimidation: int | None
    skill_bonus_investigation: int | None
    skill_bonus_medicine: int | None
    skill_bonus_nature: int | None
    skill_bonus_perception: int | None
    skill_bonus_performance: int | None
    skill_bonus_persuasion: int | None
    skill_bonus_religion: int | None
    skill_bonus_sleight_of_hand: int | None
    skill_bonus_stealth: int | None
    skill_bonus_survival: int | None

    walk: int
    fly: int | None
    swim: int | None
    climb: int | None
    burrow: int | None

    darkvision_range: int | None
    blindsight_range: int | None
    tremorsense_range: int | None
    truesight_range: int | None


class ActionFields(Open5eModel):
    parent: str
    name: str
    desc: str
    action_type: Literal["ACTION", "BONUS_ACTION", "REACTION", "LEGENDARY_ACTION"]
    order_in_statblock: int
    uses_type: Literal["RECHARGE_ON_ROLL", "RECHARGE", "PER_DAY"] | None
    uses_param: int | None
    legendary_action_cost: int | None = None  # missing from some records
    limited_to_form: str | None


class AttackFields(Open5eModel):
    parent: str
    attack_type: Literal["WEAPON"]
    to_hit_mod: int
    reach: int | None
    range: int | None
    long_range: int | None
    target_creature_only: bool
    damage_die_count: int | None
    damage_die_type: DieName | None
    damage_bonus: int | None
    damage_type: str | None
    extra_damage_die_count: int | None
    extra_damage_die_type: DieName | None
    extra_damage_bonus: int | None
    extra_damage_type: str | None


class TraitFields(Open5eModel):
    parent: str
    name: str
    desc: str


class Creature(Open5eModel):
    pk: str
    fields: CreatureFields


class Action(Open5eModel):
    pk: str
    fields: ActionFields


class Attack(Open5eModel):
    pk: str
    fields: AttackFields


class Trait(Open5eModel):
    pk: str
    fields: TraitFields


CREATURES = TypeAdapter(list[Creature])
ACTIONS = TypeAdapter(list[Action])
ATTACKS = TypeAdapter(list[Attack])
TRAITS = TypeAdapter(list[Trait])


def load[T](name: str, adapter: TypeAdapter[list[T]]) -> list[T]:
    return adapter.validate_json((RAW / f"{name}.json").read_bytes())


def by_parent[T: Action | Attack | Trait](records: list[T]) -> dict[str, list[T]]:
    grouped: dict[str, list[T]] = defaultdict(list)
    for record in records:
        grouped[record.fields.parent].append(record)
    return grouped


DICE_TEXT = r"\d+d\d+(?: [+\-−] \d+)?"
ATTACK_TEXT = re.compile(
    r"^(?P<kind>Melee|Ranged|Melee or Ranged) Attack Roll: (?P<bonus>[+\-−]\d+), "
    r"(?:reach (?P<reach>\d+) ft\.(?: or range (?P<range>\d+)/(?P<long_range>\d+) ft\.)?"
    r"|range (?P<range_only>\d+)(?:/(?P<long_only>\d+))? ft\.) "
    r"(?:Hit: )?(?P<average>\d+)(?: \((?P<dice>" + DICE_TEXT + r")\))? "
    r"(?P<type>[A-Z][a-z]+) damage"
    r"(?:,? plus \d+ \((?P<extra_dice>" + DICE_TEXT + r")\) "
    r"(?P<extra_type>[A-Z][a-z]+) damage)?\.$"
)
KINDS = {"Melee": "melee", "Ranged": "ranged", "Melee or Ranged": "melee_or_ranged"}


def tidy_dice(text: str) -> str:
    return text.replace("−", "-")


def dice_from_fields(
    count: int | None, die: DieName | None, bonus: int | None
) -> str | None:
    if not count or die is None:
        return str(bonus) if bonus else None  # flat damage, e.g. "Hit: 1 …"
    dice = f"{count}d{DICE[die]}"
    if bonus:
        dice += f" + {bonus}" if bonus > 0 else f" - {-bonus}"
    return dice


def number(text: str | None) -> int | None:
    return int(text.replace("−", "-")) if text is not None else None


def parse_attack(
    action: Action, attack: Attack, warnings: list[str], where: str
) -> Record:
    f = attack.fields
    match = ATTACK_TEXT.match(action.fields.desc)
    if match is None:
        # Keep the structure Open5e gives; the text says more than we model.
        kind = action.fields.desc.split(" Attack Roll", 1)[0]
        damage = dice_from_fields(f.damage_die_count, f.damage_die_type, f.damage_bonus)
        return {
            "parsed": False,
            "resolution": {
                "type": "attack",
                "kind": KINDS.get(kind, "melee"),
                "bonus": f.to_hit_mod,
            },
            "target": {"reach": f.reach, "range": f.range, "long_range": f.long_range},
            "on_hit": [{"type": "damage", "roll": damage, "damage_type": f.damage_type}]
            if damage and f.damage_type
            else [],
        }

    bonus = number(match["bonus"])
    dice = tidy_dice(match["dice"]) if match["dice"] else match["average"]
    on_hit = [{"type": "damage", "roll": dice, "damage_type": match["type"].lower()}]
    if match["extra_dice"]:
        on_hit.append(
            {
                "type": "damage",
                "roll": tidy_dice(match["extra_dice"]),
                "damage_type": match["extra_type"].lower(),
            }
        )

    expected = dice_from_fields(f.damage_die_count, f.damage_die_type, f.damage_bonus)
    if bonus != f.to_hit_mod:
        warnings.append(
            f"{where}: text says +{bonus} to hit, fields say {f.to_hit_mod}"
        )
    if expected is not None and expected != dice:
        warnings.append(f"{where}: text says {dice} damage, fields say {expected}")

    return {
        "parsed": True,
        "resolution": {"type": "attack", "kind": KINDS[match["kind"]], "bonus": bonus},
        "target": {
            "reach": number(match["reach"]),
            "range": number(match["range"] or match["range_only"]),
            "long_range": number(match["long_range"] or match["long_only"]),
            "creatures_only": f.target_creature_only,
        },
        "on_hit": on_hit,
    }


def key_for(pk: str, parent: str) -> str:
    key = pk.removeprefix(parent).lstrip("_-").lower()
    key = re.sub(r"[^a-z0-9_-]", "", key)
    return re.sub(r"-{2,}", "-", key).strip("-")


def present(values: dict[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in values.items() if value is not None}


def uses_for(action: Action) -> Record | None:
    f = action.fields
    match f.uses_type, f.uses_param:
        case None, _:
            return None
        case "RECHARGE_ON_ROLL" | "RECHARGE", int(value):
            return {"type": "recharge", "value": value}
        case "RECHARGE", None:  # "Recharge after a Short or Long Rest"
            return {"type": "per_rest", "value": 1}
        case "PER_DAY", int(value):
            return {"type": "per_day", "value": value}
        case other:
            raise ValueError(f"unexpected uses {other} on {action.pk}")


def convert_action(
    action: Action, attacks: list[Attack], warnings: list[str], where: str
) -> Record:
    f = action.fields
    converted: Record = {
        "name": f.name,
        "desc": f.desc,
        "parsed": False,
        "activation": present(
            {
                "type": f.action_type.lower(),
                "legendary_cost": f.legendary_action_cost
                if f.action_type == "LEGENDARY_ACTION"
                else None,
                "form": f.limited_to_form,
            }
        ),
        "uses": uses_for(action),
    }
    if len(attacks) > 1:
        warnings.append(f"{where}: {len(attacks)} attacks, only the first kept")
    if attacks:
        converted |= parse_attack(action, attacks[0], warnings, where)
    return present(converted)


def convert_creature(
    creature: Creature,
    actions: list[Action],
    attacks: dict[str, list[Attack]],
    traits: list[Trait],
    warnings: list[str],
    key: str,
) -> Record:
    f = creature.fields
    converted_actions: dict[str, Record] = {}
    for action in sorted(actions, key=lambda a: a.fields.order_in_statblock):
        action_key = key_for(action.pk, creature.pk)
        if action_key in converted_actions:
            raise ValueError(f"{key}: two actions with key {action_key!r}")
        converted_actions[action_key] = convert_action(
            action, attacks[action.pk], warnings, f"{key} / {action.fields.name}"
        )

    converted_traits: dict[str, Record] = {}
    for trait in traits:
        trait_key = key_for(trait.pk, creature.pk)
        if trait_key in converted_traits:
            raise ValueError(f"{key}: two traits with key {trait_key!r}")
        converted_traits[trait_key] = {
            "name": trait.fields.name,
            "desc": trait.fields.desc,
            "parsed": False,
        }

    return {
        "name": f.name,
        "size": f.size,
        "type": f.type,
        "alignment": f.alignment,
        "challenge_rating": f.challenge_rating,
        "ac": f.armor_class,
        "armor": f.armor_detail or None,
        "max_hp": f.hit_points,
        "hit_dice": f.hit_dice,
        "initiative_bonus": f.initiative_bonus,
        "abilities": {a: getattr(f, f"ability_score_{a}") for a in ABILITIES},
        "saving_throws": present(
            {a: getattr(f, f"saving_throw_{a}") for a in ABILITIES}
        ),
        "skills": present({s: getattr(f, f"skill_bonus_{s}") for s in SKILLS}),
        "speed": present(
            {
                "walk": f.walk,
                "fly": f.fly,
                "swim": f.swim,
                "climb": f.climb,
                "burrow": f.burrow,
                "hover": f.hover,
            }
        ),
        "senses": present(
            {
                "darkvision": f.darkvision_range,
                "blindsight": f.blindsight_range,
                "tremorsense": f.tremorsense_range,
                "truesight": f.truesight_range,
                "passive_perception": f.passive_perception,
            }
        ),
        "languages": f.languages,
        "languages_desc": f.languages_desc or None,
        "telepathy": f.telepathy_range,
        "damage_resistances": f.damage_resistances,
        "damage_immunities": f.damage_immunities,
        "damage_vulnerabilities": f.damage_vulnerabilities,
        "condition_immunities": f.condition_immunities,
        "traits": converted_traits,
        "actions": converted_actions,
    }


def main() -> None:
    commit = (SOURCE / "COMMIT").read_text(encoding="utf-8").strip()
    actions = by_parent(load("CreatureAction", ACTIONS))
    attacks = by_parent(load("CreatureActionAttack", ATTACKS))
    traits = by_parent(load("CreatureTrait", TRAITS))

    monsters: dict[str, Monster] = {}
    warnings: list[str] = []
    errors: list[str] = []
    for creature in load("Creature", CREATURES):
        if creature.fields.document != DOCUMENT:
            continue
        key = key_for(creature.pk, DOCUMENT)
        if key in monsters:
            raise SystemExit(f"Duplicate monster key: {key}")
        try:
            converted = convert_creature(
                creature,
                actions[creature.pk],
                attacks,
                traits[creature.pk],
                warnings,
                key,
            )
            monsters[key] = Monster.model_validate(converted)
        except (ValueError, ValidationError) as error:
            errors.append(f"{key}: {error}")

    if errors:
        print(f"{len(errors)} monsters don't fit the schema; nothing written:")
        for line in errors:
            print(f"  {line}")
        raise SystemExit(1)

    output = MonsterFile(
        schema_version=SCHEMA_VERSION,
        source=Source(repository=REPOSITORY, commit=commit, document=DOCUMENT),
        monsters=dict(sorted(monsters.items())),
    )
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(
        output.model_dump_json(indent=2, exclude_defaults=True) + "\n",
        encoding="utf-8",
    )

    actions_total = sum(len(m.actions) for m in monsters.values())
    actions_parsed = sum(
        a.parsed for m in monsters.values() for a in m.actions.values()
    )
    print(
        f"Wrote {len(monsters)} monsters to {OUTPUT.relative_to(ROOT)} "
        f"({actions_parsed} of {actions_total} actions fully parsed)"
    )
    if warnings:
        print(f"{len(warnings)} data warnings:")
        for line in sorted(warnings):
            print(f"  {line}")


if __name__ == "__main__":
    main()
