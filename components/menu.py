from __future__ import annotations

from typing import Callable

from spidder import button, component, div, kbd, span, state, unique_id

from .button import Button
from .icon import Icon


@component
def Menu(
    label: str,
    items: list,
    on_select: Callable[[str], None],
    align: str = "start",
    variant: str = "secondary",
    icon: str = "chevron-down",
    className: str = "",
):
    """A button that opens a list of actions. `items` is a list of dicts:
    `{"label": "Edit"}`, plus optional `"icon"` (an `Icon` name),
    `"shortcut"` (shown on the right as a key) and `"danger": True` (red).
    `on_select` receives the label picked.

    It opens on click (or Enter or Space on its button), the arrow keys,
    Home and End move through it, Enter or Space picks, and Escape, Tab or a
    click outside closes it. `align="end"` lines it up with the button's
    right edge. Focus stays on the menu while the arrow keys move, and a
    screen reader is told which item they reached."""
    menu = unique_id("menu")
    open, set_open = state(False)
    active, set_active = state(0)
    return div(
        className="relative inline-block w-fit text-left",
        children=[
            Button(
                label,
                on_click=lambda: (set_active(0), set_open(not open)),
                variant=variant,
                end_icon=icon,
                className=className,
                expanded=open,
                popup="menu",
            ),
            div(on_click=lambda: set_open(False), className="fixed inset-0 z-40") if open else None,
            div(
                role="menu",
                tabindex="-1",
                autofocus=True,
                aria_label=label,
                aria_activedescendant=f"{menu}-{active}",
                on_keydown=lambda key: set_active((active + 1) % len(items))
                if key == "ArrowDown"
                else set_active((active - 1) % len(items))
                if key == "ArrowUp"
                else set_active(0)
                if key == "Home"
                else set_active(len(items) - 1)
                if key == "End"
                else (set_open(False), on_select(items[active]["label"]))
                if key == "Enter" or key == " "
                else set_open(False)
                if key == "Escape" or key == "Tab"
                else None,
                className="absolute top-full z-50 mt-2 flex min-w-56 flex-col gap-px rounded-xl bg-white/95 dark:bg-zinc-900/95 p-1.5 "
                "ring-1 ring-zinc-950/[0.08] dark:ring-white/[0.11] backdrop-blur-xl forced-colors:border "
                "shadow-[0_2px_6px_rgb(24_24_27/0.05),0_16px_40px_-12px_rgb(24_24_27/0.25)] transition duration-200 "
                "ease-[cubic-bezier(.34,1.56,.64,1)] focus:outline-none starting:-translate-y-1 starting:scale-95 "
                "starting:opacity-0 motion-reduce:transition-none "
                + ("right-0 origin-top-right" if align == "end" else "left-0 origin-top-left"),
                children=[
                    button(
                        key=item["label"],
                        id=f"{menu}-{i}",
                        type="button",
                        role="menuitem",
                        aria_keyshortcuts=item.get("shortcut", "") if item.get("shortcut", "") else None,
                        tabindex="-1",
                        on_click=lambda: (set_open(False), on_select(item["label"])),
                        on_mouseenter=lambda: set_active(i),
                        className="flex h-9 w-full cursor-pointer items-center gap-2.5 rounded-lg px-2.5 text-left "
                        "text-sm transition-colors duration-75 focus:outline-none "
                        + (
                            ("bg-red-50 dark:bg-red-500/10 text-red-700 dark:text-red-300" if i == active else "text-red-600 dark:text-red-400")
                            if item.get("danger", False)
                            else ("bg-zinc-100 dark:bg-zinc-800 text-zinc-950 dark:text-zinc-50" if i == active else "text-zinc-700 dark:text-zinc-300")
                        ),
                        children=[
                            span(
                                className="transition-colors "
                                + (
                                    "opacity-80"
                                    if item.get("danger", False)
                                    else "text-accent-ink"
                                    if i == active
                                    else "text-zinc-400 dark:text-zinc-500"
                                ),
                                children=[Icon(item.get("icon", ""))],
                            )
                            if item.get("icon", "")
                            else None,
                            span(item["label"], className="flex-1"),
                            kbd(
                                item.get("shortcut", ""),
                                aria_hidden="true",
                                className="min-w-5 rounded-md bg-white dark:bg-zinc-900 px-1.5 py-px text-center font-sans text-[11px] "
                                "font-medium text-zinc-500 dark:text-zinc-400 ring-1 ring-zinc-950/10 dark:ring-white/[0.14] shadow-[0_1px_0_rgb(24_24_27/0.08)]",
                            )
                            if item.get("shortcut", "")
                            else None,
                        ],
                    )
                    for i, item in enumerate(items)
                ],
            )
            if open
            else None,
        ],
    )
