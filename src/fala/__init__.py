"""Fala: understand your PC before you touch it.
Fala : comprends ton PC avant d'y toucher.
"""

from importlib.metadata import PackageNotFoundError, version


def app_version() -> str:
    """Version of the installed package, written only in pyproject.toml.
    Version du paquet installé, écrite seulement dans pyproject.toml.
    """
    try:
        return version("le-fala")
    except PackageNotFoundError:
        return "dev"
