"""Ensure the configured temporary-test parent exists in a fresh checkout."""
from pathlib import Path


def pytest_configure(config):
    temporary=config.getoption('basetemp')
    if temporary:
        Path(temporary).resolve().parent.mkdir(parents=True,exist_ok=True)
