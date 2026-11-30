# Roadmap (base)

Order is set by the **Rosetta sunset**, not by technical difficulty: remove the dependency that
has an end date first, then reprioritise toward a stack that is as native as possible.

Reference dates (see `docs/STRATEGIES.md` for sources): Rosetta is general-purpose through
macOS 27; CodeWeavers expects macOS 28 to drop it in late 2027.

## Phase A: leave Rosetta behind

1. **Baseline on a real Mac.** Run one Windows console program through the `wine` backend with the `rosetta` strategy on Apple Silicon; record it as the first compatibility case, with measured start-up time and a CPU-bound timing. Until this passes, nothing here is validated end to end.
2. **Verify licences.** Read each upstream licence; fill `verified`, `verified_on`, `verified_by` in `licenses.py`; make `licenses check --release` pass for the stack in use.
3. **First route without Rosetta** (work on `strategy/fex`): try CodeWeavers' ARM64 preview as a reference, and explore how to connect native ARM64 Wine to an x86 emulator on macOS. Exit criterion: the harness reports MATCH against the Rosetta baseline on a Mac **with Rosetta not installed**.
4. **Cases that break emulators:** 32-bit and 64-bit programs, AVX use, a simple GUI program.

## Phase B: reprioritise toward native (after Phase A)

Candidate order by complexity (an estimate, to be revisited with data):

1. Auxiliary libraries (fonts, audio, networking) toward macOS frameworks.
2. Direct3D 9-11 straight to Metal (DXMT is the open reference), replacing the two-layer DXVK + MoltenVK path.
3. Direct3D 12.
4. The CPU translator itself.
5. The Windows API layer (Wine): not realistic to replace; the goal is to own a maintained fork.

## Always

- Bottle lifecycle: backup/restore, per-bottle pinning, dependency recipes, clean uninstall.
- A growing compatibility suite per profile, run on every backend or strategy change.
- A Swift/SwiftUI front end over the same core, once the CLI/JSON contract is stable.

Profile-specific roadmaps live on their branches.
