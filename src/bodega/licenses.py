"""Licence policy: the project's "no dependency we cannot use commercially" rule, made executable.

Every component a bottle's stack relies on is described by a ``Component``. ``check()`` turns
that into findings. In ``release`` mode anything unverified or unclear is an ERROR, so a
release cannot ship on an assumption.

IMPORTANT: the ``KNOWN`` table below was written from general knowledge, NOT verified against
upstream licence texts. Every entry has ``verified=False``. A human must read the upstream
licence, then set ``verified=True`` with ``verified_on`` and ``verified_by``.
"""

from __future__ import annotations

from dataclasses import dataclass

ERROR, WARN, INFO = "ERROR", "WARN", "INFO"

WEAK_COPYLEFT = {"LGPL-2.1-or-later", "LGPL-2.1-only", "LGPL-3.0-or-later"}
PERMISSIVE = {"MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "Zlib", "ISC"}


@dataclass(frozen=True)
class Component:
    name: str
    role: str
    license: str                      # SPDX id, or "Proprietary"
    commercial_use: str               # "yes" | "no" | "unclear"
    availability_risk: str = ""       # free text: why it may disappear or change
    verified: bool = False
    verified_on: str = ""
    verified_by: str = ""
    note: str = ""


@dataclass(frozen=True)
class Finding:
    level: str
    component: str
    message: str


KNOWN: dict[str, Component] = {c.name: c for c in [
    Component("wine", "Windows API layer", "LGPL-2.1-or-later", "yes",
              note="Weak copyleft: publish your modifications to Wine; allow relinking."),
    Component("dxvk", "Direct3D 9/10/11 -> Vulkan", "Zlib", "yes"),
    Component("vkd3d", "Direct3D 12 -> Vulkan", "LGPL-2.1-or-later", "yes"),
    Component("moltenvk", "Vulkan -> Metal", "Apache-2.0", "yes"),
    Component("fex-emu", "x86 -> ARM64 user-space translation", "MIT", "yes",
              note="Upstream targets Linux; a macOS port would be our own work."),
    Component("box64", "x86_64 -> ARM64 user-space translation", "MIT", "yes",
              note="Upstream targets Linux; a macOS port would be our own work."),
    Component("d3dmetal", "Direct3D 12 -> Metal (Apple, from Game Porting Toolkit)", "Proprietary",
              "unclear",
              note="Redistribution terms asked about publicly on the Apple Developer Forums "
                   "(thread 841547) with no reply at the time of writing."),
    Component("rosetta2", "x86_64 -> ARM64 translation shipped with macOS", "Proprietary", "yes",
              availability_risk="Apple has announced Rosetta's retirement (stated from memory, "
                                "not verified in this repo's session); the CPU translator must "
                                "become replaceable.",
              note="System component: used on the end user's Mac, not redistributed by us."),
]}


def check(components: list[Component], release: bool = False) -> list[Finding]:
    findings: list[Finding] = []
    for c in components:
        if c.commercial_use == "no":
            findings.append(Finding(ERROR, c.name, "licence forbids commercial use"))
        elif c.commercial_use == "unclear":
            level = ERROR if release else WARN
            findings.append(Finding(level, c.name, "commercial/redistribution terms are unclear"))
        if not c.verified:
            level = ERROR if release else WARN
            findings.append(Finding(level, c.name, "licence not verified against upstream text"))
        if release and c.license not in PERMISSIVE | WEAK_COPYLEFT:
            findings.append(Finding(ERROR, c.name, f"licence {c.license!r} is not on the allow-list"))
        if c.availability_risk:
            findings.append(Finding(WARN, c.name, f"availability risk: {c.availability_risk}"))
        if c.license in WEAK_COPYLEFT:
            findings.append(Finding(INFO, c.name, "weak copyleft: " + (c.note or "keep modifications open")))
    return findings


def passed(findings: list[Finding]) -> bool:
    return not any(f.level == ERROR for f in findings)


def resolve(names: list[str]) -> list[Component]:
    missing = [n for n in names if n not in KNOWN]
    if missing:
        raise KeyError(f"unknown components: {', '.join(missing)}")
    return [KNOWN[n] for n in names]
