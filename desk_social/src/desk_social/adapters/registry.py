"""Adapter registry — map platform name → PlatformAdapter instance."""

from __future__ import annotations

from desk_social.adapters.base import PlatformAdapter

_REGISTRY: dict[str, PlatformAdapter] = {}


def register_adapter(adapter: PlatformAdapter) -> PlatformAdapter:
    key = adapter.name.strip().lower()
    if not key or key == "base":
        raise ValueError("adapter must declare a real .name")
    _REGISTRY[key] = adapter
    return adapter


def get_adapter(platform: str) -> PlatformAdapter:
    key = platform.strip().lower()
    if key not in _REGISTRY:
        known = ", ".join(sorted(_REGISTRY)) or "(none)"
        raise KeyError(f"unknown platform {platform!r}; known: {known}")
    return _REGISTRY[key]


def list_adapters() -> list[str]:
    return sorted(_REGISTRY)
