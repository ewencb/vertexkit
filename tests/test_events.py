from dataclasses import FrozenInstanceError

import pytest

from vertexkit.engine.events import (
    CheckEvent,
    DamageEvent,
    DownEvent,
    RollEvent,
    TextEvent,
)
from vertexkit.engine.rolls import Part


class TestCheckEvent:
    def test_total_adds_parts(self):
        event = CheckEvent(
            actor="Goblin",
            label="Dagger attack",
            parts=(Part("d20", 14), Part("Attack bonus", 4)),
            target_number=17,
            success=True,
        )
        assert event.total == 18


class TestRollEvent:
    def test_total_adds_parts(self):

        event = RollEvent(
            "Goblin", "Initiative", parts=(Part("d20", 6), Part("Initiative bonus", 4))
        )
        assert event.total == 10


class TestEventsAreValues:
    def test_equal_when_fields_match(self):
        assert DamageEvent("Goblin", 5, 2) == DamageEvent("Goblin", 5, 2)

    def test_cannot_be_changed(self):
        event = DamageEvent("Goblin", 5, 2)
        with pytest.raises(FrozenInstanceError):
            event.amount = 99  # type: ignore[misc]

    def test_down_and_text_hold_their_data(self):
        assert DownEvent("Goblin").name == "Goblin"
        assert TextEvent("The goblin snarls.").text == "The goblin snarls."
