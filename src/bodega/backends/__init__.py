from __future__ import annotations

from bodega.backends.base import Backend
from bodega.backends.native import NativeBackend
from bodega.backends.wine import WineBackend

_BACKENDS: dict[str, type[Backend]] = {
    WineBackend.name: WineBackend,
    NativeBackend.name: NativeBackend,
}


def get(name: str) -> Backend:
    if name not in _BACKENDS:
        raise KeyError(f"unknown backend {name!r}; available: {', '.join(names())}")
    return _BACKENDS[name]()


def names() -> list[str]:
    return sorted(_BACKENDS)
