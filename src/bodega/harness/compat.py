"""Compatibility harness: run the same cases in two bottles (typically two different backends or
two versions of one) and report where observable behaviour diverges.

It answers "does B behave like A?" for the cases you give it. It does not prove a program works;
a clean report over a small case set says little, and the report states how many cases ran.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from bodega import profiles
from bodega.backends import get as get_backend
from bodega.model import Bottle
from bodega.runner import RunResult, run_captured


@dataclass
class Case:
    id: str
    exe: str
    args: list[str] = field(default_factory=list)
    critical: bool = False


@dataclass
class Divergence:
    case_id: str
    critical: bool
    reasons: list[str]


@dataclass
class Report:
    total: int
    divergences: list[Divergence]

    @property
    def critical_failures(self) -> int:
        return sum(1 for d in self.divergences if d.critical)

    @property
    def passed(self) -> bool:
        return not self.divergences


def load_cases(path: Path) -> list[Case]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return [Case(id=c["id"], exe=c["exe"], args=list(c.get("args", [])),
                 critical=bool(c.get("critical", False))) for c in data["cases"]]


def _norm(text: str) -> str:
    return "\n".join(line.rstrip() for line in text.replace("\r\n", "\n").split("\n")).strip()


def run_case(bottle: Bottle, bottle_dir: Path, case: Case, timeout: float) -> RunResult:
    backend = get_backend(bottle.backend)
    profile = profiles.get(bottle.profile)
    spec = backend.build(bottle, bottle_dir, case.exe, case.args, dict(profile.env))
    return run_captured(spec, timeout=timeout, inherit_env=False)


def compare(a: RunResult, b: RunResult) -> list[str]:
    reasons = []
    if a.timed_out != b.timed_out:
        reasons.append(f"timeout differs (A={a.timed_out}, B={b.timed_out})")
    if a.exit_code != b.exit_code:
        reasons.append(f"exit code differs (A={a.exit_code}, B={b.exit_code})")
    if _norm(a.stdout) != _norm(b.stdout):
        reasons.append("stdout differs")
    return reasons


def run_suite(a: tuple[Bottle, Path], b: tuple[Bottle, Path], cases: list[Case],
              timeout: float = 30.0) -> Report:
    divergences = []
    for case in cases:
        ra = run_case(a[0], a[1], case, timeout)
        rb = run_case(b[0], b[1], case, timeout)
        reasons = compare(ra, rb)
        if reasons:
            divergences.append(Divergence(case.id, case.critical, reasons))
    return Report(total=len(cases), divergences=divergences)


def render(report: Report) -> str:
    lines = [f"cases run: {report.total}", f"divergences: {len(report.divergences)}"
             f" (critical: {report.critical_failures})"]
    for d in report.divergences:
        tag = " [critical]" if d.critical else ""
        lines.append(f"  - {d.case_id}{tag}: {'; '.join(d.reasons)}")
    if report.total < 30:
        lines.append(f"note: only {report.total} cases; a clean result is weak evidence")
    lines.append("RESULT: " + ("MATCH" if report.passed else "DIVERGENCE"))
    return "\n".join(lines)
