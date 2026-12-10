"""Вычисление констант по дереву синтаксического разбора."""

from lark import Transformer
from lark.exceptions import VisitError

from src.parser import ConfigError, parse_config


class ConstantEvaluator(Transformer):
    """Преобразовать дерево в таблицу вычисленных констант."""

    def __init__(self):
        """Создать отдельную таблицу констант для одного документа."""
        super().__init__()
        self.constants = {}

    def number(self, children):
        """Преобразовать десятичную запись в целое число."""
        token, = children
        try:
            return int(token)
        except ValueError as error:
            raise ConfigError("Слишком длинная запись числа.") from error

    def array(self, children):
        """Собрать массив уже вычисленных элементов."""
        return list(children)

    def reference(self, children):
        """Подставить значение ранее объявленной константы."""
        token, = children
        name = str(token)
        if name not in self.constants:
            raise ConfigError(
                f"Строка {token.line}, столбец {token.column}: "
                f"неизвестная константа {name!r}."
            )
        return self.constants[name]

    def declaration(self, children):
        """Сохранить значение без повторного объявления имени."""
        token, value = children
        name = str(token)
        if name in self.constants:
            raise ConfigError(
                f"Строка {token.line}, столбец {token.column}: "
                f"повторное объявление константы {name!r}."
            )
        self.constants[name] = value

    def start(self, children):
        """Вернуть все объявления в порядке следования."""
        return self.constants


def evaluate_config(source):
    """Разобрать текст и вычислить все константные выражения."""
    tree = parse_config(source)
    try:
        return ConstantEvaluator().transform(tree)
    except VisitError as error:
        if isinstance(error.orig_exc, ConfigError):
            raise error.orig_exc from error
        raise
