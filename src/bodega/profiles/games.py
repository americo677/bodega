"""Games profile.

Graphics stack = open components only (Direct3D 9-11 via DXVK, Direct3D 12 via vkd3d, both over
MoltenVK). Apple's D3DMetal is deliberately NOT in the default stack because its redistribution
terms are unclear (see ``bodega.licenses``). It can be tried locally as an opt-in experiment,
but a release build must not include it.

The ``settings`` are declarative defaults the future app layer will read. None of them has been
validated on hardware yet; they are a starting hypothesis, listed in docs/GAMES.md.
"""

from bodega.profiles import Profile, register

# Components considered for local experiments only; never part of a release stack.
EXPERIMENTAL_COMPONENTS = ("d3dmetal",)

GAMES = register(Profile(
    name="games",
    description="Games: open Direct3D-to-Metal stack, fullscreen, controller-friendly.",
    components=("wine", "dxvk", "vkd3d", "moltenvk"),
    env={"WINEDEBUG": "-all"},
    settings={
        "window_mode": "fullscreen",
        "performance_hud": False,
        "controller_support": True,
        "shader_cache": True,
        "anti_cheat": "unsupported",   # kernel-level anti-cheat is expected not to work
    },
))
