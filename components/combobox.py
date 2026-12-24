from __future__ import annotations

from typing import Callable

from spidder import button, component, div, input, li, merge_classes, p, span, state, ul, unique_id, focus

from .icon import Icon
from .styles import ACCENT_RING


@component
def Combobox(
    options: list,
    value: str,
    on_change: Callable[[str], None],
    label: str = "",
    placeholder: str = "Search…",
    empty: str = "No results",
    variant: str = "field",
    className: str = "",
):
    """Pick one of many options by typing part of it. `options` is a list
    of strings; `on_change` receives the one picked.

    `variant` is "field" (a text box: type, and the matches open under it)
    or "button" (a button showing the choice, opening a search box with the
    list under it, for forms where the choice matters more than typing).

    The arrow keys move through the matches, Enter picks, and Escape or Tab
    closes, putting back the choice there was. Screen readers hear it as a
    combo box, the option the arrow keys reach, and "No results" when
    nothing matches."""
    combo = unique_id("combobox")
    field = variant == "field"
    open, set_open = state(False)
    query, set_query = state(value if field else "")
    active, set_active = state(0)
    # Enter picks when it comes up, if it went down here: picked on the way
    # down, the focus would be on the button by the time the browser turns
    # that same press into a click, and the click would open the list again.
    armed, set_armed = state(False)
    # While the box still shows the choice, every option is a match: the
    # list filters once something else is typed.
    matches = options if query == "" or (field and query == value) else [
        option for option in options if query.lower() in option.lower()
    ]
    home = f"{combo}-input" if field else f"{combo}-trigger"
    return div(
        className=merge_classes("relative flex w-full flex-col gap-1.5", className),
        children=[
            span(label, id=f"{combo}-label", className="text-sm font-medium text-zinc-800 dark:text-zinc-200") if label else None,
            button(
                id=f"{combo}-trigger",
                type="button",
                aria_haspopup="listbox",
                aria_expanded="true" if open else "false",
                aria_labelledby=f"{combo}-label {combo}-trigger" if label else None,
                on_click=lambda: (set_query(""), set_active(0), set_open(not open), focus(f"{combo}-input")),
                className="flex h-10 w-full items-center justify-between gap-2 rounded-lg bg-white dark:bg-zinc-900 px-3 text-left "
                "text-sm shadow-[0_1px_2px_rgb(24_24_27/0.05)] ring-1 ring-zinc-950/12 dark:ring-white/[0.17] ring-inset transition "
                "hover:ring-zinc-950/20 dark:hover:ring-white/[0.28] forced-colors:border " + ACCENT_RING,
                children=[
                    span(value if value else placeholder, className="truncate " + ("text-zinc-950 dark:text-zinc-50" if value else "text-zinc-500 dark:text-zinc-400")),
                    span(className="text-zinc-400 dark:text-zinc-500", children=[Icon("chevrons-up-down", size="sm")]),
                ],
            )
            if not field
            else None,
            div(
                on_click=lambda: (set_open(False), set_query(value if field else "")),
                className="fixed inset-0 z-40",
            )
            if open
            else None,
            div(
                className=(
                    "relative z-50"
                    if field
                    else "absolute top-full left-0 z-50 mt-2 w-full min-w-60 overflow-hidden rounded-xl bg-white/95 dark:bg-zinc-900/95 "
                    "ring-1 ring-zinc-950/[0.08] dark:ring-white/[0.11] backdrop-blur-xl forced-colors:border "
                    "shadow-[0_2px_6px_rgb(24_24_27/0.05),0_16px_40px_-12px_rgb(24_24_27/0.25)] transition duration-200 "
                    "ease-[cubic-bezier(.34,1.56,.64,1)] starting:-translate-y-1 starting:scale-95 starting:opacity-0 "
                    "origin-top motion-reduce:transition-none"
                ),
                children=[
                    div(
                        className="relative flex items-center"
                        + ("" if field else " border-b border-zinc-950/[0.06] dark:border-white/10"),
                        children=[
                            span(
                                className="pointer-events-none absolute left-3 text-zinc-400 dark:text-zinc-500",
                                children=[Icon("search", size="sm")],
                            ),
                            input(
                                id=f"{combo}-input",
                                type="text",
                                role="combobox",
                                value=query,
                                placeholder=placeholder,
                                autocomplete="off",
                                aria_labelledby=f"{combo}-label" if label else None,
                                aria_label=None if label else placeholder,
                                aria_autocomplete="list",
                                aria_expanded="true" if open else "false",
                                aria_controls=f"{combo}-list" if open and matches else None,
                                aria_activedescendant=f"{combo}-option-{active}" if open and matches else None,
                                on_input=lambda text: (set_query(text), set_active(0), set_open(True)),
                                on_click=lambda: set_open(True),
                                on_keydown=lambda key: (set_active(0), set_open(True))
                                if key == "ArrowDown" and not open
                                else set_active((active + 1) % len(matches))
                                if key == "ArrowDown" and matches
                                else set_active((active - 1) % len(matches))
                                if key == "ArrowUp" and matches
                                else set_armed(True)
                                if key == "Enter" and open and matches
                                else (set_open(False), set_query(value if field else ""), focus(home))
                                if key == "Escape"
                                else (set_open(False), set_query(value if field else ""))
                                if key == "Tab"
                                else None,
                                on_keyup=lambda key: (
                                    set_armed(False),
                                    set_open(False),
                                    set_query(matches[active] if field else ""),
                                    on_change(matches[active]),
                                    focus(home),
                                )
                                if key == "Enter" and armed and open and matches
                                else None,
                                className="w-full pr-9 pl-9 text-sm text-zinc-950 dark:text-zinc-50 placeholder:text-zinc-500 dark:placeholder:text-zinc-400 "
                                + (
                                    "h-10 rounded-lg bg-white dark:bg-zinc-900 shadow-[0_1px_2px_rgb(24_24_27/0.05)] ring-1 ring-inset "
                                    "ring-zinc-950/12 dark:ring-white/[0.17] transition duration-150 hover:ring-zinc-950/20 dark:hover:ring-white/[0.28] focus:ring-accent "
                                    "focus:outline-4 focus:outline-offset-0 focus:outline-accent/10 forced-colors:border"
                                    if field
                                    else "h-11 bg-transparent focus:outline-none"
                                ),
                            ),
                            button(
                                type="button",
                                tabindex="-1",
                                aria_hidden="true",
                                on_click=lambda: (set_active(0), set_open(not open), focus(home)),
                                className="absolute right-1.5 grid size-7 place-items-center rounded-md text-zinc-400 dark:text-zinc-500 "
                                "transition hover:bg-zinc-950/5 dark:hover:bg-white/[0.06] hover:text-zinc-600 dark:hover:text-zinc-400",
                                children=[Icon("chevrons-up-down", size="sm")],
                            )
                            if field
                            else None,
                        ],
                    )
                    if field or open
                    else None,
                    div(
                        className=(
                            "absolute top-full left-0 mt-2 w-full overflow-hidden rounded-xl bg-white/95 dark:bg-zinc-900/95 ring-1 "
                            "ring-zinc-950/[0.08] dark:ring-white/[0.11] backdrop-blur-xl forced-colors:border "
                            "shadow-[0_2px_6px_rgb(24_24_27/0.05),0_16px_40px_-12px_rgb(24_24_27/0.25)] transition "
                            "duration-200 ease-[cubic-bezier(.34,1.56,.64,1)] starting:-translate-y-1 starting:scale-95 "
                            "starting:opacity-0 origin-top motion-reduce:transition-none"
                            if field
                            else ""
                        ),
                        children=[
                            ul(
                                id=f"{combo}-list",
                                role="listbox",
                                aria_labelledby=f"{combo}-label" if label else None,
                                aria_label=None if label else placeholder,
                                className="flex max-h-64 flex-col gap-px overflow-y-auto p-1.5",
                                children=[
                                    li(
                                        key=option,
                                        id=f"{combo}-option-{i}",
                                        role="option",
                                        aria_selected="true" if option == value else "false",
                                        on_click=lambda: (
                                            set_open(False),
                                            set_query(option if field else ""),
                                            on_change(option),
                                            focus(home),
                                        ),
                                        on_mouseenter=lambda: set_active(i),
                                        className="flex h-9 cursor-pointer items-center gap-2.5 rounded-lg px-2.5 text-sm "
                                        "transition-colors duration-75 select-none forced-colors:forced-color-adjust-none "
                                        + (
                                            "bg-zinc-100 dark:bg-zinc-800 text-zinc-950 dark:text-zinc-50 forced-colors:bg-[color:CanvasText] "
                                            "forced-colors:text-[color:Canvas]"
                                            if i == active
                                            else "text-zinc-700 dark:text-zinc-300 forced-colors:text-[color:CanvasText]"
                                        ),
                                        children=[
                                            span(
                                                className="text-accent-ink transition "
                                                + ("opacity-100" if option == value else "opacity-0"),
                                                children=[Icon("check", size="sm")],
                                            ),
                                            span(option, className="flex-1 truncate"),
                                        ],
                                    )
                                    for i, option in enumerate(matches)
                                ],
                            )
                            if matches
                            else None,
                            p(empty, role="status", className="px-4 py-6 text-center text-sm text-zinc-500 dark:text-zinc-400")
                            if not matches
                            else None,
                        ],
                    )
                    if open
                    else None,
                ],
            )
            if field or open
            else None,
        ],
    )
