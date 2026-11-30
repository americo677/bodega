# FEX integration (branch `strategy/fex`)

Goal: a route that runs x86 Windows programs on Apple Silicon **without Rosetta**, proven
equivalent to the Rosetta baseline by the compatibility harness. This document is the plan and
the evidence log. Nothing here has been run on a Mac yet.

## Evidence so far (read November 2026)

Verified from primary or near-primary pages:

- FEX upstream is Linux ARM64 only; its maintainer said in Nov 2023: "We still don't have plans
  to support MacOS." (FEX-Emu/FEX discussion 3267.) A June 2024 comment says AVX emulation on
  128-bit registers is in progress and "will work even on Apple M1 (with ASIMD)"; whether that
  shipped, or covers macOS, is not stated.
- Community fork Zagrios/FEX: "FEX-Emu with a Darwin port, for Voile's Linux engine." Ports
  FEXCore only (guest memory window, JIT pages following Apple's W^X rules, signal handling,
  self-modifying-code tracking). Serves **Linux** system calls; no mention of Windows (PE)
  mode. 1 star, 0 forks when read.
- Hangover (AndreRH/hangover, LGPL-2.1): the reference for how Wine and an emulator are
  assembled to run x86 Windows programs on ARM64. Linux only; its author said they would invest
  less time.
- CodeWeavers' published CrossOver source page does not mention FEX.

Unverified, from third parties or commenters (treat as leads, not facts):

- A guide says CodeWeavers' ARM64 CrossOver preview has existed since 31 July 2026, with
  performance versus Rosetta unknown.
- A September 2026 commenter on one M1 Pro running macOS 27.0 reports that native ARM64
  processes cannot get 4 KiB pages, that SVE instructions raised SIGILL, and that Rosetta's CPUID
  reports AVX/AVX2 absent although they run. Self-reported, undocumented behaviour.
- Wine 11.23 runs natively on Apple Silicon macOS and requires macOS 27 (one article).

## Candidate routes

| Route | What it tests | Cost | Gives you |
|---|---|---|---|
| A. CrossOver ARM64 preview as a **reference** | Whether the approach works at all on your Mac | Low (a download; availability and terms to be checked on CodeWeavers' site) | Behaviour and timings to compare against, without building anything |
| B. Build the Zagrios fork's FEXCore and run a Linux x86-64 program | That an x86 JIT with W^X works on your machine | Medium | Evidence about JIT feasibility only; **does not run Windows programs** |
| C. Native ARM64 Wine plus an x86 emulator, in the Hangover style | The real integration | High; the open problem | The route this branch exists to build |

Do A first: it tells you whether C is worth months before you spend them.

## Validation plan (all steps untested)

Prerequisites to record first: macOS version, chip, whether Rosetta is installed, and where each
Wine build came from. Native ARM64 Wine requires macOS 27 according to one article.

1. **Environment:** `sw_vers`, `uname -m`, `arch -x86_64 /usr/bin/true` (does Rosetta answer?).
2. **Build the fixtures** with `fixtures/build.sh` (needs mingw-w64). The C sources were compiled
   and run natively on Linux to check their logic (outputs: `hello from windows`, exit code
   argument honoured, `avx=1 sum=32.0` on an AVX-capable CPU). The Windows builds themselves
   have not been produced.
3. **Baseline:** create a `rosetta` bottle with an x86-64 Wine build and run
   `fixtures/fex-validation.cases.json`. Record outputs and timings.
4. **Reference (route A):** run the same programs in the CrossOver ARM64 preview; record the same.
5. **Candidate:** once route C produces a bottle, compare it to the baseline with
   `bodega compat --a <baseline> --b <candidate> --cases fixtures/fex-validation.cases.json`.
6. **Mac without Rosetta:** repeat 5 on a Mac where Rosetta is not installed. This is the exit
   criterion; steps 1-5 with Rosetta present do not satisfy it.

### Cases and why they are there

| Case | Why |
|---|---|
| `hello64`, `hello64-exit3` | Smallest 64-bit program; checks output and that exit codes survive the translation layer |
| `hello32`, `hello32-exit3` | 32-bit programs are the classic weak point of emulation layers |
| `avx64` | Prints `avx=1 sum=32.0` or `avx=0`; routes that differ on AVX show up as a divergence |

Five cases is a **weak** suite (the harness itself prints that warning below 30). It answers
"does anything basic work?", not "is it compatible?".

### Thresholds: fill in **before** measuring

Decide and write down, then measure: maximum start-up time ratio versus the baseline; maximum
CPU-task time ratio; minimum number of cases that must MATCH; which cases are critical. Setting
thresholds after seeing the numbers makes the result meaningless.

## Merge gate into `main`

Harness result MATCH on the agreed cases, on a Mac without Rosetta, with the thresholds above
met. "FEX builds" or "it ran once" is not enough.

## Open questions

- Is CodeWeavers' macOS FEX work public and reusable? (Their source page does not list FEX.)
- Can a Windows (PE) mode be added to the Zagrios fork's FEXCore port, or is a different base
  needed? How much work is that?
- What is the performance gap versus Rosetta? Unknown.
- Which macOS version and chip will the validation use?
