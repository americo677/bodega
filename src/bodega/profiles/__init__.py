"""Profiles: the defaults a bottle gets for a kind of workload.

The base ships only ``generic``. Specialised profiles live in their own modules
(``bodega.profiles.games``, ``bodega.profiles.productivity``) that register themselves on
import; this loader picks them up when present, so each branch only *adds* files.
"""

from __future__ import annotations

import importlib
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Profile:
    name: str
    description: str
    components: tuple[str, ...] = ("wine",)       # names from bodega.licenses.KNOWN
    env: dict[str, str] = field(default_factory=dict)
    settings: dict[str, object] = field(default_factory=dict)


_REGISTRY: dict[str, Profile] = {}


def register(profile: Profile) -> Profile:
    _REGISTRY[profile.name] = profile
    return profile


def get(name: str) -> Profile:
    if name not in _REGISTRY:
        raise KeyError(f"unknown profile {name!r}; available: {', '.join(names())}")
    return _REGISTRY[name]


def names() -> list[str]:
    return sorted(_REGISTRY)


register(Profile(
    name="generic",
    description="Neutral defaults; no workload-specific tuning.",
    env={"WINEDEBUG": "-all"},
))


def _load_optional() -> None:
    for module in ("games", "productivity"):
        try:
            importlib.import_module(f"bodega.profiles.{module}")
        except ModuleNotFoundError as exc:
            if exc.name != f"bodega.profiles.{module}":
                raise


_load_optional()
