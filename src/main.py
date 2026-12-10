"""Интерфейс командной строки транслятора."""

import argparse
import sys
from pathlib import Path

from src.parser import ConfigError
from src.translator import translate

EXIT_SUCCESS = 0
EXIT_FAILURE = 1


def parse_args(argv=None):
    """Получить путь к входному файлу из аргументов командной строки."""
    parser = argparse.ArgumentParser(
        description="Транслятор учебного конфигурационного языка в TOML."
    )
    parser.add_argument("-i", "--input", type=Path, required=True,
                        help="Путь к исходному файлу в UTF-8.")
    return parser.parse_args(argv)


def main(argv=None):
    """Прочитать файл, вывести TOML или сообщить об ошибке в stderr."""
    args = parse_args(argv)
    try:
        source = args.input.read_text(encoding="utf-8")
        result = translate(source)
    except (OSError, UnicodeError, ConfigError, RecursionError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return EXIT_FAILURE
    sys.stdout.write(result)
    return EXIT_SUCCESS


if __name__ == "__main__":
    sys.exit(main())
