"""vertexkit's data format for monsters.

These models describe monsters.json. Actions are built from four parts:

    activation
    target
    resolution
    effects

Anything the importer can't turn into structure stays in `desc`, with
`parsed=False`.
"""

from typing import Annotated, Literal, Self

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    model_validator,
)

from vertexkit.engine.challenge import ChallengeRating

SCHEMA_VERSION = 1


class Model(BaseModel):
    """Read-only format, and unknown fields are errors."""

    model_config = ConfigDict(frozen=True, extra="forbid")


# --- Vocabulary -----------------------------------------------------------

Ability = Literal[
    "strength", "dexterity", "constitution", "intelligence", "wisdom", "charisma"
]
Skill = Literal[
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
]
Size = Literal["tiny", "small", "medium", "large", "huge", "gargantuan"]
CreatureType = Literal[
    "aberration",
    "beast",
    "celestial",
    "construct",
    "dragon",
    "elemental",
    "fey",
    "fiend",
    "giant",
    "humanoid",
    "monstrosity",
    "ooze",
    "plant",
    "undead",
]
DamageType = Literal[
    "acid",
    "bludgeoning",
    "cold",
    "fire",
    "force",
    "lightning",
    "necrotic",
    "piercing",
    "poison",
    "psychic",
    "radiant",
    "slashing",
    "thunder",
]
Condition = Literal[
    "blinded",
    "charmed",
    "deafened",
    "exhaustion",
    "frightened",
    "grappled",
    "incapacitated",
    "invisible",
    "paralyzed",
    "petrified",
    "poisoned",
    "prone",
    "restrained",
    "stunned",
    "unconscious",
]

# "2d6 + 3", "1d20", or a flat "1". Parsed into a roll by the engine.
Dice = Annotated[
    str,
    StringConstraints(
        pattern=r"^(\d+d(4|6|8|10|12|20|100)(\s*[+-]\s*\d+)?|\d+)$",
        strip_whitespace=True,
    ),
]

# Keys for actions and traits within one monster: "bite", "fire_breath".
Key = Annotated[str, StringConstraints(pattern=r"^[a-z0-9][a-z0-9_-]*$")]


# --- Conditions on effects and modifiers ("when") --------------------------
#
# A small, fixed vocabulary. Each one is implemented as a function in the
# engine. Add new kinds when a monster needs them; never a general language.


class AttackHadAdvantage(Model):
    type: Literal["attack_had_advantage"]


class TargetSizeAtMost(Model):
    type: Literal["target_size_at_most"]
    size: Size


class AllyWithin(Model):
    """An ally of the actor is within `distance` feet of the target."""

    type: Literal["ally_within"]
    distance: int = Field(ge=0)


class TargetHasCondition(Model):
    type: Literal["target_has_condition"]
    condition: Condition


Predicate = Annotated[
    AttackHadAdvantage | TargetSizeAtMost | AllyWithin | TargetHasCondition,
    Field(discriminator="type"),
]


# --- Effects ---------------------------------------------------------------


class DamageEffect(Model):
    type: Literal["damage"]
    roll: Dice
    damage_type: DamageType
    when: Predicate | None = None


class HalfDamageEffect(Model):
    """'Success: Half damage.' Half of the damage rolled for the failure."""

    type: Literal["half_damage"]


class Duration(Model):
    until: Literal[
        "start_of_actor_next_turn",
        "end_of_actor_next_turn",
        "end_of_target_next_turn",
        "removed",
    ] = "removed"
    rounds: int | None = Field(default=None, ge=1)
    # Repeat the save at the end of each of the target's turns to end it.
    save_ends: Ability | None = None


class ConditionEffect(Model):
    type: Literal["condition"]
    condition: Condition
    duration: Duration | None = None
    when: Predicate | None = None


class HealEffect(Model):
    type: Literal["heal"]
    roll: Dice


class ForcedMovementEffect(Model):
    type: Literal["forced_movement"]
    direction: Literal["away", "toward"]
    distance: int = Field(ge=0)
    when: Predicate | None = None


class ScriptEffect(Model):
    """Escape hatch: an effect implemented in code, registered under `id`."""

    type: Literal["script"]
    id: str


Effect = Annotated[
    DamageEffect
    | HalfDamageEffect
    | ConditionEffect
    | HealEffect
    | ForcedMovementEffect
    | ScriptEffect,
    Field(discriminator="type"),
]


# --- Actions -----------------------------------------------------------------


class Activation(Model):
    type: Literal["action", "bonus_action", "reaction", "legendary_action"]
    trigger: str | None = None  # reactions: "A creature misses the dragon…"
    legendary_cost: int | None = Field(default=None, ge=1)
    form: str | None = None  # "Vampire Form Only"

    @model_validator(mode="after")
    def _fits_type(self) -> Self:
        if self.legendary_cost is not None and self.type != "legendary_action":
            raise ValueError("legendary_cost is only for legendary actions")
        return self


class Uses(Model):
    type: Literal["recharge", "per_day", "per_rest"]
    # recharge: the lowest d6 roll that recharges it (5 means "Recharge 5–6")
    # per_day: uses per day
    # per_rest: uses before a Short or Long Rest is needed
    value: int = Field(ge=1)

    @model_validator(mode="after")
    def _recharge_on_d6(self) -> Self:
        if self.type == "recharge" and self.value > 6:
            raise ValueError(f"recharge must be 1–6, got {self.value}")
        return self


