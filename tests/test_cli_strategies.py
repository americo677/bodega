from bodega.cli import main


def test_auto_strategy_follows_the_backend(capsys):
    assert main(["bottle", "create", "A", "--backend", "native"]) == 0
    assert main(["bottle", "create", "B", "--backend", "wine"]) == 0
    out = capsys.readouterr().out
    assert "strategy=none" in out and "strategy=rosetta" in out


def test_explicit_strategy_is_stored_and_listed(capsys):
    assert main(["bottle", "create", "C", "--backend", "native", "--strategy", "fex"]) == 0
    capsys.readouterr()
    assert main(["bottle", "list"]) == 0
    assert "fex" in capsys.readouterr().out


def test_unknown_strategy_is_exit_code_2(capsys):
    assert main(["bottle", "create", "x", "--strategy", "nope"]) == 2
    assert "unknown strategy" in capsys.readouterr().err


def test_dry_run_on_a_rosetta_bottle_shows_arch_prefix(capsys):
    main(["bottle", "create", "R", "--backend", "wine"])
    capsys.readouterr()
    assert main(["run", "--dry-run", "r", "a.exe"]) == 0
    assert "arch -x86_64" in capsys.readouterr().out


def test_running_a_fex_bottle_explains_that_it_is_a_skeleton(capsys):
    main(["bottle", "create", "F", "--backend", "native", "--strategy", "fex"])
    capsys.readouterr()
    assert main(["run", "--dry-run", "f", "echo"]) == 2
    assert "skeleton" in capsys.readouterr().err


def test_compat_against_a_fex_bottle_fails_clearly_not_silently(tmp_path, capsys):
    import json
    main(["bottle", "create", "A", "--backend", "native"])
    main(["bottle", "create", "F", "--backend", "native", "--strategy", "fex"])
    cases = tmp_path / "c.json"
    cases.write_text(json.dumps({"cases": [{"id": "x", "exe": "echo", "args": ["a"]}]}))
    capsys.readouterr()
    assert main(["compat", "--a", "a", "--b", "f", "--cases", str(cases)]) == 2
    assert "skeleton" in capsys.readouterr().err


def test_strategies_command_lists_all(capsys):
    assert main(["strategies"]) == 0
    out = capsys.readouterr().out
    assert "rosetta" in out and "fex" in out and "none" in out


def test_licenses_check_for_a_rosetta_bottle_shows_availability_risk(capsys):
    main(["bottle", "create", "R", "--backend", "wine"])
    capsys.readouterr()
    assert main(["licenses", "check", "--bottle", "r"]) == 0
    assert "availability risk" in capsys.readouterr().out


def test_licenses_check_for_fex_adds_fex_to_the_stack(capsys):
    assert main(["licenses", "check", "--strategy", "fex"]) == 0
    assert "fex-emu" in capsys.readouterr().out


def test_doctor_reports_strategies(capsys):
    assert main(["doctor"]) == 0
    assert "strategy: rosetta" in capsys.readouterr().out
