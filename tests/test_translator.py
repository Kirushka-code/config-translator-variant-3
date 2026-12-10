"""Проверки выходного TOML независимым стандартным парсером."""

import tomllib

import pytest

from src.translator import translate


@pytest.mark.parametrize("source, expected", [
    ("a = +12 b = -0", {"a": 12, "b": 0}),
    ("a = [] b = [1, [2, -3], []]", {"a": [], "b": [1, [2, -3], []]}),
    ("a = 2 b = $(a) c = [$(b)]", {"a": 2, "b": 2, "c": [2]}),
    ("a = [1, 2] b = [$(a), 3]", {"a": [1, 2], "b": [[1, 2], 3]}),
    ("a = -9223372036854775808 b = 9223372036854775807", {
        "a": -9223372036854775808, "b": 9223372036854775807,
    }),
    ("", {}),
])
def test_toml_round_trip(source, expected):
    """Проверить синтаксис TOML и точное сохранение значений."""
    assert tomllib.loads(translate(source)) == expected


def test_exact_output():
    """Проверить нормализацию чисел и порядок объявлений."""
    assert translate("z = +3 a = [$(z), -0]") == "z = 3\na = [3, 0]\n"
