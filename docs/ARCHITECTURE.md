# Architecture

```text
CLI
 |
 +-- bottle/store operations
 +-- profile and backend selection
 +-- licence stack assembly
 +-- compatibility harness
 |
 launch.build_launch / build_init
 profile -> backend.build -> strategy.wrap
             |                  |
     Backend contract     Strategy contract
             |                  |
       wine / native      none / rosetta / fex
             |
         LaunchSpec
             |
           runner
```

## Layers

Ordered from data model and domain contracts down to process execution:

- **model.py**: `Bottle` (persisted manifest) and `LaunchSpec` (argv, env, cwd). Pure data structures; no I/O.
- **store.py**: Manages one directory per bottle (`bottle.json` plus `prefix/`). Deletion refuses paths outside the configured bottles root.
- **profiles/**: Workload defaults (environment variables, settings, and component declarations). `main` ships `generic`; specialised profile modules register explicitly through `profiles/__init__.py` with `register()`.
- **backends/**: Execution engines (`wine`, `native`). `Backend.detect()` reports local availability. `Backend.build()` is pure: it returns a `LaunchSpec` without starting processes.
- **strategies/**: Controls how guest x86 code reaches the host CPU (`none`, `rosetta`, `fex`). A strategy declares its expected Wine architecture and third-party components. `none` passes through, `rosetta` prepends `arch -x86_64`, and `fex` currently raises `StrategyUnavailable`. See [STRATEGIES.md](STRATEGIES.md).
- **launch.py**: Pure composition layer. It loads the profile, calls `backend.build()`, and calls `strategy.wrap()` to produce one `LaunchSpec`.
- **licenses.py**: Stores component metadata (licence, commercial-use status, availability risk, and verification status). The CLI assembles profile, backend, and strategy components and passes that list to `check(release=True)`. Release mode fails on unverified or unclear components.
- **harness/compat.py**: Runs identical test cases across two bottles with a deterministic environment and a hard timeout, then compares timeout status, exit code, and normalised stdout.
- **runner.py**: The only module that launches user programs (Wine and guest executables). strategies/rosetta.py also runs one short probe (arch -x86_64 /usr/bin/true) in detect() to check whether Rosetta responds.

## The major implementation dependencies

| Piece | Who owns it | Today |
|---|---|---|
| Windows API layer | Wine | `wine` backend; licence and upstream support must still be verified before release |
| Graphics translation | DXVK, vkd3d, MoltenVK, or D3DMetal | Profile-specific work belongs on the gaming branch; no production graphics route is claimed here |
| x86 to ARM translation | Rosetta 2 (Apple, availability risk) | `rosetta` strategy is the baseline; `fex` (ARM64 Wine + external CPU emulator module) is **a skeleton: the main open problem**. Native ARM64 Wine on macOS may require macOS 27 (unverified, see note) |

> **Unverified constraint:** A single secondary source reports that native Apple Silicon builds of
> Wine (11.23) require macOS 27, and that x86 programs then still need a CPU emulator. This has
> not been confirmed against Wine's release notes or a real build. If it holds, validating the
> `fex` strategy needs a Mac running macOS 27 with Rosetta 2 not installed, separate from the
> Sequoia machine used for the `rosetta` baseline. The baseline should then also be recorded on
> macOS 27, where Rosetta is still reported as available, so the comparison does not mix two
> operating system versions. Recheck before relying on it.

## Extending

1. **New backend:** Subclass `Backend`, register it in `backends/__init__.py`, and declare its third-party components. Validate behaviour against an incumbent backend via `harness/compat.py`.
2. **New profile:** Add `profiles/<name>.py` and register it in `profiles/__init__.py` without modifying core engine or strategy modules.

## Contribution and licensing

Architecture and data contracts are kept suitable for reproducible testing and independent review.
Licence terms for this repository and for any third-party use of its contents are not yet
decided; see [NOTICE.md](../NOTICE.md).

## Limits, stated plainly

- No Windows program has been executed by this codebase yet; Wine command lines are constructed and unit-tested, not run on macOS.
- The compatibility harness compares observable functional behaviour (exit code, timeout, normalized stdout) and does not yet measure runtime performance, graphics output, or audio. As a consequence, the performance condition for merging `strategy/fex` (thresholds fixed before measurement, see [STRATEGIES.md](STRATEGIES.md)) cannot be evaluated yet. Wall-clock timing instrumentation is planned in Phase A of the [ROADMAP](ROADMAP.md) and must exist before those thresholds are set.
- Licence entries remain `verified=False` by design until manually audited against upstream licence texts.