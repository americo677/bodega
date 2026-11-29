"""Wine backend: builds command lines for a Wine binary. It does not bundle or download Wine;
point ``BODEGA_WINE`` at a binary, or have ``wine64``/``wine`` on PATH.

Command construction is pure and unit-tested on any OS. Actually running Windows programs
needs a real Wine on a real Mac, which has NOT been exercised in this repo's test suite.
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path

from bodega.backends.base import Backend, Detection
from bodega.licenses import KNOWN, Component
from bodega.model import Bottle, LaunchSpec


class WineBackend(Backend):
    name = "wine"

    def components(self) -> list[Component]:
        return [KNOWN["wine"]]

    def binary(self) -> str | None:
        override = os.environ.get("BODEGA_WINE")
        if override:
            return override if os.path.isfile(override) else None
        return shutil.which("wine64") or shutil.which("wine")

    def detect(self) -> Detection:
        found = self.binary()
        if found:
            return Detection(True, found)
        return Detection(False, "no Wine binary found (set BODEGA_WINE or put wine64 on PATH)")

    def _env(self, bottle: Bottle, bottle_dir: Path, profile_env: dict[str, str]) -> dict[str, str]:
        return self.merged_env(profile_env, bottle, {"WINEPREFIX": str(bottle_dir / "prefix")})

    def build(self, bottle: Bottle, bottle_dir: Path, exe: str, args: list[str],
              profile_env: dict[str, str]) -> LaunchSpec:
        binary = self.binary() or "wine64"
        return LaunchSpec(argv=[binary, exe, *args], env=self._env(bottle, bottle_dir, profile_env))

    def init_spec(self, bottle: Bottle, bottle_dir: Path) -> LaunchSpec | None:
        binary = self.binary() or "wine64"
        return LaunchSpec(argv=[binary, "wineboot", "--init"],
                          env=self._env(bottle, bottle_dir, {}))
