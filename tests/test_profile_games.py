from bodega import licenses, profiles
from bodega.cli import main
from bodega.profiles import games


def test_games_profile_is_registered_and_discoverable(capsys):
    assert "games" in profiles.names()
    assert main(["profile", "list"]) == 0
    assert "games" in capsys.readouterr().out


def test_default_stack_excludes_apple_proprietary_graphics():
    p = profiles.get("games")
    assert "d3dmetal" not in p.components
    assert "d3dmetal" in games.EXPERIMENTAL_COMPONENTS


def test_default_stack_components_are_all_known_to_the_licence_gate():
    comps = licenses.resolve(list(profiles.get("games").components))
    assert {c.name for c in comps} == {"wine", "dxvk", "vkd3d", "moltenvk"}


def test_games_stack_has_no_unclear_commercial_terms():
    findings = licenses.check(licenses.resolve(list(profiles.get("games").components)))
    assert not any("unclear" in f.message for f in findings)


def test_release_gate_still_blocks_until_licences_are_verified():
    findings = licenses.check(licenses.resolve(list(profiles.get("games").components)), release=True)
    assert not licenses.passed(findings)


def test_bottle_with_games_profile_gets_its_licence_report(capsys):
    assert main(["bottle", "create", "Juegos", "--profile", "games", "--backend", "native"]) == 0
    capsys.readouterr()
    assert main(["licenses", "check", "--bottle", "juegos"]) == 0
    out = capsys.readouterr().out
    assert "dxvk" in out and "moltenvk" in out
