"""Environment checks. Honest about what the current machine can and cannot do."""

from __future__ import annotations

import platform
import sys
from dataclasses import dataclass

from bodega import backends, strategies


@dataclass
class Check:
    name: str
    ok: bool
    detail: str


def run_checks() -> list[Check]:
    checks = []
    checks.append(Check("python >= 3.10", sys.version_info >= (3, 10), platform.python_version()))
    is_mac = sys.platform == "darwin"
    checks.append(Check("macOS", is_mac, platform.platform() if is_mac
                        else "not macOS: Windows programs cannot be run here"))
    is_arm = platform.machine() in ("arm64", "aarch64")
    checks.append(Check("Apple Silicon (arm64)", is_arm, platform.machine()))
    for name in backends.names():
        det = backends.get(name).detect()
        checks.append(Check(f"backend: {name}", det.available, det.detail))
    for name in strategies.names():
        det = strategies.get(name).detect()
        checks.append(Check(f"strategy: {name}", det.available, det.detail))
    return checks


def render(checks: list[Check]) -> str:
    return "\n".join(f"[{'ok' if c.ok else '!!'}] {c.name}: {c.detail}" for c in checks)
