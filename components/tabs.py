from __future__ import annotations

from typing import Callable

from spidder import merge_classes, component, div, focus, unique_id

from .styles import ACCENT_RING


@component
def Tabs(
    tabs: list,
    selected: str,
    on_select: Callable[[str], None],
    *content,
    variant: str = "pills",
    className: str = "",
    children=None,
):
    """A row of tabs, a list of strings. `on_select` receives the tab picked.
    `variant` is "pills" (a segmented control) or "underline".

    Pass the selected tab's content after `on_select`, by position, or as
    `children=`, and it is shown under the row, in a panel tied to its tab,
    so a screen reader says which tab it belongs to::

        Tabs(["Profile", "Team"], tab, set_tab, Profile() if tab == "Profile" else Team())

    The row is one stop for the Tab key, on the selected tab. The arrow
    keys move to the next or previous tab and select it, and Home and End to
    the first and last."""
    row = unique_id("tabs")
    last = len(tabs) - 1
    # Where the selected tab is: empty when `selected` is none of them.
    at = [i for i, tab in enumerate(tabs) if tab == selected]
    return div(
        className="flex flex-col gap-4",
        children=[
            div(
                role="tablist",
                className=merge_classes(
                    "flex gap-2 border-b border-zinc-950/10 dark:border-white/[0.14]"
                    if variant == "underline"
                    else "inline-flex w-fit gap-1 rounded-xl bg-zinc-950/[0.04] dark:bg-white/5 p-1 ring-1 ring-inset ring-zinc-950/[0.04] dark:ring-white/10",
                    className,
                ),
                children=[
                    # A div, not a button: spidder keeps the arrow keys, Home
                    # and End on it from scrolling the page as well.
                    div(
                        tab,
                        key=tab,
                        id=f"{row}-{i}",
                        role="tab",
                        aria_selected="true" if tab == selected else "false",
                        aria_controls=f"{row}-panel" if tab == selected else None,
                        tabindex="0" if tab == selected or (i == 0 and not at) else "-1",
                        on_click=lambda: on_select(tab),
                        on_keydown=lambda key: (on_select(tabs[(i + 1) % len(tabs)]), focus(f"{row}-{(i + 1) % len(tabs)}"))
                        if key == "ArrowRight"
                        else (on_select(tabs[(i - 1) % len(tabs)]), focus(f"{row}-{(i - 1) % len(tabs)}"))
                        if key == "ArrowLeft"
                        else (on_select(tabs[0]), focus(f"{row}-0"))
                        if key == "Home"
                        else (on_select(tabs[last]), focus(f"{row}-{last}"))
                        if key == "End"
                        else None,
                        className="relative cursor-pointer text-sm font-medium transition duration-150 select-none "
                        "motion-reduce:transition-none " + ACCENT_RING + " "
                        + (
                            (
                                "mb-[-1px] rounded-t-md px-3 pt-1.5 pb-3 after:absolute after:inset-x-2 after:bottom-0 "
                                "after:h-0.5 after:rounded-full after:transition "
                                + (
                                    "text-zinc-950 dark:text-zinc-50 after:bg-accent forced-colors:after:forced-color-adjust-none "
                                    "forced-colors:after:h-1 forced-colors:after:bg-[color:CanvasText]"
                                    if tab == selected
                                    else "text-zinc-600 dark:text-zinc-400 after:bg-transparent hover:text-zinc-800 dark:hover:text-zinc-200 hover:after:bg-zinc-300 dark:hover:after:bg-zinc-600"
                                )
                            )
                            if variant == "underline"
                            else (
                                "rounded-lg px-3.5 py-1.5 "
                                + (
                                    "bg-white dark:bg-zinc-900 text-zinc-950 dark:text-zinc-50 ring-1 ring-zinc-950/[0.06] dark:ring-white/10 forced-colors:forced-color-adjust-none "
                                    "forced-colors:bg-[color:CanvasText] forced-colors:text-[color:Canvas] "
                                    "shadow-[0_1px_2px_rgb(24_24_27/0.08),0_2px_6px_-2px_rgb(24_24_27/0.06)]"
                                    if tab == selected
                                    else "text-zinc-600 dark:text-zinc-400 hover:bg-white/60 dark:hover:bg-zinc-900/60 hover:text-zinc-900 dark:hover:text-zinc-100"
                                )
                            )
                        ),
                    )
                    for i, tab in enumerate(tabs)
                ],
            ),
            div(
                content,
                children,
                id=f"{row}-panel",
                role="tabpanel",
                aria_labelledby=f"{row}-{at[0]}" if at else None,
                tabindex="0",
                # Without children the panel is empty, and hidden: Tabs is then
                # just the row, with its content placed by the caller.
                className="rounded-lg empty:hidden " + ACCENT_RING,
            ),
        ],
    )
