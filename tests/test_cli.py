"""Интеграционные проверки интерфейса командной строки."""

import subprocess
import sys
import tomllib

import pytest

from src.main import EXIT_FAILURE, EXIT_SUCCESS

ARGUMENT_ERROR = 2


def invoke(*args):
    """Запустить программу в отдельном процессе."""
    return subprocess.run(
        [sys.executable, "-m", "src.main", *args],
        capture_output=True, text=True, encoding="utf-8",
        env=python_environment(), check=False,
    )


def python_environment():
    """Настроить UTF-8 для каналов вывода дочернего процесса."""
    import os

    return {**os.environ, "PYTHONIOENCODING": "utf-8"}


def test_success(tmp_path):
    """Прочитать файл с пробелами в имени и вывести только TOML."""
    path = tmp_path / "sample config.txt"
    path.write_text("a = 2 b = [$(a), -3]", encoding="utf-8")
    result = invoke("--input", str(path))
    assert result.returncode == EXIT_SUCCESS
    assert result.stderr == ""
    assert tomllib.loads(result.stdout) == {"a": 2, "b": [2, -3]}


@pytest.mark.parametrize("source, message", [
    ("a = [1", "Синтаксическая ошибка"),
    ("a = $(b)", "неизвестная константа"),
    ("a = 1 a = 2", "повторное объявление"),
])
def test_translation_error(tmp_path, source, message):
    """Вернуть ошибку без частичного TOML в стандартном выводе."""
    path = tmp_path / "bad.txt"
    path.write_text(source, encoding="utf-8")
    result = invoke("-i", str(path))
    assert result.returncode == EXIT_FAILURE
    assert result.stdout == ""
    assert message in result.stderr


def test_missing_file(tmp_path):
    """Обработать отсутствие входного файла."""
    result = invoke("-i", str(tmp_path / "missing.txt"))
    assert result.returncode == EXIT_FAILURE
    assert result.stdout == ""
    assert "Ошибка" in result.stderr


def test_invalid_encoding(tmp_path):
    """Обработать файл, не являющийся UTF-8."""
    path = tmp_path / "invalid.txt"
    path.write_bytes(b"\xff")
    result = invoke("-i", str(path))
    assert result.returncode == EXIT_FAILURE
    assert result.stdout == ""
    assert "Ошибка" in result.stderr


def test_required_argument():
    """Потребовать ключ входного файла."""
    result = invoke()
    assert result.returncode == ARGUMENT_ERROR
    assert result.stdout == ""
    assert "--input" in result.stderr


def test_help():
    """Показать справку по ключам программы."""
    result = invoke("--help")
    assert result.returncode == EXIT_SUCCESS
    assert "--input" in result.stdout
