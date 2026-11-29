"""Productivity profile: general-purpose Windows programs (office suites, software-development
tools, utilities), as opposed to games.

These programs mostly need correct windowing, fonts, clipboard, file access, DPI and keyboard/
locale handling, not a high-performance 3D path. So the stack is just the Windows API layer; no
Direct3D translation components are included by default.

``settings`` are declarative defaults for the future app layer. They are NOT validated on
hardware yet; they are the starting hypothesis listed in docs/PRODUCTIVITY.md.
"""

from bodega.profiles import Profile, register

CATEGORIES = ("office", "development", "utilities")

PRODUCTIVITY = register(Profile(
    name="productivity",
    description="General-purpose programs: office suites, development tools, utilities.",
    components=("wine",),
    env={"WINEDEBUG": "-all"},
    settings={
        "window_mode": "managed",
        "inherit_host_locale": True,
        "dpi_scaling": "auto",
        "fonts": "host",
        "clipboard_sync": True,
        "folder_mapping": {"Documents": "~/Documents", "Downloads": "~/Downloads"},
        "keyboard_layout": "inherit_host",
    },
))
