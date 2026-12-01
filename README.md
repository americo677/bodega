# Bodega

Isolated Windows environments ("bottles") for **Apple Silicon Macs**, built so that no single
third-party engine, and no component we cannot use commercially, is hard-wired into the product.

> Status: **v0.1.0, base only.** The bottle store, backend and strategy interfaces, profile
> registry, licence policy, compatibility harness, and CLI exist and are covered by tests. The
> code has **not yet run a Windows program** on macOS. Command construction and the operating
> system-independent harness are testable on Linux; end-to-end validation requires real Wine,
> Apple Silicon hardware, and an installed translation stack. "Bodega" is a working name.

## Why

Existing Mac wrappers are mostly interfaces over third-party pieces: Wine, a graphics
translation layer, and a CPU translator. Two of those pieces belong to Apple and are
proprietary (the Rosetta CPU translator, and D3DMetal). If either changes terms or disappears,
a product built directly on it breaks. Bodega's design answer is not "write everything
ourselves" (unrealistic for one person) but:

1. **Swappable backends** behind one interface, so an engine can be replaced without touching the product.
2. **An executable licence policy** (`bodega licenses check --release`) that refuses to ship on an unverified or unclear component.
3. **A compatibility harness** that runs the same cases on two backends and reports divergences, which is how a replacement engine is proven equivalent.

## Branches

| Branch | Purpose |
|---|---|
| `main` | Base: everything above, profile `generic`, and the execution-strategy layer (Rosetta baseline, FEX skeleton) |
| `strategy/fex` | Experimental: FEX validation plan, fixtures, and cases. It does not yet implement FEX launch and should merge into `main` only after real integration passes the Rosetta baseline |
| `profile/games` | Gaming profile and its roadmap (graphics stack, controllers, compatibility cases) |
| `profile/productivity` | General-purpose programs: office suites, software development tools, utilities |

Profiles and strategies are independent axes: a bottle picks a profile *and* a strategy at
creation (`--profile`, `--strategy`). Each profile branch only **adds** files
(`profiles/<name>.py`, docs, tests), so they merge without conflicts.

## Execution strategies

How a Windows program's x86 code reaches an Apple Silicon CPU. See `docs/STRATEGIES.md`.

| Strategy | What it is | State |
|---|---|---|
| `rosetta` | x86-64 Wine under Apple's Rosetta 2 | Baseline. Command construction is tested; end-to-end macOS execution has not been completed |
| `fex` | Native ARM64 Wine plus the FEX emulator | **Skeleton**: detects, refuses to run. Work happens on `strategy/fex` |
| `none` | No translation | Tests/CI and the `native` backend |

## Quick start

```sh
python3 -m venv .venv && . .venv/bin/activate
pip install -e '.[dev]'
pytest
bodega doctor
bodega bottle create "Demo" --backend native
bodega run --dry-run demo echo hello
bodega strategies                # which execution strategies this machine can use
bodega licenses check            # dev: warnings allowed
bodega licenses check --release  # strict: fails today, on purpose
```

The runtime has **no third-party Python dependencies** (standard library only).

## What `licenses check --release` says today

It fails. Every entry in `src/bodega/licenses.py` is marked `verified=False` because the
licence data was written from general knowledge, not read from upstream. That is the point of
the gate: a release is blocked until a human reads each licence and records it.

## Licence of this repository

Not chosen yet; see `NOTICE.md`. Until a licence is added, all rights are reserved.

See `docs/ARCHITECTURE.md` and `docs/ROADMAP.md`.
