"""Where Bodega keeps its data. ``BODEGA_HOME`` overrides everything (used by tests)."""

from __future__ import annotations

import os
import sys
from pathlib import Path


def bodega_home() -> Path:
    override = os.environ.get("BODEGA_HOME")
    if override:
        return Path(override).expanduser()
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "Bodega"
    return Path.home() / ".local" / "share" / "bodega"


def bottles_root() -> Path:
    return bodega_home() / "bottles"
