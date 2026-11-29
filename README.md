# Bodega

Isolated Windows environments ("bottles") for **Apple Silicon Macs**, built so that no single
third-party engine, and no component we cannot use commercially, is hard-wired into the product.

> Status: **v0.1.0, base only.** The product layer (bottles, backends, profiles, licence policy,
> compatibility harness, CLI) exists and is tested. It has **not** yet run a Windows program:
> that needs a real Wine on a real Mac, and the test suite was only run on Linux.
> "Bodega" is a working name.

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
| `main` | Base: everything above, profile `generic` only |
| `profile/games` | Gaming profile and its roadmap (graphics stack, controllers, compatibility cases) |
| `profile/productivity` | General-purpose programs: office suites, software development tools, utilities |

Each profile branch only **adds** files (`profiles/<name>.py`, docs, tests), so they merge without conflicts.

## Quick start

```sh
python3 -m venv .venv && . .venv/bin/activate
pip install -e '.[dev]'
pytest
bodega doctor
bodega bottle create "Demo" --backend native
bodega run --dry-run demo echo hello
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
