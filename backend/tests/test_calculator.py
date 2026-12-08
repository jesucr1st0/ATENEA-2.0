import pytest

from app.tools.calculator import calculate


@pytest.mark.parametrize(
    "expression,expected",
    [
        ("(18 + 7) * 12 / 5", 60),
        ("1250000 * 0.85", 1062500),
        ("2400000 / 4", 600000),
        ("15 * 3", 45),
        ("5 * 4", 20),
        ("2 ** 3", 8),
        ("-5 + 10", 5)
    ]
)
def test_valid_calculations(expression, expected):

    result = calculate(expression)

    assert result["success"] is True
    assert result["result"] == expected


@pytest.mark.parametrize(
    "expression",
    [
        "100 / 0",
        "abs(-3)",
        "2 ** 999999",
        "variable + 10",
        "[1, 2, 3]",
        "True + 5"
    ]
)
def test_invalid_calculations(expression):

    result = calculate(expression)

    assert result["success"] is False