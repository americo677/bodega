# Roadmap (base)

Order reflects risk, not excitement.

1. **Prove the loop on a real Mac.** Run one Windows console program through the `wine` backend on Apple Silicon; record it as the first compatibility case. Until this passes, nothing above is validated end to end.
2. **Verify licences.** Read each upstream licence; fill `verified`, `verified_on`, `verified_by` in `licenses.py`; make `licenses check --release` pass for the open stack.
3. **CPU translation as a first-class interface.** Add a `Translator` abstraction (Rosetta 2 today) so a replacement can be plugged in. This is the main sustainability risk; a replacement is a large engineering effort, not a task.
4. **Bottle lifecycle.** Backup/restore, per-bottle backend pinning, dependency installation recipes (runtimes, fonts), clean uninstall.
5. **Compatibility suite.** A growing catalogue of cases with expected behaviour per profile; run against every backend change.
6. **Native app.** A Swift/SwiftUI front end over the same core (CLI/JSON contract first).
7. **Own engine components.** Only after 1-5: replace third-party pieces one at a time, each proven equivalent by the harness.

Profile-specific roadmaps live on their branches.
