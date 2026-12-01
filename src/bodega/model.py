"""Plain data types shared by every layer. No behaviour that touches the disk or processes."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass
class Bottle:
    """One isolated Windows environment. Persisted as ``bottle.json``."""

    id: str
    name: str
    profile: str = "generic"
    backend: str = "wine"
    strategy: str = "none"      # execution strategy: how x86 code reaches an ARM64 Mac
    arch: str = "arm64"
    env: dict[str, str] = field(default_factory=dict)
    created: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(timespec="seconds")
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id, "name": self.name, "profile": self.profile,
            "backend": self.backend, "strategy": self.strategy, "arch": self.arch,
            "env": dict(self.env), "created": self.created,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Bottle":
        return cls(
            id=data["id"], name=data["name"], profile=data.get("profile", "generic"),
            backend=data.get("backend", "wine"), strategy=data.get("strategy", "none"),
            arch=data.get("arch", "arm64"),
            env=dict(data.get("env", {})), created=data.get("created", ""),
        )


@dataclass(frozen=True)
class Detection:
    """Whether a backend or strategy is usable on this machine, and why."""

    available: bool
    detail: str


@dataclass
class LaunchSpec:
    """Everything needed to start a process; building one never starts anything."""

    argv: list[str]
    env: dict[str, str] = field(default_factory=dict)
    cwd: str | None = None
