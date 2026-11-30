"""Command-line interface."""

from __future__ import annotations

import argparse
import json
import shlex
import sys
from pathlib import Path

from bodega import __version__, backends, doctor, licenses, profiles, strategies
from bodega.harness import compat
from bodega.launch import build_init, build_launch
from bodega.paths import bottles_root
from bodega.runner import run_interactive
from bodega.store import BottleStore, StoreError
from bodega.strategies import StrategyUnavailable


def _store() -> BottleStore:
    return BottleStore(bottles_root())


def _resolve_strategy(name: str, backend_name: str) -> str:
    return strategies.default_for_backend(backend_name) if name == "auto" else name


def _stack(profile_name: str, backend_name: str, strategy_name: str) -> list[licenses.Component]:
    profile = profiles.get(profile_name)
    comps = {c.name: c for c in licenses.resolve(list(profile.components))}
    for c in backends.get(backend_name).components():
        comps.setdefault(c.name, c)
    for c in strategies.get(strategy_name).components():
        comps.setdefault(c.name, c)
    return list(comps.values())


def cmd_bottle_create(args) -> int:
    profiles.get(args.profile)
    backends.get(args.backend)
    strategy = _resolve_strategy(args.strategy, args.backend)
    strategies.get(strategy)
    store = _store()
    bottle = store.create(args.name, profile=args.profile, backend=args.backend, strategy=strategy)
    print(f"created bottle {bottle.id} (profile={bottle.profile}, backend={bottle.backend}, "
          f"strategy={bottle.strategy})")
    if args.init:
        spec = build_init(bottle, store.bottle_dir(bottle.id))
        if spec is None:
            print("backend needs no initialisation")
        else:
            return run_interactive(spec)
    return 0


def cmd_bottle_list(args) -> int:
    for b in _store().list():
        print(f"{b.id}\t{b.profile}\t{b.backend}\t{b.strategy}\t{b.name}")
    return 0


def cmd_bottle_show(args) -> int:
    print(json.dumps(_store().get(args.id).to_dict(), indent=2))
    return 0


def cmd_bottle_delete(args) -> int:
    _store().delete(args.id)
    print(f"deleted {args.id}")
    return 0


def cmd_run(args) -> int:
    store = _store()
    bottle = store.get(args.id)
    spec = build_launch(bottle, store.bottle_dir(bottle.id), args.exe, list(args.args))
    if args.dry_run:
        env = " ".join(f"{k}={shlex.quote(v)}" for k, v in sorted(spec.env.items()))
        print(f"{env} {shlex.join(spec.argv)}".strip())
        return 0
    return run_interactive(spec)


def cmd_profile(args) -> int:
    if args.action == "list":
        for n in profiles.names():
            print(f"{n}\t{profiles.get(n).description}")
        return 0
    p = profiles.get(args.name)
    print(json.dumps({"name": p.name, "description": p.description,
                      "components": list(p.components), "env": p.env,
                      "settings": p.settings}, indent=2))
    return 0


def cmd_backend(args) -> int:
    for n in backends.names():
        det = backends.get(n).detect()
        print(f"{n}\t{'available' if det.available else 'missing'}\t{det.detail}")
    return 0


def cmd_strategies(args) -> int:
    for n in strategies.names():
        s = strategies.get(n)
        det = s.detect()
        print(f"{n}\t{'available' if det.available else 'unavailable'}\twine={s.wine_arch}\t{det.detail}")
    return 0


def cmd_licenses(args) -> int:
    if args.bottle:
        b = _store().get(args.bottle)
        profile_name, backend_name, strategy_name = b.profile, b.backend, b.strategy
    else:
        profile_name, backend_name = args.profile, args.backend
        strategy_name = _resolve_strategy(args.strategy, backend_name)
    findings = licenses.check(_stack(profile_name, backend_name, strategy_name),
                              release=args.release)
    for f in findings:
        print(f"{f.level:5} {f.component}: {f.message}")
    ok = licenses.passed(findings)
    print(f"RESULT ({'release' if args.release else 'dev'}): {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


def cmd_compat(args) -> int:
    store = _store()
    a, b = store.get(args.a), store.get(args.b)
    cases = compat.load_cases(Path(args.cases))
    report = compat.run_suite((a, store.bottle_dir(a.id)), (b, store.bottle_dir(b.id)),
                              cases, timeout=args.timeout)
    print(compat.render(report))
    return 0 if report.passed else 1


def cmd_doctor(args) -> int:
    checks = doctor.run_checks()
    print(doctor.render(checks))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="bodega", description=__doc__)
    p.add_argument("--version", action="version", version=f"bodega {__version__}")
    sub = p.add_subparsers(dest="command", required=True)

    bottle = sub.add_parser("bottle", help="manage bottles")
    bsub = bottle.add_subparsers(dest="action", required=True)
    c = bsub.add_parser("create")
    c.add_argument("name")
    c.add_argument("--profile", default="generic")
    c.add_argument("--backend", default="wine")
    c.add_argument("--strategy", default="auto",
                   help="execution strategy (default: auto = 'none' for the native backend, "
                        "'rosetta' otherwise)")
    c.add_argument("--init", action="store_true", help="run the backend's one-time init")
    c.set_defaults(func=cmd_bottle_create)
    bsub.add_parser("list").set_defaults(func=cmd_bottle_list)
    s = bsub.add_parser("show")
    s.add_argument("id")
    s.set_defaults(func=cmd_bottle_show)
    d = bsub.add_parser("delete")
    d.add_argument("id")
    d.set_defaults(func=cmd_bottle_delete)

    r = sub.add_parser(
        "run", help="run a program inside a bottle",
        description="Options such as --dry-run must come BEFORE the bottle id: everything "
                    "after the executable is passed to the program itself.")
    r.add_argument("id")
    r.add_argument("exe")
    r.add_argument("args", nargs=argparse.REMAINDER)
    r.add_argument("--dry-run", action="store_true", help="print the command, do not run it")
    r.set_defaults(func=cmd_run)

    pr = sub.add_parser("profile", help="inspect profiles")
    pr.add_argument("action", choices=["list", "show"])
    pr.add_argument("name", nargs="?", default="generic")
    pr.set_defaults(func=cmd_profile)

    sub.add_parser("backends", help="list backends").set_defaults(func=cmd_backend)
    sub.add_parser("strategies", help="list execution strategies").set_defaults(func=cmd_strategies)

    lic = sub.add_parser("licenses", help="check the licence policy of a stack")
    lic.add_argument("action", choices=["check"])
    lic.add_argument("--bottle")
    lic.add_argument("--profile", default="generic")
    lic.add_argument("--backend", default="wine")
    lic.add_argument("--strategy", default="auto")
    lic.add_argument("--release", action="store_true", help="strict: unverified/unclear = error")
    lic.set_defaults(func=cmd_licenses)

    cp = sub.add_parser("compat", help="compare two bottles on a set of cases")
    cp.add_argument("--a", required=True)
    cp.add_argument("--b", required=True)
    cp.add_argument("--cases", required=True)
    cp.add_argument("--timeout", type=float, default=30.0)
    cp.set_defaults(func=cmd_compat)

    sub.add_parser("doctor", help="check this machine").set_defaults(func=cmd_doctor)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except (StoreError, KeyError, StrategyUnavailable) as exc:
        print(f"error: {exc.args[0] if exc.args else exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
