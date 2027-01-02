from __future__ import annotations

from datetime import date
from typing import Callable, Optional

from spidder import button, component, div, focus, merge_classes, p, span, state, unique_id

from .button import Button
from .date_picker import (
    _WEEKDAYS,
    _calendar_days,
    _calendar_long,
    _calendar_move,
    _calendar_move_months,
    _calendar_short,
    _calendar_target,
    _calendar_title,
)
from .icon import Icon
from .styles import ACCENT_RING


def _range_days(start: str, end: str) -> int:
    """How many days there are from `start` to `end`, both counted."""
    return (date.fromisoformat(end) - date.fromisoformat(start)).days + 1


def _range_count(days: int) -> str:
    return "1 day" if days == 1 else f"{days:,} days"


def _range_text(start: str, end: str) -> str:
    """"14 Dec 2026 – 1 Jan 2027", with a year once if it is the same."""
    if start == end:
        return _calendar_short(start)
    if start[:4] == end[:4]:
        return f"{_calendar_short(start)[:-5]} – {_calendar_short(end)}"
    return f"{_calendar_short(start)} – {_calendar_short(end)}"


def _range_named(today: str) -> dict:
    """The ranges offered unless others are given."""
    month = today[:8] + "01"
    return {
        "Today": [today, today],
        "Last 7 days": [_calendar_move(today, -6), today],
        "Last 30 days": [_calendar_move(today, -29), today],
        "This month": [month, _calendar_move(_calendar_move_months(month, 1), -1)],
        "Last month": [_calendar_move_months(month, -1), _calendar_move(month, -1)],
        "This year": [today[:5] + "01-01", today[:5] + "12-31"],
    }


def _range_within(ranges: dict, earliest: str, latest: str, longest: int) -> dict:
    """`ranges`, cut to the days that can be picked, without those that are
    then empty or too long."""
    found = {}
    for name, (start, end) in ranges.items():
        first = earliest if earliest and start < earliest else start
        last = latest if latest and end > latest else end
        if first <= last and (longest == 0 or _range_days(first, last) <= longest):
            found[name] = [first, last]
    return found


@component
def DateRangeMonth(
    month: str,
    start: str,
    end: str,
    on_pick: Callable[[str], None],
    on_reach: Callable[[str], None],
    on_key: Callable[[str, str], None],
    id: str,
    focused: str = "",
    min: str = "",
    max: str = "",
    monday_first: bool = False,
    className: str = "",
):
    """One month of a DateRangePicker: its days, with those from `start` to
    `end` joined in a band."""
    today = date.today().isoformat()
    days = _calendar_days(month, monday_first)
    reach = focused if focused[:7] == month[:7] else month
    names = _WEEKDAYS if monday_first else _WEEKDAYS[6:] + _WEEKDAYS[:6]
    return div(
        div(
            [
                div(
                    span(name[:2]),
                    key=name,
                    role="columnheader",
                    aria_label=name,
                    className="grid h-8 place-items-center text-[11px] font-medium text-zinc-500 dark:text-zinc-400",
                )
                for name in names
            ],
            role="row",
            className="grid grid-cols-7",
        ),
        [
            div(
                [
                    div(
                        span(
                            str(int(day[8:])),
                            span(className="absolute bottom-1 size-1 rounded-full bg-current") if day == today else None,
                            aria_hidden="true",
                            className="relative grid size-full place-items-center rounded-[10px] transition-colors duration-100 "
                            + (
                                "bg-accent font-semibold text-accent-contrast forced-colors:forced-color-adjust-none "
                                "forced-colors:bg-[color:CanvasText] forced-colors:text-[color:Canvas]"
                                if day == start or day == end
                                else "text-zinc-300 dark:text-zinc-600"
                                if (min and day < min) or (max and day > max)
                                else "text-zinc-900 dark:text-zinc-100"
                                if start and end and start < day < end
                                else "text-zinc-900 dark:text-zinc-100 hover:bg-zinc-950/5 dark:hover:bg-white/10"
                            ),
                        ),
                        key=day,
                        id=f"{id}-{day}",
                        role="gridcell",
                        tabindex="0" if day == reach else "-1",
                        aria_label=_calendar_long(day)
                        + (", first day" if day == start else ", last day" if day == end else ""),
                        aria_selected="true" if day == start or (start and end and start <= day <= end) else "false",
                        aria_current="date" if day == today else None,
                        aria_disabled="true" if (min and day < min) or (max and day > max) else None,
                        style={"grid-column-start": i + 1},
                        on_click=lambda: on_pick(day),
                        on_mouseenter=lambda: on_reach(day),
                        on_keydown=lambda key: on_key(day, key),
                        className="h-10 text-sm tabular-nums select-none sm:h-9 rounded-[10px] "
                        + ACCENT_RING
                        + (" cursor-not-allowed" if (min and day < min) or (max and day > max) else " cursor-pointer")
                        + (
                            " bg-zinc-950/[0.07] dark:bg-white/[0.12] forced-colors:outline-1"
                            + (" rounded-l-none" if day > start and i > 0 and day[8:] != "01" else "")
                            + (
                                " rounded-r-none"
                                if day < end and i < 6 and _calendar_move(day, 1)[8:] != "01"
                                else ""
                            )
                            if start and end and start <= day <= end
                            else ""
                        ),
                    )
                    for i, day in enumerate(days[row * 7 : row * 7 + 7])
                    if day[:7] == month[:7]
                ],
                key=row,
                role="row",
                className="grid grid-cols-7",
            )
            for row in range(6)
            if month[:7] in (days[row * 7][:7], days[row * 7 + 6][:7])
        ],
        role="grid",
        aria_label=_calendar_title(month),
        className=merge_classes("flex min-h-[18rem] flex-col gap-0.5 sm:min-h-[16.5rem]", className),
    )


