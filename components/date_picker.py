from __future__ import annotations

from datetime import date, timedelta
from typing import Callable

from spidder import merge_classes, button, component, div, focus, span, state, unique_id

from .icon import Icon
from .styles import ACCENT_RING, SURFACE

# Days are ISO strings, "2026-12-20", in and out: easy to keep in state,
# compare and send to a server. These work on them.

_WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
_MONTHS = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]


def _calendar_back(day: date, monday_first: bool) -> int:
    """How many days `day` is into its week."""
    return day.weekday() if monday_first else (day.weekday() + 1) % 7


def _calendar_days(month: str, monday_first: bool) -> list:
    """The 42 days a month's page shows: six whole weeks round it."""
    first = date.fromisoformat(month)
    start = first - timedelta(days=_calendar_back(first, monday_first))
    return [(start + timedelta(days=i)).isoformat() for i in range(42)]


def _calendar_move(day: str, days: int) -> str:
    return (date.fromisoformat(day) + timedelta(days=days)).isoformat()


def _calendar_move_months(day: str, months: int) -> str:
    """The same day `months` on, or the month's last day if it is shorter."""
    d = date.fromisoformat(day)
    index = d.month - 1 + months
    year = d.year + index // 12
    month = index % 12 + 1
    following = date(year + 1, 1, 1) if month == 12 else date(year, month + 1, 1)
    length = (following - date(year, month, 1)).days
    return date(year, month, min(d.day, length)).isoformat()


def _calendar_week_edge(day: str, monday_first: bool, end: bool) -> str:
    d = date.fromisoformat(day)
    start = d - timedelta(days=_calendar_back(d, monday_first))
    return (start + timedelta(days=6 if end else 0)).isoformat()


def _calendar_target(day: str, key: str, monday_first: bool) -> str:
    """The day a key moves to from `day`, or "" for a key that moves nowhere."""
    if key == "ArrowRight":
        return _calendar_move(day, 1)
    if key == "ArrowLeft":
        return _calendar_move(day, -1)
    if key == "ArrowDown":
        return _calendar_move(day, 7)
    if key == "ArrowUp":
        return _calendar_move(day, -7)
    if key == "Home":
        return _calendar_week_edge(day, monday_first, False)
    if key == "End":
        return _calendar_week_edge(day, monday_first, True)
    if key == "PageUp":
        return _calendar_move_months(day, -1)
    if key == "PageDown":
        return _calendar_move_months(day, 1)
    return ""


def _calendar_title(month: str) -> str:
    return f"{_MONTHS[int(month[5:7]) - 1]} {month[:4]}"


def _calendar_short(day: str) -> str:
    return f"{int(day[8:])} {_MONTHS[int(day[5:7]) - 1][:3]} {day[:4]}"


def _calendar_long(day: str) -> str:
    weekday = _WEEKDAYS[date.fromisoformat(day).weekday()]
    return f"{weekday}, {int(day[8:])} {_MONTHS[int(day[5:7]) - 1]} {day[:4]}"


