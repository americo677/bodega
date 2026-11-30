"""Execution strategies: how a Windows program's x86 code reaches an Apple Silicon CPU.

A strategy is more than "a translator". The two routes this project cares about differ in which
Wine build they need and in how the guest program is loaded:

* ``rosetta``: an x86-64 Wine build runs as a whole under Apple's Rosetta 2.
* ``fex``: a native ARM64 Wine build loads an x86 emulator (FEX) for the guest code.

So a strategy declares the Wine architecture it expects, the third-party components it adds to
the licence stack, whether it is usable here, and how it wraps a launch command.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from bodega.licenses import Component
from bodega.model import Detection, LaunchSpec


class StrategyUnavailable(Exception):
    """The strategy cannot launch anything on this machine (or is not implemented yet)."""


class Strategy(ABC):
    name: str = ""
    description: str = ""
    wine_arch: str = "host"           # "x86_64" | "arm64" | "host" (no constraint)

    @abstractmethod
    def components(self) -> list[Component]:
        """Third-party pieces this strategy relies on (feeds the licence gate)."""

    @abstractmethod
    def detect(self) -> Detection:
        """Is the strategy usable on this machine? Must not start anything long-running."""

    @abstractmethod
    def wrap(self, spec: LaunchSpec) -> LaunchSpec:
        """Pure: return the command that runs ``spec`` under this strategy.

        Raises ``StrategyUnavailable`` when the strategy cannot run at all.
        """
