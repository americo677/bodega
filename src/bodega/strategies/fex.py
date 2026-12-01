"""FEX strategy: SKELETON. It detects, it does not run.

The intended design is a native ARM64 Wine build that loads FEX as the x86 emulator for guest
code (the arrangement the Hangover project uses on Linux). There is no verified way to do that on
macOS yet:

* Upstream FEX supports Linux only; its maintainer said in 2023 there were no plans for macOS.
* A community fork (Zagrios/FEX) ports FEXCore to macOS arm64, but serves Linux system calls for
  Linux guests and says nothing about Windows (PE) mode.
* CodeWeavers is shipping its own ARM64 CrossOver build with FEX; whether that code is public is
  unknown.

The real integration work happens on the ``strategy/fex`` branch. Until it merges, ``wrap``
refuses to produce a command, so nothing can silently pretend to run through FEX.
"""

from __future__ import annotations

import os

from bodega.licenses import KNOWN, Component
from bodega.model import Detection, LaunchSpec
from bodega.strategies.base import Strategy, StrategyUnavailable


class FexStrategy(Strategy):
    name = "fex"
    description = "Native ARM64 Wine plus the FEX emulator (skeleton: not implemented on macOS)."
    wine_arch = "arm64"

    def components(self) -> list[Component]:
        return [KNOWN["fex-emu"]]

    def detect(self) -> Detection:
        path = os.environ.get("BODEGA_FEX")
        if path and os.path.exists(path):
            return Detection(False, f"{path} found, but the FEX strategy is a skeleton "
                                    "(see docs/STRATEGIES.md and the strategy/fex branch)")
        return Detection(False, "skeleton: no verified way to run FEX with Wine on macOS yet "
                                "(see docs/STRATEGIES.md)")

    def wrap(self, spec: LaunchSpec) -> LaunchSpec:
        raise StrategyUnavailable(
            "the 'fex' strategy is a skeleton: there is no verified way to run FEX with Wine on "
            "macOS yet. See docs/STRATEGIES.md; the integration work lives on the strategy/fex "
            "branch.")
