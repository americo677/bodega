import pytest


@pytest.fixture(autouse=True)
def isolated_home(tmp_path, monkeypatch):
    """Every test gets its own Bodega home and never sees a real Wine."""
    monkeypatch.setenv("BODEGA_HOME", str(tmp_path / "home"))
    monkeypatch.delenv("BODEGA_WINE", raising=False)
    return tmp_path / "home"
