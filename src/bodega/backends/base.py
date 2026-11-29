"""The backend contract. Every Windows-compatibility engine sits behind this interface, so no
single engine (Wine today, something of our own later) is hard-wired into the product layer."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path

from bodega.licenses import Component
from bodega.model import Bottle, LaunchSpec


@dataclass(frozen=True)
class Detection:
    available: bool
    detail: str


class Backend(ABC):
    name: str = ""

    @abstractmethod
    def components(self) -> list[Component]:
        """Third-party pieces this backend itself depends on."""

    @abstractmethod
    def detect(self) -> Detection:
        """Is the engine usable on this machine? Must not start anything long-running."""

    @abstractmethod
    def build(self, bottle: Bottle, bottle_dir: Path, exe: str, args: list[str],
              profile_env: dict[str, str]) -> LaunchSpec:
        """Pure: return the command to run ``exe`` inside the bottle. Never executes it."""

    def init_spec(self, bottle: Bottle, bottle_dir: Path) -> LaunchSpec | None:
        """Optional one-time command that initialises a fresh bottle."""
        return None

    @staticmethod
    def merged_env(profile_env: dict[str, str], bottle: Bottle, extra: dict[str, str]) -> dict[str, str]:
        env: dict[str, str] = {}
        env.update(profile_env)
        env.update(bottle.env)
        env.update(extra)
        return env
