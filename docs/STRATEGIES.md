# Execution strategies

## The problem

Windows programs are mostly x86, while Apple Silicon Macs are ARM64. A translation layer is
required between guest x86 instructions and the host CPU. Bodega currently uses Apple's Rosetta
2 as a tested command-construction baseline, while the project investigates whether that
dependency can be replaced.

Bodega isolates how guest x86 code reaches an ARM64 CPU behind a `Strategy` interface so that
replacing the translation layer does not require rewriting the product layer, profiles, or
bottles.

## Strategies in this repository

| | `none` | `rosetta` | `fex` |
|---|---|---|---|
| **Purpose** | Direct execution without translation | x86-64 process-level translation | Guest x86/x64 emulation inside ARM64 Wine |
| **Wine build expected** | Host-native (or `native` backend) | x86-64 Wine binary | Native ARM64 Wine binary (new WoW64) |
| **How `wrap()` operates** | Pass-through | Prepends `arch -x86_64` | Raises `StrategyUnavailable`; no launch is currently implemented |
| **Third-party pieces** | None | Rosetta 2 (Apple, proprietary) | FEX (MIT) + macOS ARM64 Wine integration |
| **Current state** | Active for `pytest`, CI, and `native` | Baseline; command construction tested, with no completed macOS Wine run | Skeleton; detects environment but refuses to wrap |
| **Long-term outlook** | Permanent for testing and native executables | Transitional while the Rosetta dependency is removed | Candidate replacement only after real integration and validation |

> **Architectural distinction:** `rosetta` is a launch wrapper for an x86-64 Wine process.
> The intended FEX route is native ARM64 Wine with guest CPU emulation, but the exact macOS
> integration mechanism is not implemented or verified in this repository.

## Branch policy

- **`main`**: Defines the `Strategy` contract, the `none` strategy, the `rosetta` baseline,
  and the `fex` skeleton. Kept stable and testable on Linux and macOS without Wine installed.
- **`strategy/fex`**: Experimental branch for FEX validation plans, fixtures, and tests.
  Its current branch work does not implement FEX launch. It should merge into `main` only when:
  1. A real native ARM64 Wine/FEX integration can be launched and inspected.
  2. The compatibility harness reports `MATCH` against the `rosetta` baseline on all agreed
     functional cases (exit code, timeout behavior, normalized stdout).
  3. External benchmark runs meet performance thresholds fixed before measurement.
- **Profile branches (`profile/*`)**: Independent of execution strategies. When Rosetta is
  retired, removing `rosetta` from `main` requires no changes to profiles or bottle manifests.

## Exit criterion for "Rosetta is no longer a dependency"

A 64-bit Windows program and a 32-bit Windows program (via WoW64) start and pass all
compatibility harness cases with the same observable behavior as the `rosetta` baseline on an
Apple Silicon Mac where Rosetta 2 is not installed.

"FEX compiles" or "dry-run builds a command" does not satisfy this criterion.

## Research status

The following items are planning context, not verified compatibility claims:

- **Rosetta lifecycle:** Public reporting has suggested a narrowing or retirement window.
  Apple and project maintainers must verify exactly which Wine-wrapped workloads remain eligible
  before this is used as a release constraint.
- **Native ARM64 Wine:** Current release support and macOS packaging must be established from
  upstream release notes and a real build before Bodega claims native support.
- **FEX integration:** The upstream project and any macOS forks must be reviewed for supported
  Windows guest execution, WoW64 behavior, build provenance, licence, and maintenance.
- **External commercial references:** A commercial ARM64 Wine implementation may inform
  behaviour or testing, but it does not prove that Bodega's implementation is compatible or
  that its source or binaries may be reused.

Before merging any replacement strategy, record upstream versions, source URLs, licence review,
hardware and macOS versions, build procedure, test cases, benchmark method, and divergences.