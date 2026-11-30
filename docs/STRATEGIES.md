# Execution strategies

## The problem

Windows programs are mostly x86. Apple Silicon Macs are ARM64. Something has to translate, and
the something that today's wrappers rely on has an end date.

## What the sources say (read in November 2026)

- **Apple (via MacRumors, June 2026):** Rosetta is available as a general-purpose tool through
  macOS 27. After that, only a subset remains, for older unmaintained games that depend on Intel
  frameworks. Apple has not said whether Wine-wrapped Windows programs fall in that subset.
- **CodeWeavers (blog, June 2026):** expects macOS 28 to drop Rosetta in late 2027, and is
  building an ARM64-native CrossOver that uses the FEX emulator for x86/x64. A third-party guide
  says an ARM64 preview exists since 31 July 2026, with performance versus Rosetta still unknown.
- **Wine 11.23 (third-party article):** runs natively on Apple Silicon macOS, requires macOS 27;
  x86 programs still need an emulator (FEX).
- **FEX upstream:** Linux ARM64 only. Its maintainer said in November 2023 that there were no
  plans to support macOS. A community fork (Zagrios/FEX) ports FEXCore to macOS arm64 but serves
  Linux system calls for Linux guests and does not mention Windows (PE) mode.
- **CodeWeavers' published CrossOver source page** lists Wine and about 29 other components and
  does not mention FEX. FEX is MIT-licensed, which does not oblige publishing modifications, so
  whether CodeWeavers' macOS FEX work is public is unknown.

## Strategies in this repository

| | `rosetta` | `fex` |
|---|---|---|
| Wine build it needs | x86-64, run as a whole under Rosetta | native ARM64, loading an x86 emulator for guest code |
| Third-party pieces | Rosetta 2 (Apple, proprietary) | FEX (MIT) plus work to run it on macOS |
| State here | Baseline; command construction tested, never run on a Mac | Skeleton: detects, refuses to wrap |
| Future | Ends with macOS 28 per CodeWeavers | Intended replacement |

`rosetta` wraps the backend's command with `arch -x86_64`. That this reaches Rosetta is from
general knowledge and has not been verified on a Mac.

## Branch policy

- `main`: the strategy interface, the Rosetta baseline, the FEX skeleton. Stable.
- `strategy/fex`: the experimental integration. It is **not** merged until the harness reports
  MATCH against the Rosetta baseline on the agreed cases, with performance thresholds fixed
  **before** measuring.
- Profiles are separate branches and independent of strategies. When Rosetta is retired, the
  `rosetta` strategy is deleted from `main`; nothing else changes.

## Exit criterion for "Rosetta is no longer a dependency"

A 64-bit program and a 32-bit program start and pass the harness cases, with the same observable
behaviour as the Rosetta baseline, on a Mac where Rosetta is not installed. "FEX compiles" does
not count.