@component
def DateRangePicker(
    value: list,
    on_change: Callable[[list], None],
    label: str = "",
    placeholder: str = "Pick dates",
    ranges: Optional[dict] = None,
    min: str = "",
    max: str = "",
    max_days: int = 0,
    monday_first: bool = False,
    align: str = "left",
    className: str = "",
):
    """Pick a first and a last day: for a report, a stay, a holiday. `value`
    is the two days as ISO strings, `["2026-12-14", "2027-01-01"]`, or `[]`
    for none, and `on_change` receives them the same way::

        days, set_days = state([])
        DateRangePicker(days, on_change=set_days, label="Period", max=date.today().isoformat())

    Ranges with a name come first: "Today", "Last 7 days", "Last 30 days",
    "This month", "Last month" and "This year". `ranges` gives your own in
    their place, `{"Autumn sale": ["2026-09-01", "2026-09-14"]}`, and
    `ranges={}` none. They are cut to `min` and `max`, and the ones longer
    than `max_days` are left out.

    `min` and `max`, ISO strings, keep the days before or after them from
    being picked; `max_days` is the longest a range may be, 0 for any.
    Nothing changes until Apply. Weeks start on Sunday, or Monday with
    `monday_first=True`. `align="right"` opens it from its right edge, for
    one at the right of a page.

    The arrow keys move a day or a week, Home and End to the ends of the
    week, Page Up and Page Down a month; Enter or Space picks the first day
    and then the last, and Escape closes."""
    calendar = unique_id("range")
    today = date.today().isoformat()
    named = _range_within(_range_named(today) if ranges is None else ranges, min, max, max_days)
    begin = value[0] if value else ""
    finish = value[1] if value else ""
    open, set_open = state(False)
    start, set_start = state("")
    end, set_end = state("")
    # The day under the mouse or the keys, which shows where the range would
    # end while its last day is still to pick.
    reached, set_reached = state("")
    month, set_month = state(today[:8] + "01")
    focused, set_focused = state(today)
    until = end if end else reached if start and reached > start else start
    length = _range_days(start, until) if start else 0
    long = max_days > 0 and length > max_days
    name = ([one for one, days in named.items() if days == value] + [""])[0]
    chosen = ([one for one, days in named.items() if days == [start, end]] + ["Custom"])[0]
    wrong = max_days > 0 and len(value) == 2 and _range_days(begin, finish) > max_days

    def show():
        # Both months in view when the range spans two: the last day's second.
        day = begin if begin else max if max and today > max else min if min and today < min else today
        set_start(begin)
        set_end(finish)
        set_reached("")
        set_focused(day)
        set_month(day[:8] + "01")
        set_open(True)
        focus(f"{calendar}-{day}")

    def close():
        set_open(False)
        focus(f"{calendar}-trigger")

    def pick(day):
        if (min and day < min) or (max and day > max):
            return
        set_focused(day)
        if start == "" or end != "":
            set_start(day)
            set_end("")
        elif day < start:
            set_end(start)
            set_start(day)
        else:
            set_end(day)

    def key_down(day, key):
        target = _calendar_target(day, key, monday_first)
        if target:
            set_focused(target)
            set_reached(target)
            if target[:7] != month[:7]:
                set_month(target[:8] + "01")
            focus(f"{calendar}-{target}")
        elif key == "Enter" or key == " ":
            pick(day)

    def take(first, last):
        set_start(first)
        set_end(last)
        set_reached("")
        set_focused(first)
        set_month(first[:8] + "01")

    def apply():
        if start and not long:
            on_change([start, end if end else start])
            close()

    return div(
        span(label, id=f"{calendar}-label", className="text-sm font-medium text-zinc-800 dark:text-zinc-200") if label else None,
        div(
            button(
                Icon("calendar", size="sm", className="shrink-0 text-zinc-500 dark:text-zinc-400"),
                span(
                    name if name else _range_text(begin, finish) if value else placeholder,
                    className="flex-1 truncate "
                    + ("text-zinc-950 dark:text-zinc-50" if value else "text-zinc-500 dark:text-zinc-400"),
                ),
                span(_range_count(_range_days(begin, finish)), className="shrink-0 text-[13px] text-zinc-500 dark:text-zinc-400 tabular-nums max-[22rem]:hidden")
                if value and not name
                else None,
                id=f"{calendar}-trigger",
                type="button",
                aria_haspopup="dialog",
                aria_expanded="true" if open else "false",
                aria_labelledby=f"{calendar}-label {calendar}-trigger" if label else None,
                aria_describedby=f"{calendar}-wrong" if wrong else None,
                on_click=lambda: close() if open else show(),
                className="flex h-10 w-full cursor-pointer items-center gap-2.5 rounded-lg bg-white dark:bg-zinc-900 pl-3 text-left text-sm "
                "shadow-[0_1px_2px_rgb(24_24_27/0.05)] ring-1 ring-inset transition duration-150 forced-colors:border "
                + ACCENT_RING
                + (" pr-10" if value else " pr-3")
                + (
                    " ring-red-400 dark:ring-red-500/70"
                    if wrong
                    else " ring-accent outline-4 outline-accent/10"
                    if open
                    else " ring-zinc-950/12 dark:ring-white/[0.17] hover:ring-zinc-950/20 dark:hover:ring-white/[0.28]"
                ),
            ),
            button(
                Icon("x", size="sm"),
                type="button",
                aria_label="Clear the dates",
                on_click=lambda: (on_change([]), set_open(False), focus(f"{calendar}-trigger")),
                className="absolute right-1.5 grid size-7 cursor-pointer place-items-center rounded-md text-zinc-500 dark:text-zinc-400 "
                "transition-colors hover:bg-zinc-950/5 dark:hover:bg-white/10 hover:text-zinc-900 dark:hover:text-zinc-100 " + ACCENT_RING,
            )
            if value
            else None,
            className="relative flex items-center",
        ),
        p(f"Pick {_range_count(max_days)} or fewer.", id=f"{calendar}-wrong", className="text-[13px] text-red-600 dark:text-red-400")
        if wrong
        else None,
        div(on_click=lambda: set_open(False), className="fixed inset-0 z-40") if open else None,
        div(
            div(
                [
                    button(
                        one,
                        key=one,
                        type="button",
                        aria_pressed="true" if one == chosen else "false",
                        on_click=lambda: take(named[one][0], named[one][1]) if one in named else (set_start(""), set_end(""), focus(f"{calendar}-{focused}")),
                        className="h-8 shrink-0 cursor-pointer rounded-full px-3.5 text-[13px] font-medium whitespace-nowrap transition-colors "
                        "duration-100 ring-1 ring-inset sm:rounded-lg sm:px-3 sm:text-left sm:ring-0 forced-colors:border "
                        + ACCENT_RING
                        + (
                            " bg-accent text-accent-contrast ring-accent sm:bg-zinc-950/[0.07] sm:text-zinc-950 dark:sm:bg-white/[0.12] dark:sm:text-zinc-50 "
                            "forced-colors:forced-color-adjust-none forced-colors:bg-[color:CanvasText] forced-colors:text-[color:Canvas]"
                            if one == chosen
                            else " text-zinc-700 dark:text-zinc-300 ring-zinc-950/12 dark:ring-white/[0.17] hover:bg-zinc-950/5 dark:hover:bg-white/10"
                        ),
                    )
                    for one in [*named, "Custom"]
                ],
                role="group",
                aria_label="Ranges",
                className="flex gap-1.5 overflow-x-auto p-3 pb-1 [scrollbar-width:none] sm:w-34 sm:shrink-0 sm:flex-col sm:gap-0.5 sm:overflow-visible "
                "sm:border-r sm:border-zinc-950/[0.07] sm:bg-zinc-50 sm:p-2 dark:sm:border-white/10 dark:sm:bg-zinc-950/40",
            )
            if named
            else None,
            div(
                div(
                    button(
                        Icon("chevron-left", size="sm"),
                        type="button",
                        aria_label="Previous month",
                        on_click=lambda: set_month(_calendar_move_months(month, -1)),
                        className="absolute left-3 grid size-8 cursor-pointer place-items-center rounded-lg text-zinc-500 dark:text-zinc-400 transition-colors "
                        "hover:bg-zinc-950/5 dark:hover:bg-white/10 hover:text-zinc-900 dark:hover:text-zinc-100 " + ACCENT_RING,
                    ),
                    span(_calendar_title(month), aria_live="polite", className="flex-1 text-center"),
                    span(_calendar_title(_calendar_move_months(month, 1)), className="flex-1 text-center max-sm:hidden"),
                    button(
                        Icon("chevron-right", size="sm"),
                        type="button",
                        aria_label="Next month",
                        on_click=lambda: set_month(_calendar_move_months(month, 1)),
                        className="absolute right-3 grid size-8 cursor-pointer place-items-center rounded-lg text-zinc-500 dark:text-zinc-400 transition-colors "
                        "hover:bg-zinc-950/5 dark:hover:bg-white/10 hover:text-zinc-900 dark:hover:text-zinc-100 " + ACCENT_RING,
                    ),
                    className="relative flex h-12 items-center text-sm font-semibold text-zinc-950 dark:text-zinc-50 sm:gap-6 sm:px-4",
                ),
                div(
                    [
                        DateRangeMonth(
                            one,
                            start,
                            until if start and until != start else end,
                            on_pick=pick,
                            on_reach=set_reached,
                            on_key=key_down,
                            id=calendar,
                            focused=focused,
                            min=min,
                            max=max,
                            monday_first=monday_first,
                            key=one,
                            className="min-w-0 flex-1" + (" max-sm:hidden" if one != month else ""),
                        )
                        for one in [month, _calendar_move_months(month, 1)]
                    ],
                    className="flex gap-6 px-3 pb-3 sm:px-4",
                ),
                div(
                    p(
                        span("Pick the first day")
                        if not start
                        else span(f"Pick {_range_count(max_days)} or fewer", className="text-red-600 dark:text-red-400")
                        if long
                        else span(
                            span(_range_text(start, until), className="font-medium text-zinc-900 dark:text-zinc-100"),
                            f" · {_range_count(length)}" if end else " · pick the last day",
                        ),
                        role="status",
                        className="min-w-0 flex-1 text-[13px] text-zinc-500 dark:text-zinc-400",
                    ),
                    Button("Cancel", variant="secondary", size="sm", on_click=close, className="max-sm:hidden"),
                    Button("Apply", size="sm", disabled=not start or long, on_click=apply, className="max-sm:hidden"),
                    Button(
                        f"Show {_range_count(length)}" if start and not long else "Show",
                        disabled=not start or long,
                        on_click=apply,
                        className="w-full sm:hidden",
                    ),
                    className="flex items-center gap-2 border-t border-zinc-950/[0.07] dark:border-white/10 p-3 max-sm:flex-col max-sm:items-stretch sm:pl-5",
                ),
                className="min-w-0 flex-1",
            ),
            role="dialog",
            aria_label=f"Choose {label.lower() if label else 'the dates'}",
            on_keydown=lambda key: close() if key == "Escape" else None,
            className="absolute top-full z-50 mt-2 w-full overflow-hidden rounded-2xl bg-white dark:bg-zinc-900 ring-1 ring-zinc-950/[0.08] "
            "dark:ring-white/[0.11] forced-colors:border shadow-[0_2px_6px_rgb(24_24_27/0.05),0_16px_40px_-12px_rgb(24_24_27/0.25)] "
            "transition duration-200 ease-[cubic-bezier(.34,1.56,.64,1)] starting:-translate-y-1 starting:scale-95 starting:opacity-0 "
            "motion-reduce:transition-none sm:flex "
            + ("sm:w-[44rem] " if named else "sm:w-[35rem] ")
            + ("right-0 origin-top-right" if align == "right" else "left-0 origin-top-left"),
        )
        if open
        else None,
        className=merge_classes("relative flex w-full min-w-0 flex-col gap-1.5 sm:w-80", className),
    )
