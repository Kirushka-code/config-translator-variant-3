"""Преобразование вычисленных значений в документ TOML."""

from src.evaluator import evaluate_config


def format_value(value):
    """Записать целое число или массив в синтаксисе TOML."""
    if isinstance(value, list):
        items = ", ".join(format_value(item) for item in value)
        return f"[{items}]"
    return str(value)


def translate(source):
    """Преобразовать исходный текст в TOML без изменения значений."""
    constants = evaluate_config(source)
    return "".join(
        f"{name} = {format_value(value)}\n"
        for name, value in constants.items()
    )
