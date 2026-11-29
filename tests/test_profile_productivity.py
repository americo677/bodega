from bodega import licenses, profiles
from bodega.cli import main
from bodega.profiles import productivity


def test_productivity_profile_is_registered(capsys):
    assert "productivity" in profiles.names()
    assert main(["profile", "show", "productivity"]) == 0
    assert "managed" in capsys.readouterr().out


def test_stack_has_no_graphics_translation_by_default():
    p = profiles.get("productivity")
    assert p.components == ("wine",)
    for gfx in ("dxvk", "vkd3d", "moltenvk", "d3dmetal"):
        assert gfx not in p.components


def test_categories_cover_the_three_target_areas():
    assert set(productivity.CATEGORIES) == {"office", "development", "utilities"}


def test_folder_mapping_only_exposes_user_document_folders():
    mapping = profiles.get("productivity").settings["folder_mapping"]
    assert set(mapping) == {"Documents", "Downloads"}
    assert all(v.startswith("~/") for v in mapping.values())


def test_licence_report_for_productivity_bottle(capsys):
    assert main(["bottle", "create", "Oficina", "--profile", "productivity", "--backend", "native"]) == 0
    capsys.readouterr()
    assert main(["licenses", "check", "--bottle", "oficina"]) == 0
    assert "wine" in capsys.readouterr().out


def test_release_gate_blocks_until_wine_licence_is_verified():
    f = licenses.check(licenses.resolve(list(profiles.get("productivity").components)), release=True)
    assert not licenses.passed(f)
