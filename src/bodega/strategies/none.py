"""No translation: run the command as given. Used with the ``native`` backend (tests, CI, the
harness self-check) and anywhere the host already speaks the program's instruction set."""

from __future__ import annotations

from bodega.licenses import Component
from bodega.model import Detection, LaunchSpec
from bodega.strategies.base import Strategy


class NoneStrategy(Strategy):
    name = "none"
    description = "No CPU translation: run the command unchanged."
    wine_arch = "host"

    def components(self) -> list[Component]:
        return []

    def detect(self) -> Detection:
        return Detection(True, "always available")

    def wrap(self, spec: LaunchSpec) -> LaunchSpec:
        return LaunchSpec(argv=list(spec.argv), env=dict(spec.env), cwd=spec.cwd)
