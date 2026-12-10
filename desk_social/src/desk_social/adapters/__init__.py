"""Platform adapters: generic interface + concrete publishers."""

from desk_social.adapters.base import PlatformAdapter
from desk_social.adapters.console import ConsoleAdapter
from desk_social.adapters.registry import get_adapter, list_adapters, register_adapter

# Ensure built-in adapters register on import.
from desk_social.adapters import console as _console  # noqa: F401

__all__ = [
    "PlatformAdapter",
    "ConsoleAdapter",
    "get_adapter",
    "list_adapters",
    "register_adapter",
]
