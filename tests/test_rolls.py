from vertexkit.engine.rolls import Part, total


def test_total_adds_parts():
    parts = [Part("d20", 14), Part("STR", 3), Part("Prof", 2)]
    assert total(parts) == 19


def test_total_of_nothing_is_zero():
    assert total([]) == 0