class Area(Model):
    shape: Literal["cone", "cube", "cylinder", "emanation", "line", "sphere"]
    size: int = Field(ge=1)  # length, side, or radius in feet
    width: int | None = Field(default=None, ge=1)  # lines
    height: int | None = Field(default=None, ge=1)  # cylinders


class Target(Model):
    reach: int | None = Field(default=None, ge=0)
    range: int | None = Field(default=None, ge=0)
    long_range: int | None = Field(default=None, ge=0)
    area: Area | None = None
    count: int | None = Field(default=None, ge=1)
    creatures_only: bool = False


class AttackRoll(Model):
    type: Literal["attack"]
    # How 2024 stat blocks word it: "Melee", "Ranged" or "Melee or Ranged" Attack Roll
    kind: Literal["melee", "ranged", "melee_or_ranged"]
    bonus: int


class SavingThrow(Model):
    type: Literal["save"]
    ability: Ability
    dc: int = Field(ge=1)


class Automatic(Model):
    type: Literal["automatic"]


Resolution = Annotated[
    AttackRoll | SavingThrow | Automatic, Field(discriminator="type")
]


class SequenceStep(Model):
    """One step of a Multiattack: `count` uses of any of the `choose` actions."""

    choose: list[Key] = Field(min_length=1)
    count: int = Field(default=1, ge=1)


class Action(Model):
    name: str
    desc: str  # the SRD text, always kept
    parsed: bool  # False: only `desc` is reliable, the structure is partial
    activation: Activation
    uses: Uses | None = None
    target: Target | None = None
    resolution: Resolution | None = None

    on_hit: list[Effect] = []
    on_miss: list[Effect] = []
    on_fail: list[Effect] = []
    on_success: list[Effect] = []
    effects: list[Effect] = []  # automatic resolution

    sequence: list[SequenceStep] = []  # Multiattack and similar

    @model_validator(mode="after")
    def _outcomes_fit_resolution(self) -> Self:
        kind = self.resolution.type if self.resolution else None
        allowed = {
            "attack": {"on_hit", "on_miss"},
            "save": {"on_fail", "on_success"},
            "automatic": {"effects"},
            None: set(),
        }[kind]
        for outcome in ("on_hit", "on_miss", "on_fail", "on_success", "effects"):
            if getattr(self, outcome) and outcome not in allowed:
                raise ValueError(f"{self.name}: {outcome} needs a matching resolution")
        return self


# --- Traits and modifiers -----------------------------------------------------


class RollModifier(Model):
    """Changes rolls of one kind while `when` holds (or always)."""

    type: Literal["advantage", "disadvantage", "bonus"]
    on: Literal["attack_roll", "saving_throw", "ability_check"]
    ability: Ability | None = None  # only rolls using this ability
    amount: int | None = None  # for "bonus"
    when: Predicate | None = None

    @model_validator(mode="after")
    def _amount_only_for_bonus(self) -> Self:
        if (self.type == "bonus") != (self.amount is not None):
            raise ValueError("amount is required for bonus, and only for bonus")
        return self


class Trait(Model):
    name: str
    desc: str
    parsed: bool
    modifiers: list[RollModifier] = []


# --- Monster --------------------------------------------------------------------


class Abilities(Model):
    strength: int = Field(ge=1, le=30)
    dexterity: int = Field(ge=1, le=30)
    constitution: int = Field(ge=1, le=30)
    intelligence: int = Field(ge=1, le=30)
    wisdom: int = Field(ge=1, le=30)
    charisma: int = Field(ge=1, le=30)


class Speed(Model):
    walk: int = Field(default=0, ge=0)
    fly: int | None = Field(default=None, ge=0)
    swim: int | None = Field(default=None, ge=0)
    climb: int | None = Field(default=None, ge=0)
    burrow: int | None = Field(default=None, ge=0)
    hover: bool = False


class Senses(Model):
    darkvision: int | None = Field(default=None, ge=0)
    blindsight: int | None = Field(default=None, ge=0)
    tremorsense: int | None = Field(default=None, ge=0)
    truesight: int | None = Field(default=None, ge=0)
    passive_perception: int


class Monster(Model):
    name: str
    size: Size
    type: CreatureType
    alignment: str
    challenge_rating: ChallengeRating

    ac: int = Field(ge=1)
    armor: str | None = None
    max_hp: int = Field(ge=1)
    hit_dice: Dice | None = None
    initiative_bonus: int

    abilities: Abilities
    saving_throws: dict[Ability, int] = {}
    skills: dict[Skill, int] = {}
    speed: Speed
    senses: Senses
    languages: list[str] = []
    languages_desc: str | None = None
    telepathy: int | None = Field(default=None, ge=0)

    damage_resistances: list[DamageType] = []
    damage_immunities: list[DamageType] = []
    damage_vulnerabilities: list[DamageType] = []
    condition_immunities: list[Condition] = []

    traits: dict[Key, Trait] = {}
    actions: dict[Key, Action] = {}

    @model_validator(mode="after")
    def _sequences_name_real_actions(self) -> Self:
        for key, action in self.actions.items():
            for step in action.sequence:
                for choice in step.choose:
                    if choice not in self.actions:
                        raise ValueError(f"{key} refers to unknown action {choice!r}")
                    if choice == key:
                        raise ValueError(f"{key} refers to itself")
        return self


class Source(Model):
    repository: str
    commit: str
    document: str


class MonsterFile(Model):
    """The whole of monsters.json."""

    schema_version: Literal[1]
    source: Source
    monsters: dict[Key, Monster]
