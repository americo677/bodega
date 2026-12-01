from __future__ import annotations

from bodega.strategies.base import Strategy, StrategyUnavailable
from bodega.strategies.fex import FexStrategy
from bodega.strategies.none import NoneStrategy
from bodega.strategies.rosetta import RosettaStrategy

__all__ = ["Strategy", "StrategyUnavailable", "get", "names", "default_for_backend"]

_STRATEGIES: dict[str, type[Strategy]] = {
    NoneStrategy.name: NoneStrategy,
    RosettaStrategy.name: RosettaStrategy,
    FexStrategy.name: FexStrategy,
}


def get(name: str) -> Strategy:
    if name not in _STRATEGIES:
        raise KeyError(f"unknown strategy {name!r}; available: {', '.join(names())}")
    return _STRATEGIES[name]()


def names() -> list[str]:
    return sorted(_STRATEGIES)


def default_for_backend(backend_name: str) -> str:
    """The `native` backend runs host programs, so it needs no translation; Wine defaults to the
    Rosetta baseline until a replacement is validated."""
    return "none" if backend_name == "native" else "rosetta"
