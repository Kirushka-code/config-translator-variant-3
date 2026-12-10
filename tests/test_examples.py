"""Проверки примеров из двух предметных областей."""

from pathlib import Path
import tomllib

from src.translator import translate

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def load_example(name):
    """Преобразовать файл примера и разобрать полученный TOML."""
    source = (EXAMPLES / name).read_text(encoding="utf-8")
    return tomllib.loads(translate(source))


def test_network():
    """Проверить параметры сетевого сервиса."""
    assert load_example("network.conf") == {
        "http_port": 8080, "https_port": 443, "timeout": 30,
        "ports": [8080, 443], "retry_delays": [1, 3, 5],
        "profiles": [[8080, 443], [30, [1, 3, 5]]],
    }


def test_greenhouse():
    """Проверить параметры автоматизации теплицы."""
    assert load_example("greenhouse.conf") == {
        "min_temp": -5, "max_temp": 28, "thresholds": [-5, 28],
        "sensor_ids": [101, 102, 103],
        "zone_settings": [[101, 102, 103], [-5, 28]],
        "disabled_zones": [],
    }
