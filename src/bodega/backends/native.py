"""Runs host executables directly. Not a Windows engine: it exists so the harness, CLI and
tests can be exercised on any machine (including CI on Linux) without Wine installed."""

from __future__ import annotations

from pathlib import Path

from bodega.backends.base import Backend, Detection
from bodega.licenses import Component
from bodega.model import Bottle, LaunchSpec


class NativeBackend(Backend):
    name = "native"

    def components(self) -> list[Component]:
        return []

    def detect(self) -> Detection:
        return Detection(True, "always available (host executables only)")

    def build(self, bottle: Bottle, bottle_dir: Path, exe: str, args: list[str],
              profile_env: dict[str, str]) -> LaunchSpec:
        return LaunchSpec(argv=[exe, *args], env=self.merged_env(profile_env, bottle, {}))
