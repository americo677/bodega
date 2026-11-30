"""Bottle persistence: one directory per bottle with a ``bottle.json`` and a ``prefix/`` folder."""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

from bodega.model import Bottle


class StoreError(Exception):
    pass


def slugify(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.strip().lower()).strip("-")
    if not slug:
        raise StoreError(f"cannot derive an id from name {name!r}")
    return slug


class BottleStore:
    def __init__(self, root: Path):
        self.root = Path(root)

    def bottle_dir(self, bottle_id: str) -> Path:
        return self.root / bottle_id

    def prefix_dir(self, bottle_id: str) -> Path:
        return self.bottle_dir(bottle_id) / "prefix"

    def create(self, name: str, profile: str = "generic", backend: str = "wine",
               strategy: str = "none") -> Bottle:
        base = slugify(name)
        bottle_id, n = base, 2
        while self.bottle_dir(bottle_id).exists():
            bottle_id, n = f"{base}-{n}", n + 1
        bottle = Bottle(id=bottle_id, name=name, profile=profile, backend=backend,
                        strategy=strategy)
        self.prefix_dir(bottle_id).mkdir(parents=True)
        self._write(bottle)
        return bottle

    def get(self, bottle_id: str) -> Bottle:
        manifest = self.bottle_dir(bottle_id) / "bottle.json"
        if not manifest.is_file():
            raise StoreError(f"no such bottle: {bottle_id}")
        return Bottle.from_dict(json.loads(manifest.read_text(encoding="utf-8")))

    def list(self) -> list[Bottle]:
        if not self.root.is_dir():
            return []
        out = []
        for child in sorted(self.root.iterdir()):
            if (child / "bottle.json").is_file():
                out.append(self.get(child.name))
        return out

    def delete(self, bottle_id: str) -> None:
        target = self.bottle_dir(bottle_id).resolve()
        if self.root.resolve() not in target.parents:
            raise StoreError("refusing to delete outside the bottles directory")
        if not (target / "bottle.json").is_file():
            raise StoreError(f"no such bottle: {bottle_id}")
        shutil.rmtree(target)

    def _write(self, bottle: Bottle) -> None:
        path = self.bottle_dir(bottle.id) / "bottle.json"
        path.write_text(json.dumps(bottle.to_dict(), indent=2) + "\n", encoding="utf-8")
