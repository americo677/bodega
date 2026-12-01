"""Licence policy: the project's "no dependency we cannot use commercially" rule, made executable.

Every component a bottle's stack relies on is described by a ``Component``. ``check()`` turns
that into findings. In ``release`` mode anything unverified or unclear is an ERROR, so a
release cannot ship on an assumption.

IMPORTANT: ``verified`` means "a human read the upstream licence text and recorded it". Every
entry below has ``verified=False``. The ``owner``, ``url`` and ``license`` fields were collected
from repository pages and distribution copyright files (Debian) in November 2026, which is
useful evidence but not the same thing; the ``note`` says what each came from. To flip an entry,
read the upstream licence, then set ``verified=True`` with ``verified_on`` and ``verified_by``.
"""

from __future__ import annotations

from dataclasses import dataclass

ERROR, WARN, INFO = "ERROR", "WARN", "INFO"

WEAK_COPYLEFT = {"LGPL-2.1-or-later", "LGPL-2.1-only", "LGPL-2.1", "LGPL-3.0-or-later"}
PERMISSIVE = {"MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "Zlib", "ISC"}


@dataclass(frozen=True)
class Component:
    name: str
    role: str
    license: str                      # SPDX id, "Proprietary", or "unverified"
    commercial_use: str               # "yes" | "no" | "unclear"
    owner: str = ""
    url: str = ""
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
    Component(
        "wine", "Windows API layer", "LGPL-2.1-or-later", "yes",
        owner="Wine project (authors listed in its AUTHORS file)", url="https://www.winehq.org",
        note="Licence per Debian's copyright file. Publish your modifications to Wine; allow "
             "relinking. Source repository address not opened in research."),
    Component(
        "dxvk", "Direct3D 8/9/10/11 -> Vulkan", "Zlib", "yes",
        owner="Philip Rebohle (copyright holder)", url="https://github.com/doitsujin/dxvk",
        note="Zlib per Debian's copyright file; some bundled files carry other licences (an "
             "SIL-OFL-1.1 font, BSD-3-Clause headers). Its README mentions Linux, not macOS."),
    Component(
        "vkd3d", "Direct3D 12 -> Vulkan (Wine's vkd3d)", "LGPL-2.1-or-later", "yes",
        owner="Wine project", url="https://www.winehq.org",
        note="Licence per Debian's copyright file."),
    Component(
        "vkd3d-proton", "Direct3D 12 -> Vulkan (separate project from Wine's vkd3d)",
        "unverified", "unclear",
        owner="HansKristian-Work (GitHub account; not verified)",
        url="https://github.com/HansKristian-Work/vkd3d-proton",
        note="Address given from memory. Not read in this project's research: licence unknown."),
    Component(
        "moltenvk", "Vulkan 1.2 subset -> Metal", "Apache-2.0", "yes",
        owner="The Brenwill Workshop Ltd (copyright); hosted in the KhronosGroup organisation",
        url="https://github.com/KhronosGroup/MoltenVK",
        note="Licence per its README. Not fully conformant with the Vulkan specification."),
    Component(
        "dxmt", "Direct3D 10/11 -> Metal directly (for Wine on macOS)", "LGPL-2.1", "yes",
        owner="3Shain (GitHub account)", url="https://github.com/3Shain/dxmt",
        note="Repository page lists LGPL-2.1 plus two further licence files (LICENSE.OLD, "
             "COPYING.LIB): read all three before use. Maturity not assessed."),
    Component(
        "fex-emu", "x86/x86-64 -> ARM64 emulator", "MIT", "yes",
        owner="FEX-Emu organisation", url="https://github.com/FEX-Emu/FEX",
        availability_risk="upstream supports Linux only; its maintainer said in Nov 2023 there "
                          "were no plans to support macOS",
        note="Licence per repository page."),
    Component(
        "fex-darwin-fork", "FEXCore ported to macOS arm64 (community fork)", "MIT", "yes",
        owner="Zagrios (GitHub account)", url="https://github.com/Zagrios/FEX",
        availability_risk="experimental community fork (1 star, 0 forks when read); ports "
                          "FEXCore only and serves Linux system calls for Linux guests; "
                          "upstream has no macOS plans",
        note="States 'FEX is MIT licensed'; no separate licence for the fork's changes."),
    Component(
        "box64", "x86_64 -> ARM64 emulator", "MIT", "yes",
        owner="ptitSeb (GitHub account)", url="https://github.com/ptitSeb/box64",
        note="Linux-oriented; its Wine WOW64 integration is described as experimental."),
    Component(
        "hangover", "Wine + FEX/Box64 integration for x86 Windows apps on ARM64", "LGPL-2.1",
        "yes", owner="AndreRH (GitHub account)", url="https://github.com/AndreRH/hangover",
        availability_risk="Linux only; its author said they would invest less time",
        note="Reference for how the pieces are assembled, not a macOS solution."),
    Component(
        "d3dmetal", "Direct3D 12 -> Metal (Apple, from Game Porting Toolkit)", "Proprietary",
        "unclear", owner="Apple", url="https://developer.apple.com/forums/thread/841547",
        note="Redistribution terms asked about on the Apple Developer Forums (thread 841547); "
             "no reply when read. The URL is that thread."),
    Component(
        "rosetta2", "x86_64 -> ARM64 translation shipped with macOS", "Proprietary", "yes",
        owner="Apple",
        availability_risk="Apple: general-purpose Rosetta available through macOS 27; after "
                          "that only a subset for older unmaintained games (MacRumors, "
                          "June 2026). CodeWeavers expects macOS 28 to drop it in late 2027.",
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
            findings.append(Finding(INFO, c.name, "weak copyleft: keep modifications open"))
    return findings


def passed(findings: list[Finding]) -> bool:
    return not any(f.level == ERROR for f in findings)


def resolve(names: list[str]) -> list[Component]:
    missing = [n for n in names if n not in KNOWN]
    if missing:
        raise KeyError(f"unknown components: {', '.join(missing)}")
    return [KNOWN[n] for n in names]
