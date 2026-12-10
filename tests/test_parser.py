"""Проверки грамматики учебного языка."""

import pytest

from src.parser import ConfigError, parse_config


@pytest.mark.parametrize("source", [
    "a = 0", "A_1 = +12", "b = -7", "a = []",
    "a = [1, [2, -3], []]", "a = 1 b = $(a)",
    "a = [\n1,\n$(b)\n]", "",
])
def test_valid_syntax(source):
    """Разобрать все разрешенные синтаксические конструкции."""
    assert parse_config(source).data == "start"


@pytest.mark.parametrize("source", [
    "a = 01", "a = -01", "a = +01", "a = 1.5",
    "a = 0x10", "a = 1_000", "_a = 1", "1a = 1",
    "a = [1 2]", "a = [1,]", "a = [1,,2]", "a = [1",
    "a = $(b", "a = $(_b)", "a = b", "a = 'text'",
    "a 1", "a =", "a = 1;", "# comment", "a = 1 + 2",
])
def test_invalid_syntax(source):
    """Отклонить конструкции, отсутствующие в грамматике."""
    with pytest.raises(ConfigError, match="Синтаксическая ошибка"):
        parse_config(source)
