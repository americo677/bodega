# Games branch (`profile/games`)

## Scope

Windows games on Apple Silicon, with a graphics path made only of components whose licences
allow commercial use (to be verified): DXVK (D3D 9-11), vkd3d (D3D 12), MoltenVK (Vulkan to Metal).

## Decisions

- **No D3DMetal in the default stack.** Redistribution terms are unclear, and a developer has asked Apple about it publicly without an answer. It is listed as an experiment only (`EXPERIMENTAL_COMPONENTS`), and the licence gate fails a release that includes it.
- **Anti-cheat is out of scope.** Titles with kernel-level anti-cheat are expected not to work under this approach; the profile says so instead of promising otherwise. To be confirmed per title.
- **Performance is a hypothesis.** An open Direct3D-to-Metal path may be slower than Apple's proprietary one. This is unmeasured and is the main product risk of this branch.

## Roadmap

1. Run a small Direct3D 11 test program through the open stack on a real Mac and record frame output.
2. Compatibility cases per Direct3D generation (9, 10/11, 12): window creation, fullscreen switch, resolution change, controller input, audio start.
3. Measure frame time and shader-compilation stutter against a baseline; define a pass threshold per case before measuring, not after.
4. Shader cache handling and pre-compilation.
5. Controller mapping and a per-game settings store.
6. Decide on a CPU-translation plan for x86 games (shared with the base roadmap item 3): games are the most demanding case.

## What would make this branch fail

If the open graphics path cannot reach acceptable performance on common titles, the games
branch has no product. Step 3 is the gate; do not invest in UI before it.
