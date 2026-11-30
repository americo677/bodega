"""Compose profile + backend + strategy into one launch command. Pure: starts nothing."""

from __future__ import annotations

from pathlib import Path

from bodega import backends, profiles, strategies
from bodega.model import Bottle, LaunchSpec


def build_launch(bottle: Bottle, bottle_dir: Path, exe: str, args: list[str]) -> LaunchSpec:
    profile = profiles.get(bottle.profile)
    spec = backends.get(bottle.backend).build(bottle, bottle_dir, exe, list(args), dict(profile.env))
    return strategies.get(bottle.strategy).wrap(spec)


def build_init(bottle: Bottle, bottle_dir: Path) -> LaunchSpec | None:
    spec = backends.get(bottle.backend).init_spec(bottle, bottle_dir)
    if spec is None:
        return None
    return strategies.get(bottle.strategy).wrap(spec)
