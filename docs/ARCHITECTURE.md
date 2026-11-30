# Architecture

```
            CLI (bodega)
                |
   +------------+-------------+---------------+
   |            |             |               |
 store      profiles     licenses        harness/compat
 (bottles)  (defaults)   (policy)        (A vs B behaviour)
   |            |             |               |
   +------------+------+------+---------------+
                       |
                  launch.build_launch
        profile env -> backend.build -> strategy.wrap
                       |                    |
                backends.base.Backend   strategies.base.Strategy
              +--------+---------+     +-----+------+------+
            wine              native  none  rosetta  fex(skeleton)
```

## Layers

- **model.py**: `Bottle` (persisted manifest) and `LaunchSpec` (argv, env, cwd). No I/O.
- **store.py**: one directory per bottle: `bottle.json` plus `prefix/`. Deletion refuses paths outside the bottles root.
- **backends/**: `Backend.build()` is *pure*: it returns a `LaunchSpec` and never executes. That makes every command line unit-testable on any OS. `detect()` reports whether the engine is usable.
- **strategies/**: *how x86 code reaches an ARM64 CPU*. A strategy declares the Wine architecture it expects (`x86_64` for Rosetta, `arm64` for FEX), its third-party components (fed to the licence gate), whether it is usable here, and `wrap()`, which turns the backend's command into the command to actually run. It is more than a "translator" because the two routes differ in which Wine build they need. See `docs/STRATEGIES.md`.
- **launch.py**: composes profile + backend + strategy into one `LaunchSpec`. Pure.
- **profiles/**: workload defaults (environment, settings, component list). The base ships `generic`; `games` and `productivity` are separate modules added by their branches and auto-registered.
- **licenses.py**: components with licence, commercial-use status, availability risk and a `verified` flag. `check(release=True)` turns unverified/unclear into errors.
- **harness/compat.py**: runs the same cases in two bottles with a pinned environment and a hard timeout (process group is killed), then diffs exit code, timeout and normalised stdout.
- **runner.py**: the only place that starts processes.

## The three things that can break the product

| Piece | Who owns it | Today |
|---|---|---|
| Windows API layer | Wine (LGPL) | `wine` backend |
| Graphics translation | DXVK/vkd3d/MoltenVK (open) or D3DMetal (Apple, terms unclear) | open stack in `games` profile; D3DMetal excluded |
| x86 to ARM translation | Rosetta 2 (Apple, availability risk) | `rosetta` strategy is the baseline; `fex` is the intended replacement and is **a skeleton: the main open problem** |

## Extending

A new engine = a new `Backend` subclass registered in `backends/__init__.py`, with its
components declared so the licence gate sees them. The harness then compares it against the
incumbent on the same cases.

## Limits, stated plainly

- No Windows program has been run by this code. Wine command lines are built and tested, not executed.
- The harness compares observable behaviour (exit code, stdout) for the cases given; it does not measure performance, graphics output or audio.
- Licence data is unverified by design until a human verifies it.
