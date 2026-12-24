from __future__ import annotations

from spidder import button, component, merge_classes, set_theme, theme

from .icon import Icon
from .styles import ACCENT_RING


@component
def ThemeToggle(className: str = ""):
    """A button that turns the page dark, and light again: a moon on a
    light page, a sun on a dark one. Screen readers hear it as "Dark
    theme, toggle button", pressed or not.

    The choice is kept in the browser, so the next visit starts in it (see
    `set_theme` in spidder). Until a visitor chooses, the page shows the
    `theme` setting under `[tool.spidder]`, light by default. Every
    spidder.ui component has a dark look; give your own elements one with
    Tailwind's `dark:` classes."""
    dark = theme() == "dark"
    return button(
        Icon("sun" if dark else "moon"),
        type="button",
        aria_label="Dark theme",
        aria_pressed="true" if dark else "false",
        title="Switch to light" if dark else "Switch to dark",
        on_click=lambda: set_theme("light" if dark else "dark"),
        className=merge_classes(
            "inline-grid size-9 shrink-0 cursor-pointer place-items-center rounded-lg text-zinc-600 transition "
            "hover:bg-zinc-950/5 hover:text-zinc-950 dark:text-zinc-400 dark:hover:bg-white/[0.06] dark:hover:text-zinc-50 "
            "motion-reduce:transition-none " + ACCENT_RING,
            className,
        ),
    )
