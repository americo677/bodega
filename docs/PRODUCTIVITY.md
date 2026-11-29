# Productivity branch (`profile/productivity`)

## Scope

General-purpose Windows programs on Apple Silicon: **office** suites, **software-development**
tools and **utilities**. These need correct windowing, fonts, clipboard, file access, DPI and
locale/keyboard handling far more than 3D performance, so the stack is only the Windows API
layer (Wine, LGPL). No Direct3D translation is included by default.

## Decisions

- **Host integration over isolation by default.** Fonts, locale, keyboard layout and clipboard follow the Mac; only `Documents` and `Downloads` are mapped into the bottle. Wider access is opt-in.
- **Managed windows**, not fullscreen.
- **Same CPU-translation problem as games**, but milder: most of these programs are not performance-bound, which makes this branch the easier place to prove the base end to end.

## Roadmap

1. Run one real, simple Windows GUI program (a text editor or a portable utility) in a bottle on a real Mac; record behaviour as the first compatibility cases.
2. Compatibility cases per category: open/save files in a mapped folder, clipboard round trip, non-ASCII file names and text (Spanish accents included), high-DPI rendering, keyboard layout.
3. Dependency recipes: common runtimes and fonts installed per bottle, reproducibly.
4. Folder mapping implemented and tested (declared in settings, not yet applied).
5. Development tools: compilers and shells run correctly, long paths, case-insensitive vs case-sensitive file system behaviour on macOS.
6. Office suites: printing, PDF export, fonts, drag and drop.

## Risks

- Programs with installers that assume admin rights, services, drivers or licensing dongles may not work.
- Windows software using DRM or kernel components may never work.
- Compatibility is per program; the harness measures cases you write, not "all office software".
