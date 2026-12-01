import json

from bodega.cli import main


def test_bottle_lifecycle(capsys):
    assert main(["bottle", "create", "Demo", "--backend", "native"]) == 0
    assert main(["bottle", "list"]) == 0
    assert "demo" in capsys.readouterr().out
    capsys.readouterr()
    assert main(["bottle", "show", "demo"]) == 0
    shown = json.loads(capsys.readouterr().out)
    assert shown["id"] == "demo" and shown["backend"] == "native"
    assert main(["bottle", "delete", "demo"]) == 0
    assert main(["bottle", "show", "demo"]) == 2


def test_run_dry_run_prints_command(capsys):
    main(["bottle", "create", "Demo", "--backend", "native"])
    capsys.readouterr()
    assert main(["run", "--dry-run", "demo", "echo", "hi"]) == 0
    assert "echo hi" in capsys.readouterr().out


def test_run_passes_flags_after_exe_to_the_program(capsys):
    main(["bottle", "create", "Demo", "--backend", "native"])
    capsys.readouterr()
    assert main(["run", "--dry-run", "demo", "prog", "--dry-run", "-v"]) == 0
    assert "prog --dry-run -v" in capsys.readouterr().out


def test_unknown_bottle_is_exit_code_2(capsys):
    assert main(["bottle", "show", "ghost"]) == 2
    assert "no such bottle" in capsys.readouterr().err


def test_unknown_profile_is_exit_code_2(capsys):
    assert main(["bottle", "create", "x", "--profile", "nope"]) == 2


def test_licenses_check_dev_passes_and_release_fails(capsys):
    assert main(["licenses", "check"]) == 0
    assert main(["licenses", "check", "--release"]) == 1
    assert "FAIL" in capsys.readouterr().out


def test_doctor_and_backends_run(capsys):
    assert main(["doctor"]) == 0
    assert main(["backends"]) == 0
    assert "native" in capsys.readouterr().out


def test_profile_list_includes_generic(capsys):
    assert main(["profile", "list"]) == 0
    assert "generic" in capsys.readouterr().out
