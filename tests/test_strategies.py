import sys

import pytest

from bodega import strategies
from bodega.model import LaunchSpec
from bodega.strategies import StrategyUnavailable


def spec():
    return LaunchSpec(argv=["wine64", "app.exe", "/x"], env={"A": "1"}, cwd="/w")


def test_registry_lists_three_strategies():
    assert strategies.names() == ["fex", "none", "rosetta"]
    with pytest.raises(KeyError):
        strategies.get("nope")


def test_none_strategy_is_an_unchanged_copy():
    s = spec()
    out = strategies.get("none").wrap(s)
    assert out == s and out is not s and out.argv is not s.argv


def test_rosetta_wraps_with_arch_x86_64_and_keeps_env_and_cwd():
    out = strategies.get("rosetta").wrap(spec())
    assert out.argv == ["arch", "-x86_64", "wine64", "app.exe", "/x"]
    assert out.env == {"A": "1"} and out.cwd == "/w"


def test_rosetta_declares_x86_wine_and_its_availability_risk():
    r = strategies.get("rosetta")
    assert r.wine_arch == "x86_64"
    assert [c.name for c in r.components()] == ["rosetta2"]
    assert r.components()[0].availability_risk


def test_rosetta_detect_reports_not_macos_on_linux(monkeypatch):
    monkeypatch.setattr(sys, "platform", "linux")
    det = strategies.get("rosetta").detect()
    assert det.available is False and "not macOS" in det.detail


def test_rosetta_detect_needs_apple_silicon(monkeypatch):
    monkeypatch.setattr(sys, "platform", "darwin")
    monkeypatch.setattr("platform.machine", lambda: "x86_64")
    assert "not Apple Silicon" in strategies.get("rosetta").detect().detail


def test_fex_is_a_skeleton_that_refuses_to_wrap():
    fex = strategies.get("fex")
    assert fex.wine_arch == "arm64"
    with pytest.raises(StrategyUnavailable, match="skeleton"):
        fex.wrap(spec())


def test_fex_detect_is_never_available_even_with_a_binary(monkeypatch, tmp_path):
    binary = tmp_path / "fex"
    binary.write_text("x")
    monkeypatch.setenv("BODEGA_FEX", str(binary))
    det = strategies.get("fex").detect()
    assert det.available is False and "skeleton" in det.detail


def test_default_for_backend():
    assert strategies.default_for_backend("native") == "none"
    assert strategies.default_for_backend("wine") == "rosetta"
