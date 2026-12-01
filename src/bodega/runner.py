"""Process execution. The only module that starts processes (besides the CLI's ``run``)."""

from __future__ import annotations

import os
import signal
import subprocess
from dataclasses import dataclass

from bodega.model import LaunchSpec


@dataclass
class RunResult:
    exit_code: int | None
    stdout: str
    stderr: str
    timed_out: bool = False


def _kill_group(proc: subprocess.Popen) -> None:
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        proc.kill()


def run_captured(spec: LaunchSpec, timeout: float, inherit_env: bool = True) -> RunResult:
    """Run to completion with a hard timeout; the whole process group dies on timeout."""
    if inherit_env:
        env = {**os.environ, **spec.env}
    else:  # deterministic: used by the compatibility harness
        env = {"PATH": os.environ.get("PATH", ""), "HOME": os.environ.get("HOME", ""),
               "LC_ALL": "C", "LANG": "C", "TZ": "UTC", **spec.env}
    proc = subprocess.Popen(
        spec.argv, env=env, cwd=spec.cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        text=True, errors="replace", start_new_session=True,
    )
    try:
        out, err = proc.communicate(timeout=timeout)
        return RunResult(proc.returncode, out, err)
    except subprocess.TimeoutExpired:
        _kill_group(proc)
        out, err = proc.communicate()
        return RunResult(None, out or "", err or "", timed_out=True)


def run_interactive(spec: LaunchSpec) -> int:
    env = {**os.environ, **spec.env}
    return subprocess.call(spec.argv, env=env, cwd=spec.cwd)
