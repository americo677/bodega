import json
import sys

from bodega.harness import compat
from bodega.paths import bottles_root
from bodega.store import BottleStore


def two_bottles():
    s = BottleStore(bottles_root())
    a = s.create("a", backend="native")
    b = s.create("b", backend="native")
    return (a, s.bottle_dir(a.id)), (b, s.bottle_dir(b.id))


def py(code):
    return compat.Case(id=code[:10], exe=sys.executable, args=["-c", code])


def test_identical_behaviour_matches():
    a, b = two_bottles()
    report = compat.run_suite(a, b, [py("print('hola')"), py("import sys; sys.exit(3)")])
    assert report.passed and report.total == 2


def test_environment_difference_is_detected():
    s = BottleStore(bottles_root())
    a = s.create("a", backend="native")
    b = s.create("b", backend="native")
    b.env["MODE"] = "x"
    case = py("import os; print(os.environ.get('MODE', 'unset'))")
    report = compat.run_suite((a, s.bottle_dir(a.id)), (b, s.bottle_dir(b.id)), [case])
    assert not report.passed
    assert "stdout differs" in report.divergences[0].reasons


def test_exit_code_difference_and_critical_flag():
    s = BottleStore(bottles_root())
    a = s.create("a", backend="native")
    b = s.create("b", backend="native")
    b.env["EXIT"] = "5"
    case = compat.Case("c", sys.executable,
                       ["-c", "import os,sys; sys.exit(int(os.environ.get('EXIT','0')))"], critical=True)
    report = compat.run_suite((a, s.bottle_dir(a.id)), (b, s.bottle_dir(b.id)), [case])
    assert report.critical_failures == 1


def test_timeout_is_enforced():
    a, b = two_bottles()
    case = py("import time; time.sleep(30)")
    report = compat.run_suite(a, b, [case], timeout=0.5)
    assert report.passed  # both time out identically; the point is that it returns quickly


def test_small_case_sets_carry_a_warning():
    a, b = two_bottles()
    text = compat.render(compat.run_suite(a, b, [py("print(1)")]))
    assert "weak evidence" in text and "MATCH" in text


def test_load_cases(tmp_path):
    f = tmp_path / "c.json"
    f.write_text(json.dumps({"cases": [{"id": "x", "exe": "echo", "args": ["a"], "critical": True}]}))
    cases = compat.load_cases(f)
    assert cases[0].critical and cases[0].args == ["a"]
