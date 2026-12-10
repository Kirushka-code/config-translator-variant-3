"""Синтаксический разбор исходного языка с помощью Lark."""

from pathlib import Path

from lark import Lark, UnexpectedInput


class ConfigError(ValueError):
    """Ошибка синтаксиса или трансляции конфигурации."""


GRAMMAR_PATH = Path(__file__).with_name("grammar.lark")
PARSER = Lark.open(str(GRAMMAR_PATH), parser="lalr", lexer="contextual",
                   maybe_placeholders=False, propagate_positions=True)


def parse_config(source):
    """Проверить синтаксис и вернуть дерево разбора."""
    try:
        return PARSER.parse(source)
    except UnexpectedInput as error:
        context = error.get_context(source).rstrip()
        message = (
            f"Синтаксическая ошибка: строка {error.line}, "
            f"столбец {error.column}.\n{context}"
        )
        raise ConfigError(message) from error
