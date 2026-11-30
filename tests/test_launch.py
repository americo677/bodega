from pathlib import Path

import pytest

from bodega.launch import build_init, build_launch
from bodega.model import Bottle
from bodega.strategies import StrategyUnavailable


def bottle(strategy, backend="wine"):
    return Bottle(id="b", name="b", backend=backend, strategy=strategy)


def test_wine_under_rosetta_composes_arch_then_wine(monkeypatch, tmp_path):
    fake = tmp_path / "wine64"
    fake.write_text("#!/bin/sh\n")
    monkeypatch.setenv("BODEGA_WINE", str(fake))
    spec = build_launch(bottle("rosetta"), Path("/d/b"), "a.exe", ["-v"])
    assert spec.argv == ["arch", "-x86_64", str(fake), "a.exe", "-v"]
    assert spec.env["WINEPREFIX"] == "/d/b/prefix"


def test_init_command_is_wrapped_by_the_strategy():
    spec = build_init(bottle("rosetta"), Path("/d/b"))
    assert spec.argv[:2] == ["arch", "-x86_64"] and spec.argv[-2:] == ["wineboot", "--init"]


def test_native_backend_needs_no_init():
    assert build_init(bottle("none", backend="native"), Path("/d")) is None


def test_none_strategy_leaves_the_backend_command_untouched():
    spec = build_launch(bottle("none", backend="native"), Path("/d"), "echo", ["hi"])
    assert spec.argv == ["echo", "hi"]


def test_fex_bottle_cannot_build_a_launch():
    with pytest.raises(StrategyUnavailable):
        build_launch(bottle("fex"), Path("/d"), "a.exe", [])


def test_bottle_strategy_roundtrips_and_old_manifests_default_to_none():
    b = Bottle(id="x", name="x", strategy="rosetta")
    assert Bottle.from_dict(b.to_dict()).strategy == "rosetta"
    old = b.to_dict()
    del old["strategy"]
    assert Bottle.from_dict(old).strategy == "none"
