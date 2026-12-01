# Roadmap (base)

The roadmap is ordered by evidence and risk: first prove the operating core, then prove Rosetta
execution on real hardware, then replace Rosetta with a verified native or emulator route.
Reference to an external roadmap or sunset date must not be treated as a shipping claim.

The strategy document records the research basis for Apple Silicon and Rosetta lifecycle claims.
Those claims should be rechecked before a release milestone.

## Phase A: leave Rosetta behind

0. **Deterministic core and harness readiness (`main`, OS-independent).** Stabilise the CLI/JSON
   contract and deterministic compatibility fixtures. Verify A-vs-B comparison logic, timeout
   handling, and licence gates under `pytest` before macOS hardware runs.
1. **Baseline on a real Apple Silicon Mac.** Run a Windows console program through the `wine`
   backend with the `rosetta` strategy on macOS; record it as the first end-to-end compatibility
   case, adding basic wall-clock timing instrumentation (start-up and CPU-bound duration)
   alongside the functional `MATCH` check.
2. **Verify licences.** Audit each upstream licence text; populate `verified`, `verified_on`,
   and `verified_by` in `src/bodega/licenses.py`; make `bodega licenses check --release` pass
   for the active stack.
3. **First verified route without Rosetta (`strategy/fex`).** Prove a native ARM64 Wine
   integration with an available, supportable x86 emulator. CrossOver may serve only as an
   external behavioural reference. Exit criterion: the harness reports `MATCH` against the
   `rosetta` baseline on an Apple Silicon Mac **with Rosetta 2 not installed**.
4. **Cases that break emulators:** Expand the compatibility suite to cover 32-bit and 64-bit
   binaries, AVX instruction usage where the selected Wine and emulator support it, and a minimal
   GUI program.

## Phase B: reprioritise toward native (after Phase A)

Candidate order by complexity (an estimate, to be revisited with benchmark data):

1. Auxiliary libraries (fonts, audio, networking) routed toward native macOS frameworks.
2. Direct3D 9–11 straight to Metal (e.g., DXMT as an open reference), replacing the two-layer
   DXVK + MoltenVK translation path.
3. Direct3D 12 to Metal translation.
4. Self-maintained, auditable build or fork of the x86 CPU emulator module for macOS/WoW64 (avoiding
   opaque third-party binaries without building an emulator from scratch).
5. The Windows API layer (Wine): not realistic to replace; the goal is a clean, maintained fork
   with minimal patches.

## Always

- **Bottle lifecycle:** backup/restore, per-bottle engine pinning, dependency recipes, and clean
  uninstall.
- **Regression harness:** a growing compatibility suite per profile, executed on every backend or
  strategy change.
- **Front-end readiness:** keep the CLI/JSON contract stable so a native Swift/SwiftUI front end
  can sit cleanly over the same Python core.
- **Sponsored evidence:** collect, label, and publish benchmark or compatibility evidence only
  under a written agreement covering data rights, attribution, confidentiality, and redistribution.

Profile-specific roadmaps live on their respective branches (`profile/games`, `profile/productivity`).

## Sponsored engineering and model training

Sponsor-funded work is an engineering and validation track, not a grant of implied rights.
It may include compatibility engineering, test-case construction, benchmark collection,
documentation, and review. If sponsor data or project artefacts are used for model training:

1. define the exact permitted inputs and exclusions in a signed agreement;
2. require attribution and licence metadata for included source and data;
3. document model purpose, evaluation method, and known limitations;
4. keep sensitive credentials, private customer data, and unpublished third-party material out;
5. make release and commercial-use decisions independently of the technical implementation.

No sponsor commitment should be described as a licence, ownership transfer, or model-training
grant unless the governing agreement explicitly states it.