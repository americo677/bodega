from pathlib import Path

from bodega import backends
from bodega.model import Bottle


def bottle(backend="wine"):
    return Bottle(id="b", name="b", backend=backend, env={"FOO": "bar"})


def test_wine_build_sets_prefix_and_merges_env(monkeypatch, tmp_path):
    fake = tmp_path / "wine64"
    fake.write_text("#!/bin/sh\n")
    monkeypatch.setenv("BODEGA_WINE", str(fake))
    spec = backends.get("wine").build(bottle(), Path("/data/b"), "C:\\app.exe", ["/x"],
                                      {"WINEDEBUG": "-all"})
    assert spec.argv == [str(fake), "C:\\app.exe", "/x"]
    assert spec.env["WINEPREFIX"] == "/data/b/prefix"
    assert spec.env["WINEDEBUG"] == "-all" and spec.env["FOO"] == "bar"


def test_bottle_env_overrides_profile_env():
    b = Bottle(id="b", name="b", env={"WINEDEBUG": "+all"})
    spec = backends.get("wine").build(b, Path("/d"), "a.exe", [], {"WINEDEBUG": "-all"})
    assert spec.env["WINEDEBUG"] == "+all"


def test_wine_detect_reports_missing(monkeypatch):
    monkeypatch.setenv("PATH", "")
    assert backends.get("wine").detect().available is False


def test_wine_init_spec_runs_wineboot():
    spec = backends.get("wine").init_spec(bottle(), Path("/d"))
    assert spec.argv[-2:] == ["wineboot", "--init"]


def test_native_backend_runs_host_command():
    spec = backends.get("native").build(bottle("native"), Path("/d"), "echo", ["hi"], {})
    assert spec.argv == ["echo", "hi"]


def test_unknown_backend_is_an_error():
    import pytest
    with pytest.raises(KeyError):
        backends.get("nope")
