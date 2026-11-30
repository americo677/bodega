import re
from pathlib import Path

from bodega.harness import compat

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / "fixtures"
CASES = FIXTURES / "fex-validation.cases.json"


def test_cases_file_loads_with_critical_cases():
    cases = compat.load_cases(CASES)
    assert len(cases) == 5
    assert any(c.critical for c in cases)


def test_every_case_executable_has_a_source_and_a_build_line():
    build = (FIXTURES / "build.sh").read_text()
    sources = {"hello64": "hello.c", "hello32": "hello.c", "avx64": "avx.c"}
    for case in compat.load_cases(CASES):
        exe = Path(case.exe)
        assert exe.parent == Path("fixtures/build"), case.exe
        stem = exe.stem
        assert stem in sources, f"unknown fixture {stem}"
        assert (FIXTURES / sources[stem]).is_file()
        assert f"build/{exe.name}" in build


def test_case_ids_are_unique():
    ids = [c.id for c in compat.load_cases(CASES)]
    assert len(ids) == len(set(ids))


def test_built_binaries_are_not_committed():
    ignore = (ROOT / ".gitignore").read_text()
    assert re.search(r"^fixtures/build/$", ignore, re.MULTILINE)
    assert not (FIXTURES / "build").exists() or not list((FIXTURES / "build").glob("*.exe"))


def test_the_plan_states_the_exit_criterion_and_the_gate():
    text = (ROOT / "docs" / "FEX.md").read_text()
    assert "Rosetta is not installed" in text and "Merge gate" in text
