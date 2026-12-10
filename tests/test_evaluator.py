"""Проверки вычисления констант и вложенных значений."""

import pytest

from src.evaluator import evaluate_config
from src.parser import ConfigError


def test_numbers_and_names():
    """Сохранить знаки и допустимые имена."""
    assert evaluate_config("A_1 = +12 b = -9 c = -0 d = +0") == {
        "A_1": 12, "b": -9, "c": 0, "d": 0,
    }


def test_nested_references():
    """Подставить числа и массивы на нескольких уровнях."""
    source = "a = 5 b = [$(a), [-2, []]] c = [$(b), $(a)] d = $(b)"
    assert evaluate_config(source) == {
        "a": 5, "b": [5, [-2, []]],
        "c": [[5, [-2, []]], 5], "d": [5, [-2, []]],
    }


def test_empty_document():
    """Разрешить пустой документ."""
    assert evaluate_config("") == {}


def test_case_sensitive_names():
    """Различать имена по регистру."""
    assert evaluate_config("a = 1 A = 2") == {"a": 1, "A": 2}


@pytest.mark.parametrize("source", [
    "a = $(missing)", "a = $(b) b = 1", "a = $(a)",
    "a = [1, [$(missing)]]",
])
def test_unknown_reference(source):
    """Сообщить об обращении к необъявленной константе."""
    with pytest.raises(ConfigError, match="неизвестная константа"):
        evaluate_config(source)


def test_duplicate_name():
    """Запретить повторное объявление."""
    with pytest.raises(ConfigError, match="повторное объявление"):
        evaluate_config("a = 1 a = 2")


def test_independent_documents():
    """Не переносить таблицу констант между запусками."""
    evaluate_config("a = 1")
    with pytest.raises(ConfigError, match="неизвестная константа"):
        evaluate_config("b = $(a)")
