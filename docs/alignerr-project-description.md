# Project description for the Alignerr survey

**Project:** Bodega, containers for running Windows programs on Apple Silicon Macs without
virtualising an operating system, designed around replaceable components.

**Problem.** Running Windows software on a Mac depends on a stack of third-party pieces
(a Windows API layer, a graphics translator, a CPU translator). Some are proprietary and
controlled by Apple, so a change in their availability or terms can break any product built
directly on them. Users and businesses that depend on Windows-only tools (games, office,
development and engineering utilities) bear that risk. I have not quantified the market; that
validation is still to do.

**Approach.** Keep the product layer independent of any engine: a backend interface, an
executable licence policy that blocks releases on unverified or unclear components, and a
differential compatibility harness that proves a replacement engine behaves like the one it
replaces. Two specialisations branch from one base: games, and general-purpose productivity.

**What exists now (v0.1.0).** Python, standard library only: bottle store, backend interface
with a Wine command builder, profiles, licence gate, compatibility harness, CLI, 33+ tests.
It has not yet run a Windows program; that is the first milestone.

**Where AI assistance is used.** Architecture exploration, test generation, licence and
dependency analysis, and implementation of each roadmap item, with every claim about
third-party licences to be verified against upstream text before release.

**Honest risks.** The CPU-translation replacement is a very large effort; D3DMetal's
redistribution terms are unclear; anti-cheat and DRM-heavy titles may never work.
