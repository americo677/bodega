# Project description for the Alignerr survey

**Project:** Bodega, containers for running Windows programs on Apple Silicon Macs without
virtualising an operating system, designed around replaceable components.

**Problem.** Running Windows software on a Mac depends on a stack of third-party pieces
(a Windows API layer, a graphics translator, a CPU translator). Some are proprietary and
controlled by Apple, so a change in their availability or terms can break any product built
directly on them. The most urgent case is Apple's Rosetta 2: it is available for general use
through macOS 27 and, per CodeWeavers, macOS 28 is expected to drop it in late 2027. Users and
businesses that depend on Windows-only tools (games, office, development and engineering
utilities) bear that risk. I have not quantified the market; that validation is still to do.
CodeWeavers (CrossOver) is already building an ARM64-native answer, so this project does not
rest on "the incumbent will disappear".

**Approach.** Keep the product layer independent of any engine: a backend interface, an
executable licence policy that blocks releases on unverified or unclear components, and a
differential compatibility harness that proves a replacement engine behaves like the one it
replaces. An "execution strategy" layer separates how x86 code reaches the CPU (Rosetta
baseline today, an FEX-based route under development on its own branch). Two specialisations
branch from the same base: games, and general-purpose productivity (office suites, development
tools, utilities).

**What exists now.** Python, standard library only: bottle store, backend interface with a
Wine command builder, execution strategies (Rosetta baseline, FEX skeleton), profiles, licence
gate, compatibility harness, CLI, 60+ tests. It has not yet run a Windows program; that is the
first milestone, followed by a first route without Rosetta, measured against the baseline.

**Where AI assistance is used.** Architecture exploration, test generation, licence and
dependency analysis, and implementation of each roadmap item, with every claim about
third-party licences to be verified against upstream text before release.

**Honest risks.** The CPU-translation replacement is a very large effort; D3DMetal's
redistribution terms are unclear; anti-cheat and DRM-heavy titles may never work.