@component
def DatePicker(
    value: str,
    on_change: Callable[[str], None],
    label: str = "",
    placeholder: str = "Pick a date",
    min: str = "",
    max: str = "",
    monday_first: bool = False,
    variant: str = "popover",
    className: str = "",
):
    """Pick a day from a calendar. `value` is the day picked, as an ISO
    string such as "2026-12-20" (or "" for none), and `on_change` receives
    the one picked, the same way. `min` and `max`, also ISO strings, keep
    the days before or after them from being picked.

    `variant` is "popover" (a button showing the day, opening the calendar
    under it) or "inline" (the calendar itself, in a card). Weeks start on
    Sunday, or Monday with `monday_first=True`.

    The arrow keys move a day or a week, Home and End to the ends of the
    week, Page Up and Page Down a month; Enter or Space picks, and Escape
    closes. Screen readers hear the whole date of each day, which one is
    picked, and the month as it changes."""
    calendar = unique_id("calendar")
    popover = variant == "popover"
    today = date.today().isoformat()
    start = value if value else today
    open, set_open = state(False)
    month, set_month = state(start[:8] + "01")
    focused, set_focused = state(start)
    # Enter and Space pick when they come up, if they went down on a day:
    # picked on the way down, the focus would be back on the button by the
    # time the browser turns that same press into a click, opening it again.
    armed, set_armed = state(False)
    days = _calendar_days(month, monday_first)
    # The day in reach of Tab: the one the keys are on, if this page shows
    # it, or else the 1st.
    reach = focused if focused[:7] == month[:7] else month
    names = _WEEKDAYS if monday_first else _WEEKDAYS[6:] + _WEEKDAYS[:6]
    return div(
        className=merge_classes("relative flex w-fit flex-col gap-1.5", className),
        children=[
            span(label, id=f"{calendar}-label", className="text-sm font-medium text-zinc-800 dark:text-zinc-200") if label else None,
            button(
                id=f"{calendar}-trigger",
                type="button",
                aria_haspopup="dialog",
                aria_expanded="true" if open else "false",
                aria_labelledby=f"{calendar}-label {calendar}-trigger" if label else None,
                on_click=lambda: (
                    set_month(start[:8] + "01"),
                    set_focused(start),
                    set_open(not open),
                    focus(f"{calendar}-{start}"),
                ),
                className="flex h-10 w-64 items-center gap-2.5 rounded-lg bg-white dark:bg-zinc-900 px-3 text-left text-sm "
                "shadow-[0_1px_2px_rgb(24_24_27/0.05)] ring-1 ring-zinc-950/12 dark:ring-white/[0.17] ring-inset transition "
                "hover:ring-zinc-950/20 dark:hover:ring-white/[0.28] forced-colors:border " + ACCENT_RING,
                children=[
                    span(className="text-zinc-400 dark:text-zinc-500", children=[Icon("calendar", size="sm")]),
                    span(_calendar_short(value) if value else placeholder, className="text-zinc-950 dark:text-zinc-50" if value else "text-zinc-500 dark:text-zinc-400"),
                ],
            )
            if popover
            else None,
            div(on_click=lambda: set_open(False), className="fixed inset-0 z-40") if popover and open else None,
            div(
                role="dialog" if popover else "group",
                aria_label=f"Choose {label.lower() if label else 'a date'}",
                className="flex w-fit flex-col gap-3 rounded-2xl p-3 forced-colors:border "
                + (
                    "absolute top-full left-0 z-50 mt-2 bg-white/95 dark:bg-zinc-900/95 ring-1 ring-zinc-950/[0.08] dark:ring-white/[0.11] backdrop-blur-xl "
                    "shadow-[0_2px_6px_rgb(24_24_27/0.05),0_16px_40px_-12px_rgb(24_24_27/0.25)] transition "
                    "duration-200 ease-[cubic-bezier(.34,1.56,.64,1)] starting:-translate-y-1 starting:scale-95 "
                    "starting:opacity-0 origin-top-left motion-reduce:transition-none"
                    if popover
                    else SURFACE
                ),
                children=[
                    div(
                        className="flex items-center justify-between gap-2 px-1",
                        children=[
                            button(
                                type="button",
                                aria_label="Previous month",
                                on_click=lambda: set_month(_calendar_move_months(month, -1)),
                                className="grid size-8 place-items-center rounded-lg text-zinc-500 dark:text-zinc-400 transition "
                                "hover:bg-zinc-950/5 dark:hover:bg-white/[0.06] hover:text-zinc-900 dark:hover:text-zinc-100 " + ACCENT_RING,
                                children=[Icon("chevron-left", size="sm")],
                            ),
                            span(
                                _calendar_title(month),
                                id=f"{calendar}-title",
                                aria_live="polite",
                                className="text-sm font-semibold text-zinc-950 dark:text-zinc-50",
                            ),
                            button(
                                type="button",
                                aria_label="Next month",
                                on_click=lambda: set_month(_calendar_move_months(month, 1)),
                                className="grid size-8 place-items-center rounded-lg text-zinc-500 dark:text-zinc-400 transition "
                                "hover:bg-zinc-950/5 dark:hover:bg-white/[0.06] hover:text-zinc-900 dark:hover:text-zinc-100 " + ACCENT_RING,
                                children=[Icon("chevron-right", size="sm")],
                            ),
                        ],
                    ),
                    div(
                        role="grid",
                        aria_labelledby=f"{calendar}-title",
                        className="flex flex-col gap-1",
                        children=[
                            div(
                                role="row",
                                className="grid grid-cols-7",
                                children=[
                                    div(
                                        role="columnheader",
                                        aria_label=name,
                                        className="grid h-8 place-items-center text-[11px] font-medium text-zinc-500 dark:text-zinc-400",
                                        children=[span(name[:2])],
                                    )
                                    for name in names
                                ],
                            ),
                            [
                                div(
                                    role="row",
                                    className="grid grid-cols-7 gap-y-1",
                                    children=[
                                        div(
                                            key=day,
                                            id=f"{calendar}-{day}",
                                            role="gridcell",
                                            tabindex="0" if day == reach else "-1",
                                            aria_label=_calendar_long(day),
                                            aria_selected="true" if day == value else "false",
                                            aria_current="date" if day == today else None,
                                            aria_disabled="true" if (min and day < min) or (max and day > max) else None,
                                            on_click=lambda: (
                                                set_focused(day),
                                                on_change(day),
                                                set_open(False),
                                                focus(f"{calendar}-trigger" if popover else f"{calendar}-{day}"),
                                            )
                                            if not ((min and day < min) or (max and day > max))
                                            else None,
                                            on_keydown=lambda key: (
                                                set_focused(_calendar_target(day, key, monday_first)),
                                                set_month(_calendar_target(day, key, monday_first)[:8] + "01"),
                                                focus(f"{calendar}-{_calendar_target(day, key, monday_first)}"),
                                            )
                                            if _calendar_target(day, key, monday_first)
                                            else set_armed(True)
                                            if key == "Enter" or key == " "
                                            else (set_open(False), focus(f"{calendar}-trigger"))
                                            if key == "Escape" and popover
                                            else None,
                                            on_keyup=lambda key: (
                                                set_armed(False),
                                                set_focused(day),
                                                on_change(day),
                                                set_open(False),
                                                focus(f"{calendar}-trigger" if popover else f"{calendar}-{day}"),
                                            )
                                            if (key == "Enter" or key == " ")
                                            and armed
                                            and not ((min and day < min) or (max and day > max))
                                            else None,
                                            className="relative grid size-9 place-items-center rounded-lg max-[22rem]:size-8 text-sm tabular-nums "
                                            "transition duration-100 select-none motion-reduce:transition-none "
                                            + ACCENT_RING
                                            + (
                                                " cursor-not-allowed text-zinc-300 line-through"
                                                if (min and day < min) or (max and day > max)
                                                else " cursor-pointer bg-accent bg-linear-to-b from-white/15 to-transparent "
                                                "font-semibold text-accent-contrast shadow-sm shadow-accent/30 "
                                                "forced-colors:forced-color-adjust-none forced-colors:bg-[color:CanvasText] "
                                                "forced-colors:text-[color:Canvas]"
                                                if day == value
                                                else " cursor-pointer hover:bg-zinc-950/5 dark:hover:bg-white/[0.06] "
                                                + ("text-zinc-950 dark:text-zinc-50" if day[:7] == month[:7] else "text-zinc-500 dark:text-zinc-400")
                                                + (" font-semibold" if day == today else "")
                                            ),
                                            children=[
                                                span(str(int(day[8:])), aria_hidden="true"),
                                                span(
                                                    aria_hidden="true",
                                                    className="absolute bottom-1 size-1 rounded-full "
                                                    + ("bg-accent-contrast" if day == value else "bg-accent"),
                                                )
                                                if day == today
                                                else None,
                                            ],
                                        )
                                        for day in days[row * 7 : row * 7 + 7]
                                    ],
                                )
                                for row in range(6)
                            ],
                        ],
                    ),
                ],
            )
            if open or not popover
            else None,
        ],
    )
