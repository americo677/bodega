"""Rosetta 2 strategy: the baseline, and the one with an end date.

Apple's Rosetta runs x86-64 programs on Apple Silicon. Here an x86-64 Wine build runs as a whole
under it, so the only wrapping needed is to request the x86-64 slice with ``arch -x86_64``.

Status, stated plainly: the command construction is unit-tested; it has NOT been run on a Mac,
and the use of ``arch -x86_64`` to reach Rosetta is from general knowledge, not verified here.

Apple has said Rosetta is available as a general-purpose tool through macOS 27 and, after that,
only a subset for older unmaintained games remains (reported by MacRumors, June 2026).
CodeWeavers expects macOS 28 to drop it in late 2027. This strategy is therefore the baseline to
compare a replacement against, not a long-term foundation.
"""

from __future__ import annotations

import platform
import subprocess
import sys

from bodega.licenses import KNOWN, Component
from bodega.model import Detection, LaunchSpec
from bodega.strategies.base import Strategy


class RosettaStrategy(Strategy):
    name = "rosetta"
    description = "x86-64 Wine under Apple's Rosetta 2 (baseline; being retired by Apple)."
    wine_arch = "x86_64"

    def components(self) -> list[Component]:
        return [KNOWN["rosetta2"]]

    def detect(self) -> Detection:
        if sys.platform != "darwin":
            return Detection(False, "not macOS")
        if platform.machine() not in ("arm64", "aarch64"):
            return Detection(False, "not Apple Silicon (Rosetta is not needed on Intel)")
        try:
            result = subprocess.run(["arch", "-x86_64", "/usr/bin/true"],
                                    capture_output=True, timeout=10)
        except (OSError, subprocess.TimeoutExpired) as exc:
            return Detection(False, f"could not run 'arch': {exc}")
        if result.returncode == 0:
            return Detection(True, "Rosetta answers to 'arch -x86_64'")
        return Detection(False, "Rosetta does not answer to 'arch -x86_64' (not installed?)")

    def wrap(self, spec: LaunchSpec) -> LaunchSpec:
        return LaunchSpec(argv=["arch", "-x86_64", *spec.argv], env=dict(spec.env), cwd=spec.cwd)
