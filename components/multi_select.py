from __future__ import annotations

from typing import Callable, Optional

from spidder import button, component, div, focus, input, li, merge_classes, p, span, state, ul, unique_id

from .icon import Icon
from .styles import ACCENT_RING, BOX_OFF, BOX_ON


@component
def MultiSelectBox(on: bool, some: bool = False):
    """The tick box beside an option: ticked, not, or with a dash when `some`
    are."""
    return span(
        Icon("minus" if some else "check", size="sm") if on or some else None,
        aria_hidden="true",
        className="grid size-[18px] shrink-0 place-items-center rounded-[6px] transition-colors duration-100 "
        + (BOX_ON if on or some else BOX_OFF),
    )


@component
def MultiSelect(
    options: list,
    value: list,
    on_change: Callable[[list], None],
    label: str = "",
    placeholder: str = "Search…",
    notes: Optional[dict] = None,
    limit: int = 0,
    shown: int = 3,
    empty: str = "No results",
    variant: str = "field",
    className: str = "",
):
    """Pick several of many options. `options` is a list of strings, `value`
    the list of those picked, and `on_change` receives the new list, in the
    order they were picked::

        teams, set_teams = state(["Design"])
        MultiSelect(TEAMS, teams, on_change=set_teams, label="Teams")

    `variant` is "field" (a box to type in, with what is picked as chips and
    the matches under it, which stays open while picking) or "pills" (every
    option in view as a button, for a handful such as the days of the week).

    `notes` is a short text for the end of an option's row:
    `{"Design": "12 people"}`. `limit` is the most that can be picked; 0 is
    any number. While closed the box stays one line, with the first `shown`
    chips and how many more there are.

    The arrow keys move through the matches, Enter ticks one or takes it
    off, Backspace in the empty box takes off the last one picked, and Escape
    or Tab closes. Without a `label`, screen readers name it by its
    `placeholder`."""
    multi = unique_id("multi")
    open, set_open = state(False)
    query, set_query = state("")
    active, set_active = state(0)
    full = limit > 0 and len(value) >= limit
    matches = [option for option in options if query.lower() in option.lower()]
    picked = [option for option in options if option in value]
    # "Select all" is the list's first row, when it can mean all of them.
    every = query == "" and limit == 0 and len(options) > 1
    rows = ([""] if every else []) + matches
    chips = value if open else value[:shown]
    name = label if label else placeholder

    def toggle(option):
        if option in value:
            on_change([one for one in value if one != option])
        elif not full:
            on_change(value + [option])

    def press(row):
        if every and row == 0:
            if len(picked) == len(options):
                on_change([one for one in value if one not in options])
            else:
                on_change(value + [option for option in options if option not in value])
        elif row < len(rows):
            toggle(rows[row])

    def close():
        set_open(False)
        set_query("")
        set_active(0)

    def search(text):
        set_query(text)
        set_active(0)
        set_open(True)

    def move(row):
        # A row scrolls into view as it gets the focus, which goes straight
        # back to the box.
        set_active(row)
        set_open(True)
        focus(f"{multi}-row-{row}")
        focus(f"{multi}-input")

    def key_down(key):
        if key == "ArrowDown":
            move((active + 1) % len(rows) if open and rows else 0)
        elif key == "ArrowUp" and open and rows:
            move((active - 1) % len(rows))
        elif key == "Enter" and open:
            press(active)
        elif key == "Backspace" and query == "" and value:
            on_change(value[:-1])
        elif key == "Escape" or key == "Tab":
            close()

    return div(
        span(label, id=f"{multi}-label", className="text-sm font-medium text-zinc-800 dark:text-zinc-200") if label else None,
        div(
            [
                button(
                    Icon("check", size="sm") if option in value else None,
                    option,
                    key=option,
                    type="button",
                    aria_pressed="true" if option in value else "false",
                    aria_disabled="true" if full and option not in value else None,
                    on_click=lambda: toggle(option),
                    className="inline-flex h-8 items-center gap-1.5 rounded-full px-3.5 text-[13px] font-medium transition-colors "
                    "duration-100 select-none forced-colors:border "
                    + ACCENT_RING
                    + (
                        " cursor-pointer bg-accent pl-2.5 text-accent-contrast ring-1 ring-accent-strong ring-inset "
                        "forced-colors:forced-color-adjust-none forced-colors:bg-[color:CanvasText] forced-colors:text-[color:Canvas]"
                        if option in value
                        else " cursor-not-allowed bg-zinc-100 dark:bg-zinc-800/50 text-zinc-500 dark:text-zinc-400"
                        if full
                        else " cursor-pointer bg-white dark:bg-zinc-900 text-zinc-700 dark:text-zinc-300 ring-1 ring-zinc-950/12 "
                        "dark:ring-white/[0.17] ring-inset hover:bg-zinc-50 dark:hover:bg-zinc-800 hover:text-zinc-950 dark:hover:text-zinc-50"
                    ),
                )
                for option in options
            ],
            role="group",
            aria_labelledby=f"{multi}-label" if label else None,
            aria_label=None if label else name,
            className="flex flex-wrap gap-2",
        )
        if variant == "pills"
        else None,
        div(on_click=close, className="fixed inset-0 z-40") if open else None,
        # Enter ticks an option, and would also send the form this is in: a
        # browser sends none whose first submit button is disabled.
        button(type="submit", disabled=True, hidden=True) if open else None,
        div(
            div(
                [
                    span(
                        span(one, className="truncate"),
                        button(
                            Icon("x", size="sm", className="size-3.5"),
                            type="button",
                            aria_label=f"Remove {one}",
                            on_click=lambda: (toggle(one), focus(f"{multi}-input")),
                            className="grid size-5 shrink-0 cursor-pointer place-items-center rounded text-zinc-500 dark:text-zinc-400 "
                            "transition-colors hover:bg-zinc-950/10 dark:hover:bg-white/15 hover:text-zinc-900 dark:hover:text-zinc-100 "
                            + ACCENT_RING,
                        ),
                        key=one,
                        className=("@max-xs:hidden " if i >= 2 and not open else "")
                        + "inline-flex h-7 min-w-0 items-center gap-1 rounded-md bg-zinc-950/[0.06] dark:bg-white/10 pr-1 pl-2.5 "
                        "text-[13px] font-medium text-zinc-900 dark:text-zinc-100 forced-colors:border",
                    )
                    for i, one in enumerate(chips)
                ],
                # A box too narrow for the third chip shows two, and counts from there.
                button(
                    f"+{len(value) - 2} more",
                    type="button",
                    on_click=lambda: (set_open(True), focus(f"{multi}-input")),
                    className="hidden h-7 shrink-0 cursor-pointer rounded-md px-1.5 text-[13px] font-medium text-zinc-500 dark:text-zinc-400 "
                    "hover:text-zinc-900 dark:hover:text-zinc-100 @max-xs:block " + ACCENT_RING,
                )
                if not open and len(chips) > 2
                else None,
                button(
                    f"+{len(value) - len(chips)} more",
                    type="button",
                    on_click=lambda: (set_open(True), focus(f"{multi}-input")),
                    className=("@max-xs:hidden " if len(chips) > 2 else "")
                    + "h-7 shrink-0 cursor-pointer rounded-md px-1.5 text-[13px] font-medium text-zinc-500 dark:text-zinc-400 "
                    "hover:text-zinc-900 dark:hover:text-zinc-100 " + ACCENT_RING,
                )
                if len(value) > len(chips)
                else None,
                input(
                    id=f"{multi}-input",
                    type="text",
                    role="combobox",
                    value=query,
                    placeholder=placeholder if open or not value else "",
                    autocomplete="off",
                    aria_labelledby=f"{multi}-label" if label else None,
                    aria_label=None if label else name,
                    aria_describedby=f"{multi}-said",
                    aria_autocomplete="list",
                    aria_expanded="true" if open else "false",
                    aria_controls=f"{multi}-list" if open and rows else None,
                    aria_activedescendant=f"{multi}-row-{active}" if open and rows else None,
                    on_input=search,
                    on_click=lambda: set_open(True),
                    on_keydown=key_down,
                    className="h-7 flex-1 bg-transparent px-1.5 text-sm text-zinc-950 dark:text-zinc-50 outline-none "
                    "placeholder:text-zinc-500 dark:placeholder:text-zinc-400 " + ("min-w-28" if open or not value else "min-w-4"),
                ),
                className="flex min-w-0 flex-1 items-center gap-1.5 "
                + ("max-h-36 flex-wrap overflow-y-auto" if open else "overflow-hidden"),
            ),
            button(
                Icon("x", size="sm"),
                type="button",
                aria_label="Remove all",
                on_click=lambda: (on_change([]), focus(f"{multi}-input")),
                className="grid size-7 shrink-0 cursor-pointer place-items-center rounded-md text-zinc-500 dark:text-zinc-400 transition-colors "
                "hover:bg-zinc-950/5 dark:hover:bg-white/10 hover:text-zinc-900 dark:hover:text-zinc-100 " + ACCENT_RING,
            )
            if open and value
            else None,
            button(
                Icon("chevrons-up-down", size="sm"),
                type="button",
                tabindex="-1",
                aria_hidden="true",
                on_click=lambda: (close() if open else set_open(True), focus(f"{multi}-input")),
                className="grid size-7 shrink-0 cursor-pointer place-items-center rounded-md text-zinc-400 dark:text-zinc-500 transition-colors "
                "hover:bg-zinc-950/5 dark:hover:bg-white/10 hover:text-zinc-600 dark:hover:text-zinc-400",
            ),
            className="@container flex min-h-10 w-full items-center gap-1 rounded-lg bg-white dark:bg-zinc-900 py-1.5 pr-1.5 pl-1.5 "
            "shadow-[0_1px_2px_rgb(24_24_27/0.05)] ring-1 ring-inset transition-shadow duration-150 forced-colors:border "
            "has-[input:focus]:ring-accent has-[input:focus]:outline-4 has-[input:focus]:outline-accent/10 "
            + ("relative z-50 ring-accent" if open else "ring-zinc-950/12 dark:ring-white/[0.17] hover:ring-zinc-950/20 dark:hover:ring-white/[0.28]"),
        )
        if variant != "pills"
        else None,
        div(
            ul(
                [
                    li(
                        MultiSelectBox(
                            on=len(picked) == len(options) if every and i == 0 else option in value,
                            some=every and i == 0 and 0 < len(picked) < len(options),
                        ),
                        span("Select all" if every and i == 0 else option, className="flex-1 truncate"),
                        span(
                            f"{len(picked)} of {len(options)}" if every and i == 0 else notes.get(option, ""),
                            className="shrink-0 text-[13px] text-zinc-600 dark:text-zinc-400 tabular-nums",
                        )
                        if notes or (every and i == 0)
                        else None,
                        key=option,
                        id=f"{multi}-row-{i}",
                        role="option",
                        tabindex="-1",
                        aria_selected="true"
                        if (len(picked) == len(options) if every and i == 0 else option in value)
                        else "false",
                        aria_disabled="true" if full and option not in value else None,
                        on_click=lambda: (press(i), focus(f"{multi}-input")),
                        # Not on_mouseenter: as the rows change under a mouse at rest, that
                        # would take the highlight from the keyboard.
                        on_mousemove=lambda: set_active(i),
                        className="flex min-h-9 items-center gap-3 rounded-lg px-2.5 text-sm transition-colors duration-75 outline-none select-none "
                        + ("cursor-not-allowed text-zinc-500 dark:text-zinc-400 " if full and option not in value else "cursor-pointer text-zinc-800 dark:text-zinc-200 ")
                        + ("bg-zinc-100 dark:bg-zinc-800 forced-colors:outline-2 forced-colors:-outline-offset-2 " if i == active else "")
                        + ("mb-1 " if every and i == 0 else ""),
                    )
                    for i, option in enumerate(rows)
                ],
                id=f"{multi}-list",
                role="listbox",
                aria_multiselectable="true",
                aria_labelledby=f"{multi}-label" if label else None,
                aria_label=None if label else name,
                className="flex max-h-72 flex-col gap-px overflow-y-auto p-1.5",
            )
            if rows
            else p(empty, role="status", className="px-4 py-6 text-center text-sm text-zinc-500 dark:text-zinc-400"),
            className="absolute top-full left-0 z-50 mt-2 w-full origin-top overflow-hidden rounded-xl bg-white/95 dark:bg-zinc-900/95 "
            "ring-1 ring-zinc-950/[0.08] dark:ring-white/[0.11] backdrop-blur-xl forced-colors:border "
            "shadow-[0_2px_6px_rgb(24_24_27/0.05),0_16px_40px_-12px_rgb(24_24_27/0.25)] transition duration-200 "
            "ease-[cubic-bezier(.34,1.56,.64,1)] starting:-translate-y-1 starting:scale-95 starting:opacity-0 motion-reduce:transition-none",
        )
        if open
        else None,
        p(
            f"{len(value)} of {limit} picked. Take one off to pick another." if full else f"{len(value)} picked",
            id=f"{multi}-said",
            role="status",
            className="text-[13px] text-zinc-500 dark:text-zinc-400" if full else "sr-only",
        ),
        className=merge_classes("relative flex w-full flex-col gap-1.5", className),
    )
