from __future__ import annotations

from datetime import date, timedelta
from typing import Callable, Optional

from spidder import button, circle, component, div, focus, merge_classes, path, span, state, svg, unique_id

from .button import Button
from .styles import SURFACE
from .table import Table

# Each series' colour, by its place: the first in the accent, the second in grey behind it, as a
# period before is drawn, then orange and aqua. That order is colour-blind safe, and a series keeps
# its colour when others are added or taken away.
_CHART_STROKES = ["stroke-accent", "stroke-zinc-400 dark:stroke-zinc-500", "stroke-[#f47230] dark:stroke-[#e76624]", "stroke-[#00b894] dark:stroke-[#00a888]"]
_CHART_FILLS = ["bg-accent", "bg-zinc-400 dark:bg-zinc-500", "bg-[#f47230] dark:bg-[#e76624]", "bg-[#00b894] dark:bg-[#00a888]"]

# The parts of a whole, in the tested colour-blind-safe order: blue, orange, aqua and yellow, then
# magenta and green. Parts past the last fold into "Other", in grey.
_CHART_PARTS = ["bg-[#257de0] dark:bg-[#338ced]", "bg-[#f47230] dark:bg-[#e76624]", "bg-[#00b894] dark:bg-[#00a888]", "bg-[#f2a600] dark:bg-[#d28e05]", "bg-[#ee7fac] dark:bg-[#e24d8b]", "bg-[#008a17] dark:bg-[#0aac23]"]
# The y axis's labels sit in a column this wide, left of the plot.
_CHART_GUTTER = 52


def _chart_number(value: float, prefix: str = "", suffix: str = "", decimals: Optional[int] = None) -> str:
    """A value as the tooltip and the table show it: $1,234 or 12.5%. With
    `decimals` not given, whole numbers show none and others show two."""
    size = abs(value)
    if decimals is None:
        digits = f"{int(size):,}" if size == int(size) else f"{size:,.2f}"
    elif decimals <= 0:
        digits = f"{size:,.0f}"
    elif decimals == 1:
        digits = f"{size:,.1f}"
    elif decimals == 2:
        digits = f"{size:,.2f}"
    else:
        digits = f"{size:,.3f}"
    return ("-" if value < 0 else "") + prefix + digits + suffix


def _chart_compact(value: float, prefix: str = "", suffix: str = "") -> str:
    """A value as the y axis and a bar's label show it: $150k, 1.2M, 40%."""
    size = abs(value)
    digits = str(int(size)) if size == int(size) else str(round(size, 2))
    for unit, letter in [(1_000_000_000, "B"), (1_000_000, "M"), (1_000, "k")]:
        if size >= unit:
            count = size / unit
            digits = (f"{int(count)}" if count == int(count) else f"{count:.1f}") + letter
            break
    return ("-" if value < 0 else "") + prefix + digits + suffix


def _chart_ticks(low: float, high: float) -> list:
    """About five round values from below `low` to above `high`, a round
    step apart: 0, 50k, 100k, 150k. The first and last are the axis's ends."""
    if high <= low:
        high = low + 1 if low >= 0 else low + abs(low)
        low = min(low, 0)
    rough = (high - low) / 4
    # The step: 1, 2, 2.5 or 5 times a power of ten, the smallest that keeps
    # it to about four steps.
    scale = 1.0
    while scale * 10 <= rough:
        scale *= 10
    while scale > rough:
        scale /= 10
    step = scale * 10
    for times in [1, 2, 2.5, 5]:
        if scale * times >= rough:
            step = scale * times
            break
    first = (low // step) * step
    last = -((-high) // step) * step
    return [round(first + step * n, 9) for n in range(int(round((last - first) / step)) + 1)]


def _chart_shift(at: float) -> str:
    """How far a label is moved back from its point, `at` across the plot
    (0 to 1), so it stays inside: centred in the middle, flush with the point
    near either edge."""
    return "translateX(-6px)" if at < 0.15 else "translateX(calc(-100% + 6px))" if at > 0.85 else "translateX(-50%)"


def _chart_y(value: float, low: float, high: float, height: int) -> float:
    """Where `value` sits, in pixels from the plot's top: `high` at the top,
    `low` at the bottom."""
    return height - (value - low) / (high - low) * height


@component
def _ChartAxis(ticks: list, height: int, prefix: str = "", suffix: str = ""):
    """The y axis: a hairline and a label at each tick."""
    low, high = ticks[0], ticks[-1]
    return div(
        aria_hidden="true",
        style=f"position: absolute; left: 0; right: 0; top: 0; height: {height}px",
        children=[
            div(
                key=str(tick),
                style=f"position: absolute; left: 0; right: 0; top: {round(_chart_y(tick, low, high, height), 1)}px",
                children=[
                    div(
                        style=f"position: absolute; left: {_CHART_GUTTER}px; right: 0; top: 0; height: 1px",
                        className="bg-zinc-950/[0.06] dark:bg-white/[0.07] forced-colors:bg-[GrayText]",
                    ),
                    span(
                        _chart_compact(tick, prefix, suffix),
                        style=f"position: absolute; left: 0; width: {_CHART_GUTTER - 8}px; top: -0.6em; text-align: right",
                        className="text-[11px] leading-none text-zinc-500 dark:text-zinc-400 tabular-nums",
                    ),
                ],
            )
            for tick in ticks
        ],
    )


@component
def _ChartXLabels(labels: list, height: int, every: int, fit: bool = False):
    """The x axis's labels, under the plot: every `every`-th one back from the
    last, so they don't crowd, and half of those in a narrow chart, unless
    `fit` keeps them all, wrapping a long one onto a second line. Each stays
    inside the plot, and no wider than its own place, cut short with an
    ellipsis unless it's kept."""
    count = len(labels)
    shown = (count + every - 1) // every
    return div(
        aria_hidden="true",
        style=f"position: absolute; left: {_CHART_GUTTER}px; right: 0; top: {height + 8}px; height: 16px",
        children=[
            span(
                labels[i],
                key=str(i),
                style=f"position: absolute; left: {(i + 0.5) * 100 / count}%; top: 0; "
                + (
                    # Kept: a name wraps onto a second line, centred under its bar, rather than being cut.
                    f"width: max-content; max-width: calc({round(every * 100 / count, 3)}% - 4px); white-space: normal; text-align: center; line-height: 1.2; "
                    + f"transform: {'translateX(-50%)' if count <= 6 else _chart_shift((i + 0.5) / count)}"
                    if fit
                    else f"white-space: nowrap; transform: {_chart_shift((i + 0.5) / count)}; "
                    + f"max-width: calc({round(every * 100 / count, 3)}% - 4px); overflow: hidden; text-overflow: ellipsis"
                ),
                # Every other label hides in a narrow chart, so they don't run into each other: under
                # 28rem when there are more than four, and under 20rem when there are more than two.
                className="text-[11px] leading-none text-zinc-500 dark:text-zinc-400"
                + (
                    (" @max-md:hidden" if shown > 4 else " @max-xs:hidden" if shown > 2 else "")
                    if ((count - 1 - i) // every) % 2 == 1 and not fit
                    else ""
                ),
            )
            for i in range(count)
            # Counted back from the last point, so the latest one is always named.
            if (count - 1 - i) % every == 0
        ],
    )


@component
def _ChartHeader(names: list, showing_table: bool, on_toggle: Callable[[], None], fills: list = None, toggle: str = "", clearable: bool = False, on_clear: Callable[[], None] = None, title: str = ""):
    """A legend, for two series or more, and the button that swaps the chart
    for a table of its numbers. `toggle` is that button's id. A chart with
    something picked is `clearable`: it gets a Clear button too."""
    return div(
        # Under a title, the highest bar's value needs some room.
        className="flex min-h-7 items-center justify-between gap-3" + (" mb-2" if title else ""),
        children=[
            span(title, className="min-w-0 text-sm font-semibold text-zinc-900 dark:text-zinc-100") if title else None,
            div(
                className="flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-zinc-600 dark:text-zinc-400",
                children=[
                    span(
                        key=name,
                        className="inline-flex items-center gap-1.5",
                        children=[
                            span(aria_hidden="true", className="size-2.5 rounded-[3px] " + (fills[i] if fills else _CHART_FILLS[i])),
                            span(name),
                        ],
                    )
                    for i, name in enumerate(names)
                    if len(names) > 1
                ],
            ),
            # In a div of its own: a className for the button would bring merge_classes to every app with a chart.
            div(className="ml-auto", children=[Button("Clear", variant="ghost", size="sm", on_click=on_clear)]) if clearable else None,
            # Its label says what it shows next, so it needs no pressed state.
            Button("Chart" if showing_table else "Table", variant="ghost", size="sm", on_click=on_toggle, id=toggle),
        ],
    )


@component
def _ChartTable(rows: list, x: str, keys: list, names: list, label: str, prefix: str = "", suffix: str = "", decimals: Optional[int] = None):
    """The chart's numbers as a table: one row per point, one column per series."""
    return Table(
        [{"key": "_x", "label": x.replace("_", " ").capitalize(), "sortable": False}]
        + [{"key": f"_{i}", "label": name, "align": "right", "sortable": False} for i, name in enumerate(names)],
        [
            {
                name: value
                for name, value in [("_x", str(row[x]))]
                + [(f"_{i}", _chart_number(row[key], prefix, suffix, decimals)) for i, key in enumerate(keys)]
            }
            for row in rows
        ],
        label=label,
    )


def _chart_said(row: dict, x: str, keys: list, names: list, prefix: str = "", suffix: str = "", decimals: Optional[int] = None) -> str:
    """One point in words, for the tooltip's screen-reader twin: "Dec 5: This
    period $5,120, The 30 days before $3,730"."""
    values = [_chart_number(row[key], prefix, suffix, decimals) for key in keys]
    if len(keys) == 1:
        return f"{row[x]}: {values[0]}"
    return f"{row[x]}: " + ", ".join([f"{name} {value}" for name, value in zip(names, values)])


def _chart_move(key: str, active: int, count: int) -> int:
    """Where the arrow keys, Home and End take the active point."""
    if key == "ArrowRight" or key == "ArrowDown":
        return min(active + 1, count - 1)
    if key == "ArrowLeft" or key == "ArrowUp":
        return max(active - 1, 0) if active >= 0 else count - 1
    if key == "Home":
        return 0
    if key == "End":
        return count - 1
    return active


@component
def _ChartTooltip(
    row: dict,
    x: str,
    keys: list,
    names: list,
    at: float,
    top: float,
    prefix: str = "",
    suffix: str = "",
    decimals: Optional[int] = None,
    fills: list = None,
    total: str = "",
):
    """The values of the point under the pointer or the focus, beside it: on
    its right, or on its left in the plot's right half. A stack adds its
    `total`."""
    side = f"left: calc({at}% + 14px)" if at < 60 else f"right: calc({100 - at}% + 14px)"
    return div(
        aria_hidden="true",
        style=f"position: absolute; {side}; top: {max(top, 0)}px; z-index: 10; pointer-events: none",
        className="min-w-36 rounded-xl px-3 py-2 text-xs " + SURFACE,
        children=[
            div(str(row[x]), className="mb-1 font-semibold text-zinc-900 dark:text-zinc-100"),
        ]
        + [
            div(
                key=key,
                className="flex items-center gap-2 text-zinc-600 dark:text-zinc-400",
                children=[
                    span(aria_hidden="true", className="size-2 shrink-0 rounded-[2px] " + (fills[i] if fills else _CHART_FILLS[i])),
                    span(names[i], className="mr-3") if len(keys) > 1 else None,
                    # A value already in words (a share, "45%") shows as it is.
                    span(
                        row[key] if isinstance(row[key], str) else _chart_number(row[key], prefix, suffix, decimals),
                        className="ml-auto font-semibold text-zinc-900 dark:text-zinc-100 tabular-nums",
                    ),
                ],
            )
            for i, key in enumerate(keys)
        ]
        + [
            div(
                className="mt-1 flex items-center gap-2 border-t border-zinc-950/[0.06] dark:border-white/10 pt-1 text-zinc-600 dark:text-zinc-400",
                children=[span("Total", className="mr-3"), span(total, className="ml-auto font-semibold text-zinc-900 dark:text-zinc-100 tabular-nums")],
            )
            if total
            else None
        ],
    )


def _chart_total(row: dict, keys: list, stacked: bool) -> float:
    """What a row's bar measures: its parts added up, in a stack, or else
    its first series."""
    return sum([max(row[key], 0) for key in keys]) if stacked else row[keys[0]]


# A bar across is this many pixels thick, or each of a group's, with 2 pixels between.
_CHART_ACROSS = 20
_CHART_ACROSS_GROUPED = 12


def _chart_bar(i: int, j: int, row: dict, keys: list, stacked: bool, horizontal: bool, count: int, low: float, high: float, height: int) -> dict:
    """Where the `j`th series of row `i` is drawn, as a style: from zero to
    its value, or in a stack, from the parts under it to its own end, a gap
    of 2 pixels after them. Its end away from zero is rounded."""
    value = max(row[keys[j]], 0) if stacked else row[keys[j]]
    start = sum([max(row[key], 0) for key in keys[:j]]) if stacked else 0
    end = start + value
    near = (min(start, end) - low) / (high - low)
    far = (max(start, end) - low) / (high - low)
    covered = stacked and sum([max(row[key], 0) for key in keys[j + 1 :]]) > 0
    gap = 2 if stacked and start > 0 else 0
    group = 1 if stacked else len(keys)
    if horizontal:
        thick = _CHART_ACROSS if group == 1 else _CHART_ACROSS_GROUPED
        radius = "0" if covered else ("0 4px 4px 0" if value >= 0 else "4px 0 0 4px")
        return {
            "key": f"{i}-{j}",
            "row": i,
            "series": j,
            "style": f"position: absolute; left: calc({round(near * 100, 3)}% + {gap}px); width: max(calc({round((far - near) * 100, 3)}% - {gap}px), {0 if value == 0 else 1}px); "
            + f"top: {0 if group == 1 else j * (thick + 2)}px; height: {thick}px; border-radius: {radius}",
        }
    width = f"min(24px, {round(60 / (count * group), 3)}%)"
    place = (
        f"left: {round((i + 0.5) * 100 / count, 3)}%; width: {width}; transform: translateX(-50%)"
        if group == 1
        else f"left: calc({round((i + 0.5) * 100 / count, 3)}% + {j - group / 2} * ({width} + 2px)); width: {width}"
    )
    radius = "0" if covered else ("4px 4px 0 0" if value >= 0 else "0 0 4px 4px")
    size = (far - near) * height - gap
    return {
        "key": f"{i}-{j}",
        "row": i,
        "series": j,
        "style": f"position: absolute; {place}; top: {round(height - far * height, 2)}px; "
        + f"height: {round(max(size, 0) if stacked else max(size, 1), 2)}px; border-radius: {radius}",
    }


@component
def _ChartPicks(ids: str, said: list, chosen: list, active: int, line: int, on_point: Callable[[int], None], on_press: Callable[[int], None]):
    """A button over each bar, as wide as its column, or over each row of
    `line` pixels when the bars go across. Tab comes to one of them, and the
    arrow keys go on from there."""
    stop = active if active >= 0 else chosen[0] if chosen else 0
    return div(
        children=[
            button(
                key=str(i),
                id=f"{ids}-{i}",
                type="button",
                aria_label=words,
                aria_pressed="true" if i in chosen else "false",
                tabindex="0" if i == stop else "-1",
                on_mouseenter=lambda: on_point(i),
                on_focus=lambda: on_point(i),
                on_click=lambda: on_press(i),
                style="position: absolute; "
                + (f"left: 0; right: 0; top: {i * line}px; height: {line}px" if line else f"left: {i * 100 / len(said)}%; width: {100 / len(said)}%; top: 0; bottom: 0"),
                className="cursor-pointer rounded-sm outline-none focus-visible:outline-2 focus-visible:outline-accent/50",
            )
            for i, words in enumerate(said)
        ],
    )


@component
def BarChart(
    rows: list,
    x: str,
    y,
    names: list = None,
    stacked: bool = False,
    horizontal: bool = False,
    sort: bool = False,
    prefix: str = "",
    suffix: str = "",
    decimals: Optional[int] = None,
    label: str = "",
    height: int = 240,
    empty: str = "No data yet",
    className: str = "",
    picked: list = None,
    on_pick: Callable[[list], None] = None,
    title: str = "",
):
    """A bar chart: a bar per row, from zero to `row[y]`, named by `row[x]`::

        BarChart(months, x="month", y="revenue", label="Revenue per month", prefix="$")

    `rows` is a list of dicts, as `Table` takes them. Bars grow from zero, so
    their sizes compare honestly; a negative value goes the other way. The
    highest one shows its value.

    `y` can be a list of keys, for several series:

    - side by side, up to four: the first in the accent, the second in grey
      beside it, as a period before is, then orange and aqua;
    - `stacked=True`, up to six, one on another in each bar, from zero, as
      parts of its whole: blue, orange, aqua, yellow, magenta and green, a
      colour-blind-safe order, with a 2-pixel gap between parts. Values are
      zero or more; a negative one counts as zero. The highest total shows.

    `names` are the series' names, for the legend, the tooltip and the table
    (the keys, if not given); two series or more get a legend.

    `horizontal=True` draws the bars across, a row each, with `row[x]` on its
    left and its value at its right (a stack's total), for ranking items with
    long names. `height` doesn't apply to it: each row is as tall as its bar.
    `sort=True` puts the largest first, by value or by total.

    `prefix` and `suffix` go round every value: `prefix="$"` reads $128,500
    in the tooltip and the table, and $150k on the axis; `suffix="%"` reads
    40%. `decimals` is how many places a value shows; not given, whole
    numbers show none and others two.

    `label` names the chart for screen readers and the table, e.g. "Revenue
    per month". `height` is the plot's height in pixels; the width is the
    container's. With no rows it shows `empty`. `title` is shown above the
    bars, in line with the buttons, and names the chart if `label` doesn't.

    `on_pick` lets people press a bar, to show what is behind it. It is given
    the list of what is picked, by `row[x]`, and `picked` is that list::

        cities, set_cities = state([])

        BarChart(rows, x="city", y="sales", picked=cities, on_pick=set_cities)
        Table(columns, [one for one in orders if one["city"] in cities or not cities])

    The other bars fade. Pressing the picked bar again, or Clear, gives an
    empty list. The bars are then buttons: the arrow keys go from one to the
    next, and Enter or Space presses it.

    Hovering or tapping a bar shows its values. The plot takes the focus,
    and the arrow keys, Home and End move from bar to bar, each said by
    screen readers. The Table button shows the same numbers as a table."""
    active, set_active = state(-1)
    showing_table, set_showing_table = state(False)
    keys = (y if isinstance(y, list) else [y])[: 6 if stacked else 4]
    titles = names if names else [key.replace("_", " ").capitalize() for key in keys]
    ordered = sorted(rows, key=lambda row: _chart_total(row, keys, stacked), reverse=True) if sort else rows
    count = len(ordered)
    fills = _CHART_PARTS if stacked else _CHART_FILLS
    totals = [_chart_total(row, keys, stacked) for row in ordered]
    values = totals if stacked else [row[key] for row in ordered for key in keys]
    ticks = _chart_ticks(min(0, min(values, default=0)), max(0, max(values, default=0)))
    low, high = ticks[0], ticks[-1]
    pressable = True if on_pick else False
    # The picked bars, by their place. The value on show is the highest one's, of these if there are any.
    chosen = [i for i, row in enumerate(ordered) if row[x] in (picked or [])]
    highest = max(chosen or range(count), key=lambda i: totals[i]) if count else 0
    ids = unique_id("bars")

    def faded(i: int) -> bool:
        return active != i and (i not in chosen if chosen else active >= 0)

    def move(key: str):
        to = _chart_move(key, active, count)
        if to != active:
            set_active(to)
            if pressable:
                focus(f"{ids}-{to}")

    def press(i: int):
        # Where a tap doesn't focus the bar, it still shows its values.
        set_active(i)
        on_pick([] if chosen == [i] else [ordered[i][x]])

    def clear():
        on_pick([])
        # The button that did this goes.
        focus(f"{ids}-table")

    every = 1 if count <= 8 else (count + 5) // 6
    group = 1 if stacked else len(keys)
    marks = [
        _chart_bar(i, j, row, keys, stacked, horizontal, count, low, high, height)
        for i, row in enumerate(ordered)
        for j in range(len(keys))
    ]
    # A bar across: its row's height, and the track its bars sit in.
    track = _CHART_ACROSS if group == 1 else group * _CHART_ACROSS_GROUPED + (group - 1) * 2
    line = track + 14
    noun = "bars" if group == 1 else "groups of bars"
    keys_do = "The arrow keys go from one to the next, and Enter picks it." if pressable else "The arrow keys read each one."
    name = label or title
    named = f"{name}: {count} {noun}. {keys_do}" if name else f"{count} {noun}. {keys_do}"
    summed = stacked and len(keys) > 1
    shown_total = _chart_number(totals[active], prefix, suffix, decimals) if summed and active >= 0 else ""
    # Each bar in words, for screen readers.
    said = [
        _chart_said(row, x, keys, titles, prefix, suffix, decimals) + (f", total {_chart_number(totals[i], prefix, suffix, decimals)}" if summed else "")
        for i, row in enumerate(ordered)
    ]
    return (
        div(
            className=merge_classes("rounded-2xl px-5 py-10 text-center text-sm text-zinc-500 dark:text-zinc-400 " + SURFACE, className),
            children=[span(empty)],
        )
        if not count
        else div(
            className=merge_classes("@container flex w-full flex-col gap-2", className),
            children=[
                _ChartHeader(
                    titles,
                    showing_table,
                    lambda: set_showing_table(not showing_table),
                    fills,
                    f"{ids}-table" if pressable else "",
                    pressable and bool(picked),
                    clear,
                    title,
                ),
                _ChartTable(ordered, x, keys, titles, name, prefix, suffix, decimals)
                if showing_table
                # Bars across: a row each, its name, its bars and its value.
                else div(
                    role="group",
                    aria_label=named,
                    tabindex="-1" if pressable else "0",
                    on_keydown=move,
                    on_focus=lambda: set_active(0) if active < 0 else None,
                    # Not on_mouseleave, here and in the charts below: phones send one right after a
                    # tap, and the value would only flash. A tap gives the plot focus, and one
                    # elsewhere takes it.
                    on_pointerleave=lambda: set_active(-1),
                    on_focusout=lambda: set_active(-1),
                    style="position: relative",
                    className="rounded-sm focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-accent/50",
                    children=[
                        div(
                            key=str(i),
                            aria_hidden="true",
                            on_mouseenter=lambda: set_active(i),
                            on_click=lambda: set_active(i),
                            style=f"display: grid; grid-template-columns: minmax(3rem, min(9rem, 30%)) minmax(0, 1fr) auto; align-items: center; column-gap: 12px; height: {line}px",
                            className="transition-opacity " + ("opacity-45" if not chosen and faded(i) else ""),
                            children=[
                                span(str(row[x]), className="truncate text-sm " + ("text-zinc-500 dark:text-zinc-400" if chosen and faded(i) else "text-zinc-700 dark:text-zinc-300")),
                                div(
                                    style=f"position: relative; height: {track}px",
                                    # What isn't picked stays easy to read: only its bar fades.
                                    className="transition-opacity " + ("opacity-45" if chosen and faded(i) else ""),
                                    children=[
                                        div(key=mark["key"], style=mark["style"], className="forced-colors:bg-[CanvasText] " + fills[mark["series"]])
                                        for mark in marks
                                        if mark["row"] == i
                                    ],
                                ),
                                span(
                                    _chart_number(totals[i], prefix, suffix, decimals),
                                    className="text-right text-sm font-semibold tabular-nums " + ("text-zinc-500 dark:text-zinc-400" if chosen and faded(i) else "text-zinc-900 dark:text-zinc-100"),
                                ),
                            ],
                        )
                        for i, row in enumerate(ordered)
                    ]
                    + [_ChartPicks(ids, said, chosen, active, line, set_active, press) if pressable else None]
                    + [
                        _ChartTooltip(ordered[active], x, keys, titles, 99, active * line + line - 4, prefix, suffix, decimals, fills, shown_total)
                        if active >= 0
                        else None
                    ],
                )
                if horizontal
                # Bars upright: an axis, the bars, and the names under them.
                else div(
                    style=f"position: relative; height: {height + 28}px",
                    children=[
                        _ChartAxis(ticks, height, prefix, suffix),
                        div(
                            role="group",
                            aria_label=named,
                            tabindex="-1" if pressable else "0",
                            on_keydown=move,
                            on_focus=lambda: set_active(0) if active < 0 else None,
                            on_pointerleave=lambda: set_active(-1),
                            on_focusout=lambda: set_active(-1),
                            style=f"position: absolute; left: {_CHART_GUTTER}px; right: 0; top: 0; height: {height}px",
                            className="rounded-sm focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-accent/50",
                            children=[
                                div(
                                    key=mark["key"],
                                    aria_hidden="true",
                                    style=mark["style"],
                                    className="transition-opacity forced-colors:bg-[CanvasText] "
                                    + fills[mark["series"]]
                                    + (" opacity-45" if faded(mark["row"]) else ""),
                                )
                                for mark in marks
                            ]
                            + [
                                span(
                                    _chart_compact(totals[highest], prefix, suffix),
                                    aria_hidden="true",
                                    style=(
                                        f"position: absolute; top: {round(_chart_y(totals[highest], low, high, height), 1) - 18}px; white-space: nowrap; "
                                        + (
                                            f"left: {(highest + 0.5) * 100 / count}%; transform: {_chart_shift((highest + 0.5) / count)}"
                                            if group == 1
                                            else f"left: calc({(highest + 0.5) * 100 / count}% - {group / 2} * (min(24px, {round(60 / (count * group), 3)}%) + 2px) + min(12px, {round(30 / (count * group), 3)}%)); transform: {_chart_shift((highest + 0.5) / count)}"
                                        )
                                    ),
                                    className="text-xs font-semibold text-zinc-900 dark:text-zinc-100 tabular-nums",
                                )
                                if totals[highest] > 0 and active < 0
                                else None
                            ]
                            # Where the pointer finds each bar: its whole column, not only the bar.
                            + [
                                div(
                                    key=f"hit-{i}",
                                    aria_hidden="true",
                                    on_mouseenter=lambda: set_active(i),
                                    on_click=lambda: set_active(i),
                                    style=f"position: absolute; left: {i * 100 / count}%; width: {100 / count}%; top: 0; bottom: 0",
                                )
                                for i in range(count)
                                if not pressable
                            ]
                            + [_ChartPicks(ids, said, chosen, active, 0, set_active, press) if pressable else None]
                            + [
                                _ChartTooltip(
                                    ordered[active],
                                    x,
                                    keys,
                                    titles,
                                    (active + 0.5) * 100 / count,
                                    round(_chart_y(max([totals[active]] + [ordered[active][key] for key in keys], default=0), low, high, height), 1) - 12,
                                    prefix,
                                    suffix,
                                    decimals,
                                    fills,
                                    shown_total,
                                )
                                if active >= 0
                                else None
                            ],
                        ),
                        _ChartXLabels([str(row[x]) for row in ordered], height, every),
                    ],
                ),
                # What the tooltip shows, said by screen readers as the arrow keys move. A bar
                # that can be pressed says it itself.
                div(
                    said[active] if active >= 0 and not showing_table and not pressable else "",
                    aria_live="polite",
                    className="sr-only",
                ),
            ],
        )
    )


@component
def _LineView(
    rows: list,
    x: str,
    keys: list,
    titles: list,
    zero: bool,
    area: bool,
    prefix: str,
    suffix: str,
    decimals: Optional[int],
    label: str,
    height: int,
    empty: str,
    className: str,
):
    """What LineChart and AreaChart draw: a line per key, and for an area,
    the accent under its one line down to zero and its latest value."""
    active, set_active = state(-1)
    showing_table, set_showing_table = state(False)
    count = len(rows)
    values = [row[key] for row in rows for key in keys]
    ticks = _chart_ticks(min(0, min(values, default=0)) if zero else min(values, default=0), max(values, default=0))
    low, high = ticks[0], ticks[-1]
    every = 1 if count <= 8 else (count + 5) // 6
    # Each point's place across the plot, as a share of its width: the
    # middle of its column, so the lines and the hover columns line up.
    across = [(i + 0.5) / count for i in range(count)]
    # Each line as an SVG path, 1000 wide and `height` tall.
    lines = [
        "M" + " L".join([f"{round(across[i] * 1000, 2)},{round(_chart_y(row[key], low, high, height), 2)}" for i, row in enumerate(rows)])
        for key in keys
    ]
    base = round(min(max(_chart_y(0, low, high, height), 0), height), 2)
    last = rows[count - 1][keys[0]] if count else 0
    # An area's latest value goes below its dot when the line comes down to it, so the two don't cross.
    under = count > 1 and rows[count - 2][keys[0]] > last
    return (
        div(
            className=merge_classes("rounded-2xl px-5 py-10 text-center text-sm text-zinc-500 dark:text-zinc-400 " + SURFACE, className),
            children=[span(empty)],
        )
        if not count
        else div(
            className=merge_classes("@container flex w-full flex-col gap-2", className),
            children=[
                _ChartHeader(titles, showing_table, lambda: set_showing_table(not showing_table)),
                _ChartTable(rows, x, keys, titles, label, prefix, suffix, decimals)
                if showing_table
                else div(
                    style=f"position: relative; height: {height + 28}px",
                    children=[
                        _ChartAxis(ticks, height, prefix, suffix),
                        div(
                            role="group",
                            aria_label=f"{label}: {count} points. The arrow keys read each one." if label else f"{count} points. The arrow keys read each one.",
                            tabindex="0",
                            on_keydown=lambda key: set_active(_chart_move(key, active, count)),
                            on_focus=lambda: set_active(0) if active < 0 else None,
                            on_pointerleave=lambda: set_active(-1),
                            on_focusout=lambda: set_active(-1),
                            style=f"position: absolute; left: {_CHART_GUTTER}px; right: 0; top: 0; height: {height}px",
                            className="rounded-sm focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-accent/50",
                            children=[
                                # The line down through the active point.
                                div(
                                    aria_hidden="true",
                                    style=f"position: absolute; left: {across[active] * 100}%; top: 0; bottom: 0; width: 1px",
                                    className="bg-zinc-300 dark:bg-zinc-600 forced-colors:bg-[GrayText]",
                                )
                                if active >= 0
                                else None,
                                # The lines, stretched to the plot's width: their
                                # strokes stay 2 pixels however wide it is.
                                svg(
                                    aria_hidden="true",
                                    view_box=f"0 0 1000 {height}",
                                    preserve_aspect_ratio="none",
                                    style="position: absolute; inset: 0; width: 100%; height: 100%; overflow: visible",
                                    children=[
                                        # The area: the accent at a tenth of its strength, under the line to zero.
                                        path(
                                            d=f"{lines[0]} L{round(across[count - 1] * 1000, 2)},{base} L{round(across[0] * 1000, 2)},{base} Z",
                                            fill="currentColor",
                                            fill_opacity="0.1",
                                            className="fill-accent forced-colors:hidden",
                                        )
                                        if area
                                        else None
                                    ]
                                    + [
                                        path(
                                            key=str(s),
                                            d=lines[s],
                                            fill="none",
                                            stroke="currentColor",
                                            stroke_width="2",
                                            stroke_linejoin="round",
                                            stroke_linecap="round",
                                            vector_effect="non-scaling-stroke",
                                            className=_CHART_STROKES[s] + " forced-colors:stroke-[CanvasText]",
                                        )
                                        # The first line last, so it's drawn on top.
                                        for s in reversed(range(len(keys)))
                                    ],
                                ),
                            ]
                            # An area's latest value: a dot at the end of its line, and the value above it.
                            + [
                                div(
                                    aria_hidden="true",
                                    style=f"position: absolute; left: {across[count - 1] * 100}%; top: {round(_chart_y(last, low, high, height), 1)}px; width: 8px; height: 8px; transform: translate(-50%, -50%); border-radius: 9999px",
                                    className="bg-accent ring-2 ring-white dark:ring-zinc-900 forced-colors:bg-[CanvasText]",
                                )
                                if area and active < 0
                                else None,
                                span(
                                    _chart_number(last, prefix, suffix, decimals),
                                    aria_hidden="true",
                                    style=f"position: absolute; left: {across[count - 1] * 100}%; top: {round(_chart_y(last, low, high, height), 1) + (10 if under else -24)}px; transform: {_chart_shift(across[count - 1])}; white-space: nowrap",
                                    className="text-xs font-semibold text-zinc-900 dark:text-zinc-100 tabular-nums",
                                )
                                if area and active < 0
                                else None,
                            ]
                            # A dot on each line at the active point, ringed in white.
                            + [
                                div(
                                    key=f"dot-{key}",
                                    aria_hidden="true",
                                    style=f"position: absolute; left: {across[active] * 100}%; top: {round(_chart_y(rows[active][key], low, high, height), 1)}px; width: 10px; height: 10px; transform: translate(-50%, -50%); border-radius: 9999px",
                                    className=_CHART_FILLS[s] + " ring-2 ring-white dark:ring-zinc-900 forced-colors:bg-[CanvasText]",
                                )
                                for s, key in enumerate(keys)
                                if active >= 0
                            ]
                            # Where the pointer finds each point: its whole column.
                            + [
                                div(
                                    key=f"hit-{i}",
                                    aria_hidden="true",
                                    on_mouseenter=lambda: set_active(i),
                                    on_click=lambda: set_active(i),
                                    style=f"position: absolute; left: {i * 100 / count}%; width: {100 / count}%; top: 0; bottom: 0",
                                )
                                for i in range(count)
                            ]
                            + [
                                _ChartTooltip(rows[active], x, keys, titles, across[active] * 100, 0, prefix, suffix, decimals)
                                if active >= 0
                                else None
                            ],
                        ),
                        _ChartXLabels([str(row[x]) for row in rows], height, every),
                    ],
                ),
                div(
                    _chart_said(rows[active], x, keys, titles, prefix, suffix, decimals) if active >= 0 and not showing_table else "",
                    aria_live="polite",
                    className="sr-only",
                ),
            ],
        )
    )


@component
def LineChart(
    rows: list,
    x: str,
    y,
    names: list = None,
    zero: bool = False,
    prefix: str = "",
    suffix: str = "",
    decimals: Optional[int] = None,
    label: str = "",
    height: int = 240,
    empty: str = "No data yet",
    className: str = "",
):
    """A line chart: a point per row at `row[y]`, with `row[x]` along the
    bottom. `y` is a key, or a list of up to four, one line each::

        LineChart(days, x="day", y=["revenue", "before"],
                  names=["This period", "The 30 days before"],
                  label="Revenue per day", prefix="$")

    `rows` is a list of dicts, as `Table` takes them. The first line is drawn
    in the accent, the second in grey behind it, as a period before is, then
    orange and aqua. A line keeps its colour when others come or go. `names`
    are the lines' names, for the legend and the tooltip (the keys, if not
    given); two lines or more get a legend.

    The y axis spans the values, from a round number under the lowest to one
    over the highest; `zero=True` starts it at zero.

    `prefix` and `suffix` go round every value: `prefix="$"` reads $5,120 in
    the tooltip and the table, and $5k on the axis; `suffix="%"` reads 40%.
    `decimals` is how many places a value shows; not given, whole numbers
    show none and others two.

    `label` names the chart for screen readers and the table, e.g. "Revenue
    per day". `height` is the plot's height in pixels; the width is the
    container's. With no rows it shows `empty`.

    Hovering or tapping shows the nearest point's values, with a line down
    through them. The plot takes the focus, and the arrow keys, Home and End
    move from point to point, each said by screen readers. The Table button
    shows the same numbers as a table."""
    keys = (y if isinstance(y, list) else [y])[:4]
    return _LineView(
        rows,
        x,
        keys,
        names if names else [key.replace("_", " ").capitalize() for key in keys],
        zero,
        False,
        prefix,
        suffix,
        decimals,
        label,
        height,
        empty,
        className,
    )


@component
def AreaChart(
    rows: list,
    x: str,
    y: str,
    prefix: str = "",
    suffix: str = "",
    decimals: Optional[int] = None,
    label: str = "",
    height: int = 240,
    empty: str = "No data yet",
    className: str = "",
):
    """An area chart: a line through `row[y]` for each row, with `row[x]`
    along the bottom, and the area under it filled down to zero::

        AreaChart(days, x="day", y="revenue", label="Revenue per day", prefix="$")

    `rows` is a list of dicts, as `Table` takes them. The line is in the
    accent, the area under it in the accent at a tenth of its strength, and
    the latest value is labelled at the line's end. The axis starts at zero,
    since the area's size is what it shows: for a trend that shouldn't start
    at zero, or for several series, use `LineChart`.

    `prefix` and `suffix` go round every value: `prefix="$"` reads $4,260 in
    the tooltip and the table, and $4k on the axis; `suffix="%"` reads 40%.
    `decimals` is how many places a value shows; not given, whole numbers
    show none and others two.

    `label` names the chart for screen readers and the table, e.g. "Revenue
    per day". `height` is the plot's height in pixels; the width is the
    container's. With no rows it shows `empty`.

    Hovering or tapping shows the nearest point's value, with a line down
    through it. The plot takes the focus, and the arrow keys, Home and End
    move from point to point, each said by screen readers. The Table button
    shows the same numbers as a table."""
    return _LineView(
        rows,
        x,
        [y],
        [y.replace("_", " ").capitalize()],
        True,
        True,
        prefix,
        suffix,
        decimals,
        label,
        height,
        empty,
        className,
    )


def _chart_percent(change: float) -> str:
    """A change as `Stat` shows it: 3.4%, 20%."""
    size = round(abs(change), 1)
    return (f"{int(size)}" if size == int(size) else f"{size:.1f}") + "%"


@component
def Sparkline(values: list, label: str = "", height: int = 40, className: str = ""):
    """A trend at a glance: a line through `values`, with no axes, and a dot
    at the latest one::

        Sparkline([4400, 4590, 4520, 4670, 5070, 5160, 4260])

    The line is 2 pixels in the accent. It's as wide as its container and
    `height` pixels tall, and stays crisp at any width.

    It's an image to screen readers, named by `label`, e.g. "Revenue this
    week", or by its first and last values if not given: "From 4,400 to
    4,260". A trend whose exact numbers matter belongs in a `LineChart`,
    which has a table of them."""
    count = len(values)
    low, high = min(values, default=0), max(values, default=0)
    if high == low:
        high = low + 1
    # A pixel of room above and below, so the stroke and the dot aren't cut.
    points = [
        (round((i + 0.5) / count * 1000, 2), round(4 + (high - value) / (high - low) * (height - 8), 2))
        for i, value in enumerate(values)
    ]
    return div(
        role="img",
        aria_label=label if label else (f"From {_chart_number(values[0])} to {_chart_number(values[count - 1])}" if count else "No data"),
        style=f"position: relative; width: 100%; height: {height}px",
        className=className,
        children=[
            svg(
                aria_hidden="true",
                view_box=f"0 0 1000 {height}",
                preserve_aspect_ratio="none",
                style="position: absolute; inset: 0; width: 100%; height: 100%; overflow: visible",
                children=[
                    path(
                        d="M" + " L".join([f"{px},{py}" for px, py in points]) if count > 1 else "",
                        fill="none",
                        stroke="currentColor",
                        stroke_width="2",
                        stroke_linejoin="round",
                        stroke_linecap="round",
                        vector_effect="non-scaling-stroke",
                        className="stroke-accent forced-colors:stroke-[CanvasText]",
                    )
                ],
            ),
            div(
                aria_hidden="true",
                style=f"position: absolute; left: {points[count - 1][0] / 10}%; top: {points[count - 1][1]}px; width: 8px; height: 8px; transform: translate(-50%, -50%); border-radius: 9999px",
                className="bg-accent ring-2 ring-white dark:ring-zinc-900 forced-colors:bg-[CanvasText]",
            )
            if count
            else None,
        ],
    )


@component
def Stat(
    label: str,
    value: str,
    change: Optional[float] = None,
    since: str = "",
    trend: list = None,
    good: str = "up",
    className: str = "",
):
    """A number a dashboard leads with: its label, its value, how it changed,
    and its trend::

        Stat("Revenue, last 7 days", "$32,670", change=3.4,
             since="vs the week before", trend=[4400, 4590, 4520, 4670, 5070, 5160, 4260])

    `value` is a string, formatted as you like (`f"${total:,}"`). `change`
    is a percentage: 3.4 shows ▲ 3.4%, -2 shows ▼ 2%, with `since` after it
    ("vs the week before"). Without a change, `since` is a note under the
    value on its own ("Nov 27"). A rise is
    green and a fall red, with `good="up"`; `good="down"` swaps them, for
    costs, errors or waiting times. The arrow and the words say which way it
    went, so the colour is never the only sign. Screen readers hear "Up 3.4%
    vs the week before".

    `trend` is a list of numbers, drawn as a `Sparkline` under them, as wide
    as the card.

    It's a card, with the same surface as `Card`."""
    rising = change is not None and change > 0
    falling = change is not None and change < 0
    pleased = (rising and good == "up") or (falling and good == "down")
    return div(
        className=merge_classes("flex flex-col gap-1 rounded-2xl p-5 " + SURFACE, className),
        children=[
            span(label, className="text-sm text-zinc-500 dark:text-zinc-400"),
            span(value, className="mt-1 text-3xl font-semibold tracking-tight text-zinc-900 dark:text-zinc-100"),
            div(
                className="text-sm text-zinc-500 dark:text-zinc-400",
                children=[
                    span(
                        className=(
                            "font-medium whitespace-nowrap text-emerald-700 dark:text-emerald-300"
                            if pleased
                            else "font-medium whitespace-nowrap text-red-700 dark:text-red-300"
                            if rising or falling
                            else "font-medium whitespace-nowrap text-zinc-600 dark:text-zinc-400"
                        ),
                        children=[
                            span("▲ " if rising else "▼ " if falling else "– ", aria_hidden="true"),
                            span("Up " if rising else "Down " if falling else "No change, ", className="sr-only"),
                            _chart_percent(change),
                        ],
                    )
                    if change is not None
                    else None,
                    (f" {since}" if change is not None else since) if since else "",
                ],
            )
            if change is not None or since
            else None,
            # The trend under the numbers, as wide as the card, so a narrow card still fits.
            Sparkline(trend, height=36, className="mt-3") if trend else None,
        ],
    )


_CHART_RINGS = ["stroke-[#257de0] dark:stroke-[#338ced]", "stroke-[#f47230] dark:stroke-[#e76624]", "stroke-[#00b894] dark:stroke-[#00a888]", "stroke-[#f2a600] dark:stroke-[#d28e05]"]


def _chart_parts(rows: list, name: str, value: str, most: int) -> list:
    """Each row as a part of the whole: its name, amount (zero or more),
    share and colours. Past `most` parts, the rest fold into "Other"."""
    parts = [{"name": str(row[name]), "value": max(row[value], 0)} for row in rows]
    if len(parts) > most:
        parts = parts[: most - 1] + [{"name": "Other", "value": sum([part["value"] for part in parts[most - 1 :]])}]
    total = sum([part["value"] for part in parts])
    return [
        {
            "name": part["name"],
            "value": part["value"],
            "share": part["value"] / total if total else 0,
            "fill": "bg-zinc-400 dark:bg-zinc-500" if part["name"] == "Other" and i == len(parts) - 1 and len(rows) > most else _CHART_PARTS[i],
            "ring": "stroke-zinc-400 dark:stroke-zinc-500" if part["name"] == "Other" and i == len(parts) - 1 and len(rows) > most else _CHART_RINGS[min(i, 3)],
        }
        for i, part in enumerate(parts)
    ]


def _chart_share(share: float) -> str:
    """A part's share, as its legend shows it: 58%, or <1% for a sliver."""
    return "<1%" if 0 < share < 0.005 else f"{round(share * 100)}%"


@component
def _ChartLegend(parts: list, prefix: str = "", suffix: str = "", decimals: Optional[int] = None):
    """Every part's name, share and amount: what makes the drawing readable,
    to screen readers and to anyone who can't tell its colours apart."""
    return div(
        role="list",
        className="flex flex-col gap-1.5 text-sm",
        children=[
            div(
                key=part["name"],
                role="listitem",
                className="flex items-center gap-2 text-zinc-600 dark:text-zinc-400",
                children=[
                    span(aria_hidden="true", className="size-2.5 shrink-0 rounded-[3px] forced-colors:bg-[CanvasText] " + part["fill"]),
                    span(part["name"], className="min-w-0 flex-1 truncate"),
                    span(_chart_share(part["share"]), className="w-10 text-right font-semibold text-zinc-900 dark:text-zinc-100 tabular-nums"),
                    span(_chart_number(part["value"], prefix, suffix, decimals), className="text-right text-zinc-500 dark:text-zinc-400 tabular-nums"),
                ],
            )
            for part in parts
        ],
    )


@component
def SegmentedBar(
    rows: list,
    name: str,
    value: str,
    prefix: str = "",
    suffix: str = "",
    decimals: Optional[int] = None,
    label: str = "",
    empty: str = "No data yet",
    className: str = "",
):
    """How a whole splits, in one line: a bar of parts, each as wide as its
    share, over a legend of every part's name, share and amount::

        SegmentedBar(channels, name="channel", value="revenue",
                     label="Revenue by channel", prefix="$")

    `rows` is a list of dicts, as `Table` takes them; `name` is the key that
    names each part and `value` the key of its amount, zero or more. Parts
    are blue, orange, aqua, yellow, magenta and green, in that order, a
    colour-blind-safe one, with a 2-pixel gap between them. Past six, the
    rest fold into "Other", in grey. The bar is as wide as its container.

    The default for parts of a whole: side by side in one line, they're easy
    to compare, and the bar fits a card or a table row. `Donut` shows two to
    four parts round a ring.

    `prefix` and `suffix` go round every amount (`prefix="$"` reads
    $18,949), and `decimals` sets its places. `label` names the figure for
    screen readers, e.g. "Revenue by channel". The legend is a list they
    read, and the bar is hidden from them, since the legend says what it
    shows. With no rows, or a total of zero, it shows `empty`."""
    parts = _chart_parts(rows, name, value, 6)
    total = sum([part["value"] for part in parts])
    return (
        div(
            className=merge_classes("rounded-2xl px-5 py-10 text-center text-sm text-zinc-500 dark:text-zinc-400 " + SURFACE, className),
            children=[span(empty)],
        )
        if total <= 0
        else div(
            role="figure",
            aria_label=label if label else None,
            className=merge_classes("flex w-full flex-col gap-4", className),
            children=[
                # The parts in a row, with a 2-pixel gap between them; the bar's own
                # rounded corners round the two ends.
                div(
                    aria_hidden="true",
                    style="display: flex; gap: 2px; height: 28px; width: 100%; overflow: hidden; border-radius: 6px",
                    children=[
                        div(
                            key=part["name"],
                            style=f"flex: {part['share']} 1 0%; min-width: 2px",
                            className="forced-colors:bg-[CanvasText] " + part["fill"],
                        )
                        for part in parts
                        if part["value"] > 0
                    ],
                ),
                _ChartLegend(parts, prefix, suffix, decimals),
            ],
        )
    )


@component
def Donut(
    rows: list,
    name: str,
    value: str,
    center: str = "",
    caption: str = "",
    prefix: str = "",
    suffix: str = "",
    decimals: Optional[int] = None,
    label: str = "",
    empty: str = "No data yet",
    className: str = "",
):
    """How a whole splits, round a ring, for two to four parts read at a
    glance, beside a legend of every part's name, share and amount::

        Donut(channels, name="channel", value="revenue", caption="7 days",
              label="Revenue by channel", prefix="$")

    `rows` is a list of dicts, as `Table` takes them; `name` is the key that
    names each part and `value` the key of its amount, zero or more. Parts
    are blue, orange, aqua and yellow, in that order, a colour-blind-safe
    one, with a gap between them. Past four, the rest fold into "Other", in
    grey. Parts of similar size are hard to compare round a ring: for more
    parts, or to compare them, use `SegmentedBar`.

    `center` is the big text in the middle (the total, if not given), and
    `caption` the small text under it, e.g. "7 days". `prefix` and `suffix`
    go round every amount (`prefix="$"` reads $18,949), and `decimals` sets
    its places.

    The ring is 168 pixels across, with the legend beside it, or under it
    where there's no room. `label` names the figure for screen readers, e.g.
    "Revenue by channel"; the legend is a list they read, and the ring is
    hidden from them. With no rows, or a total of zero, it shows `empty`."""
    parts = _chart_parts(rows, name, value, 4)
    total = sum([part["value"] for part in parts])
    size = 168
    ring = 22
    radius = size / 2 - ring / 2 - 2
    around = 2 * 3.141592653589793 * radius
    # Where each part starts round the ring, from the top: the shares before it.
    starts = [sum([part["share"] for part in parts[:i]]) * around for i in range(len(parts))]
    shown = len([part for part in parts if part["value"] > 0])
    # The gap between parts, along the ring; none when one part is the whole.
    gap = 2.5 if shown > 1 else 0
    return (
        div(
            className=merge_classes("rounded-2xl px-5 py-10 text-center text-sm text-zinc-500 dark:text-zinc-400 " + SURFACE, className),
            children=[span(empty)],
        )
        if total <= 0
        else div(
            role="figure",
            aria_label=label if label else None,
            className=merge_classes("flex w-full flex-wrap items-center gap-x-8 gap-y-4", className),
            children=[
                div(
                    style=f"position: relative; width: {size}px; height: {size}px; flex-shrink: 0",
                    children=[
                        svg(
                            aria_hidden="true",
                            view_box=f"0 0 {size} {size}",
                            style=f"width: {size}px; height: {size}px; display: block",
                            children=[
                                circle(
                                    key=part["name"],
                                    cx=str(size / 2),
                                    cy=str(size / 2),
                                    r=str(round(radius, 2)),
                                    fill="none",
                                    stroke="currentColor",
                                    stroke_width=str(ring),
                                    stroke_dasharray=f"{round(max(part['share'] * around - gap, 0), 2)} {round(around, 2)}",
                                    stroke_dashoffset=str(round(-starts[i], 2)),
                                    transform=f"rotate(-90 {size / 2} {size / 2})",
                                    className="forced-colors:stroke-[CanvasText] " + part["ring"],
                                )
                                for i, part in enumerate(parts)
                                if part["value"] > 0
                            ],
                        ),
                        # The total, or `center`, in the middle of the ring.
                        div(
                            aria_hidden="true",
                            style="position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center",
                            children=[
                                span(center if center else _chart_number(total, prefix, suffix, decimals), className="text-lg font-semibold text-zinc-900 dark:text-zinc-100"),
                                span(caption, className="text-xs text-zinc-500 dark:text-zinc-400") if caption else None,
                            ],
                        ),
                    ],
                ),
                div(className="min-w-48 flex-1", children=[_ChartLegend(parts, prefix, suffix, decimals)]),
            ],
        )
    )


def _chart_bin(low: float, high: float, prefix: str, suffix: str, decimals: Optional[int]) -> str:
    """A histogram bar's range, as its tooltip and table show it: $4,000 – $4,250."""
    return f"{_chart_number(low, prefix, suffix, decimals)} – {_chart_number(high, prefix, suffix, decimals)}"


@component
def _ChartEdgeLabels(labels: list, height: int, every: int):
    """The labels under a histogram: one at each edge between its bars,
    every `every`-th one, and half of those in a narrow chart."""
    count = len(labels) - 1
    shown = (len(labels) + every - 1) // every
    return div(
        aria_hidden="true",
        style=f"position: absolute; left: {_CHART_GUTTER}px; right: 0; top: {height + 8}px; height: 16px",
        children=[
            span(
                labels[i],
                key=str(i),
                style=f"position: absolute; left: {i * 100 / count}%; top: 0; white-space: nowrap; transform: {_chart_shift(i / count)}",
                className="text-[11px] leading-none text-zinc-500 dark:text-zinc-400"
                + (
                    (" @max-md:hidden" if shown > 4 else " @max-xs:hidden" if shown > 2 else "")
                    if (i // every) % 2 == 1
                    else ""
                ),
            )
            for i in range(len(labels))
            if i % every == 0
        ],
    )


@component
def Histogram(
    rows: list,
    value: str,
    step: float,
    start: Optional[float] = None,
    items: str = "",
    prefix: str = "",
    suffix: str = "",
    decimals: Optional[int] = None,
    label: str = "",
    height: int = 240,
    empty: str = "No data yet",
    className: str = "",
):
    """How values spread: the rows counted into bars `step` wide by
    `row[value]`, side by side::

        Histogram(days, value="revenue", step=250, items="days",
                  label="How revenue is spread", prefix="$")

    `rows` is a list of dicts, as `Table` takes them. The first bar starts at
    `start`, or at the lowest value rounded down to a step; a value below
    `start` isn't counted. Each bar holds the values from its left edge up
    to, not including, its right one. The bars are in the accent, 2 pixels
    apart, and the axis counts from zero. The edges are named under them,
    and the tallest bar is labelled.

    `items` is what's counted, e.g. "days": its bars read "7 days" (just the
    count, if not given). `prefix`, `suffix` and `decimals` are for the
    values at the edges: `prefix="$"` reads $4,000.

    `label` names the chart for screen readers and the table. `height` is
    the plot's height in pixels; the width is the container's. With no rows
    it shows `empty`.

    Hovering or tapping a bar shows its range and count. The plot takes the
    focus, and the arrow keys, Home and End move from bar to bar, each said
    by screen readers ("$4,000 – $4,250: 7 days"). The Table button shows the
    same numbers as a table."""
    active, set_active = state(-1)
    showing_table, set_showing_table = state(False)
    values = [row[value] for row in rows]
    first = start if start is not None else (min(values, default=0) // step) * step
    count = int((max(values, default=0) - first) // step) + 1 if values else 0
    edges = [first + step * i for i in range(count + 1)]
    bins = [
        {
            "range": _chart_bin(edges[i], edges[i + 1], prefix, suffix, decimals),
            "count": len([v for v in values if edges[i] <= v < edges[i + 1]]),
        }
        for i in range(count)
    ]
    counts = [b["count"] for b in bins]
    ticks = _chart_ticks(0, max(counts, default=0))
    low, high = ticks[0], ticks[-1]
    tallest = counts.index(max(counts)) if count else 0
    every = 1 if count + 1 <= 8 else (count + 6) // 6
    noun = f" {items}" if items else ""
    titles = [items.capitalize() if items else "Count"]
    return (
        div(
            className=merge_classes("rounded-2xl px-5 py-10 text-center text-sm text-zinc-500 dark:text-zinc-400 " + SURFACE, className),
            children=[span(empty)],
        )
        if not count
        else div(
            className=merge_classes("@container flex w-full flex-col gap-2", className),
            children=[
                _ChartHeader(titles, showing_table, lambda: set_showing_table(not showing_table)),
                _ChartTable(bins, "range", ["count"], titles, label, "", noun, None)
                if showing_table
                else div(
                    style=f"position: relative; height: {height + 28}px",
                    children=[
                        _ChartAxis(ticks, height),
                        div(
                            role="group",
                            aria_label=f"{label}: {count} bars. The arrow keys read each one." if label else f"{count} bars. The arrow keys read each one.",
                            tabindex="0",
                            on_keydown=lambda key: set_active(_chart_move(key, active, count)),
                            on_focus=lambda: set_active(0) if active < 0 else None,
                            on_pointerleave=lambda: set_active(-1),
                            on_focusout=lambda: set_active(-1),
                            style=f"position: absolute; left: {_CHART_GUTTER}px; right: 0; top: 0; height: {height}px",
                            className="rounded-sm focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-accent/50",
                            children=[
                                # The bars side by side, with a 2-pixel gap between them.
                                div(
                                    key=str(i),
                                    aria_hidden="true",
                                    style=f"position: absolute; left: calc({round(i * 100 / count, 3)}% + 1px); width: calc({round(100 / count, 3)}% - 2px); "
                                    + f"top: {round(_chart_y(c, low, high, height), 2)}px; height: {round(height - _chart_y(c, low, high, height), 2)}px; border-radius: 4px 4px 0 0",
                                    className="bg-accent transition-opacity forced-colors:bg-[CanvasText]" + (" opacity-45" if active >= 0 and active != i else ""),
                                )
                                for i, c in enumerate(counts)
                                if c > 0
                            ]
                            + [
                                span(
                                    f"{counts[tallest]}{noun}",
                                    aria_hidden="true",
                                    style=f"position: absolute; left: {(tallest + 0.5) * 100 / count}%; top: {round(_chart_y(counts[tallest], low, high, height), 1) - 18}px; transform: {_chart_shift((tallest + 0.5) / count)}; white-space: nowrap",
                                    className="text-xs font-semibold text-zinc-900 dark:text-zinc-100 tabular-nums",
                                )
                                if counts[tallest] > 0 and active < 0
                                else None
                            ]
                            + [
                                div(
                                    key=f"hit-{i}",
                                    aria_hidden="true",
                                    on_mouseenter=lambda: set_active(i),
                                    on_click=lambda: set_active(i),
                                    style=f"position: absolute; left: {i * 100 / count}%; width: {100 / count}%; top: 0; bottom: 0",
                                )
                                for i in range(count)
                            ]
                            + [
                                _ChartTooltip(
                                    bins[active],
                                    "range",
                                    ["count"],
                                    titles,
                                    (active + 0.5) * 100 / count,
                                    round(_chart_y(counts[active], low, high, height), 1) - 12,
                                    "",
                                    noun,
                                )
                                if active >= 0
                                else None
                            ],
                        ),
                        _ChartEdgeLabels([_chart_compact(edge, prefix, suffix) for edge in edges], height, every),
                    ],
                ),
                div(
                    _chart_said(bins[active], "range", ["count"], titles, "", noun) if active >= 0 and not showing_table else "",
                    aria_live="polite",
                    className="sr-only",
                ),
            ],
        )
    )


def _chart_short(value: float, prefix: str = "", suffix: str = "") -> str:
    """A value as short as it reads, for labels over narrow bars: $198k,
    $1.2M, $8.5k. The tooltip and the table give it exactly."""
    size = abs(value)
    digits = str(int(size)) if size == int(size) else str(round(size, 1))
    for unit, letter in [(1_000_000_000, "B"), (1_000_000, "M"), (1_000, "k")]:
        if size >= unit:
            count = size / unit
            digits = (str(int(count + 0.5)) if count >= 10 else (f"{count:.1f}".removesuffix(".0"))) + letter
            break
    return ("-" if value < 0 else "") + prefix + digits + suffix


# A waterfall's bars: its totals in the accent, a rise in blue and a fall in red, the tested pair.
_CHART_STEPS = {"total": "bg-accent", "up": "bg-[#257de0] dark:bg-[#338ced]", "down": "bg-[#ec4647] dark:bg-[#eb6263]"}


def _chart_signed(value: float, prefix: str, suffix: str, decimals: Optional[int]) -> str:
    """A change with its sign: +$198,400, -$18,500."""
    return ("+" if value > 0 else "") + _chart_number(value, prefix, suffix, decimals)


@component
def Waterfall(
    rows: list,
    name: str,
    value: str,
    start: float,
    start_label: str = "Start",
    end_label: str = "End",
    prefix: str = "",
    suffix: str = "",
    decimals: Optional[int] = None,
    label: str = "",
    height: int = 240,
    empty: str = "No data yet",
    className: str = "",
):
    """How one total became another: `start`, then each row's change, to the
    end, each bar starting where the last one ended::

        Waterfall(changes, name="channel", value="change", start=935100,
                  start_label="Last year", end_label="This year", prefix="$")

    `rows` is a list of dicts, as `Table` takes them: `row[name]` names each
    change and `row[value]` is how much it adds, or takes away when it's
    negative. The first and last bars are the totals, `start` and `start`
    plus every change, from zero, in the accent, named `start_label` and
    `end_label`. Each change floats from the running total, blue when it
    adds and red when it takes away, and a hairline carries the total from
    one bar to the next. Every bar is labelled, a change with its sign
    (+$198k, -$19k), so the colour is never the only sign, and every bar is
    named under it. The axis starts
    at zero, so the totals compare honestly.

    `prefix`, `suffix` and `decimals` go round every value: `prefix="$"`
    reads $198,400 in the tooltip and the table, and $198k on the bars.
    `label` names the chart for screen readers and the table. `height` is
    the plot's height in pixels; the width is the container's. With no rows
    it shows `empty`.

    Hovering or tapping a bar shows its change and the running total. The
    plot takes the focus, and the arrow keys, Home and End move from bar to
    bar, each said by screen readers ("Online: +$198,400, total $1,133,500").
    The Table button shows the same numbers as a table."""
    active, set_active = state(-1)
    showing_table, set_showing_table = state(False)
    changes = [row[value] for row in rows]
    end = start + sum(changes)
    steps = (
        [{"step": start_label, "kind": "total", "from": 0, "to": start, "change": start, "total": start}]
        + [
            {"step": str(row[name]), "kind": "up" if change >= 0 else "down", "from": before, "to": before + change, "change": change, "total": before + change}
            for i, row in enumerate(rows)
            for before in [start + sum(changes[:i])]
            for change in [row[value]]
        ]
        + [{"step": end_label, "kind": "total", "from": 0, "to": end, "change": end, "total": end}]
    )
    count = len(steps)
    ticks = _chart_ticks(min([0] + [min(s["from"], s["to"]) for s in steps]), max([0] + [max(s["from"], s["to"]) for s in steps]))
    low, high = ticks[0], ticks[-1]
    every = 1 if count <= 8 else (count + 5) // 6
    width = f"min(28px, {round(60 / count, 3)}%)"
    # Each step's numbers, as its tooltip, the table and screen readers show them.
    shown = [
        {
            "step": s["step"],
            "change": _chart_signed(s["change"], prefix, suffix, decimals) if s["kind"] != "total" else "",
            "total": _chart_number(s["total"], prefix, suffix, decimals),
        }
        for s in steps
    ]
    said = [f"{s['step']}: {s['change']}, total {s['total']}" if s["change"] else f"{s['step']}: {s['total']}" for s in shown]
    return (
        div(
            className=merge_classes("rounded-2xl px-5 py-10 text-center text-sm text-zinc-500 dark:text-zinc-400 " + SURFACE, className),
            children=[span(empty)],
        )
        if not rows
        else div(
            className=merge_classes("@container flex w-full flex-col gap-2", className),
            children=[
                _ChartHeader(
                    ["Total", "Rise", "Fall"],
                    showing_table,
                    lambda: set_showing_table(not showing_table),
                    [_CHART_STEPS["total"], _CHART_STEPS["up"], _CHART_STEPS["down"]],
                ),
                Table(
                    [
                        {"key": "step", "label": name.replace("_", " ").capitalize(), "sortable": False},
                        {"key": "change", "label": "Change", "align": "right", "sortable": False},
                        {"key": "total", "label": "Total", "align": "right", "sortable": False},
                    ],
                    shown,
                    label=label,
                )
                if showing_table
                else div(
                    style=f"position: relative; height: {height + 40}px",
                    children=[
                        _ChartAxis(ticks, height, prefix, suffix),
                        div(
                            role="group",
                            aria_label=f"{label}: {count} bars. The arrow keys read each one." if label else f"{count} bars. The arrow keys read each one.",
                            tabindex="0",
                            on_keydown=lambda key: set_active(_chart_move(key, active, count)),
                            on_focus=lambda: set_active(0) if active < 0 else None,
                            on_pointerleave=lambda: set_active(-1),
                            on_focusout=lambda: set_active(-1),
                            style=f"position: absolute; left: {_CHART_GUTTER}px; right: 0; top: 0; height: {height}px",
                            className="rounded-sm focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-accent/50",
                            children=[
                                # The running total, carried from each bar to the next.
                                div(
                                    key=f"line-{i}",
                                    aria_hidden="true",
                                    style=f"position: absolute; left: calc({round((i + 0.5) * 100 / count, 3)}% + {width} / 2); width: calc({round(100 / count, 3)}% - {width}); "
                                    + f"top: {round(_chart_y(s['total'], low, high, height), 2)}px; height: 1px",
                                    className="bg-zinc-300 dark:bg-zinc-600 forced-colors:bg-[GrayText]",
                                )
                                for i, s in enumerate(steps)
                                if i < count - 1
                            ]
                            + [
                                div(
                                    key=str(i),
                                    aria_hidden="true",
                                    style=f"position: absolute; left: {round((i + 0.5) * 100 / count, 3)}%; width: {width}; transform: translateX(-50%); "
                                    + f"top: {round(_chart_y(max(s['from'], s['to']), low, high, height), 2)}px; "
                                    + f"height: {round(max(abs(_chart_y(s['from'], low, high, height) - _chart_y(s['to'], low, high, height)), 2), 2)}px; "
                                    + ("border-radius: 4px 4px 0 0" if s["kind"] == "total" else "border-radius: 4px"),
                                    className="transition-opacity forced-colors:bg-[CanvasText] "
                                    + _CHART_STEPS[s["kind"]]
                                    + (" opacity-45" if active >= 0 and active != i else ""),
                                )
                                for i, s in enumerate(steps)
                            ]
                            # Every bar's value over it: a change with its sign.
                            + [
                                span(
                                    _chart_short(s["total"], prefix, suffix) if s["kind"] == "total" else ("+" if s["change"] > 0 else "") + _chart_short(s["change"], prefix, suffix),
                                    key=f"value-{i}",
                                    aria_hidden="true",
                                    style=f"position: absolute; left: {(i + 0.5) * 100 / count}%; top: {round(_chart_y(max(s['from'], s['to']), low, high, height), 1) - 18}px; "
                                    + f"transform: {'translateX(-50%)' if count <= 6 else _chart_shift((i + 0.5) / count)}; white-space: nowrap",
                                    className="text-xs font-semibold text-zinc-900 dark:text-zinc-100 tabular-nums",
                                )
                                for i, s in enumerate(steps)
                                if active < 0
                            ]
                            + [
                                div(
                                    key=f"hit-{i}",
                                    aria_hidden="true",
                                    on_mouseenter=lambda: set_active(i),
                                    on_click=lambda: set_active(i),
                                    style=f"position: absolute; left: {i * 100 / count}%; width: {100 / count}%; top: 0; bottom: 0",
                                )
                                for i in range(count)
                            ]
                            + [
                                _ChartTooltip(
                                    steps[active],
                                    "step",
                                    ["total"] if steps[active]["kind"] == "total" else ["change", "total"],
                                    ["Total"] if steps[active]["kind"] == "total" else ["Change", "Total"],
                                    (active + 0.5) * 100 / count,
                                    round(_chart_y(max(steps[active]["from"], steps[active]["to"]), low, high, height), 1) - 12,
                                    prefix,
                                    suffix,
                                    decimals,
                                    [_CHART_STEPS["total"]] if steps[active]["kind"] == "total" else [_CHART_STEPS[steps[active]["kind"]], _CHART_STEPS["total"]],
                                )
                                if active >= 0
                                else None
                            ],
                        ),
                        _ChartXLabels([s["step"] for s in steps], height, every, True),
                    ],
                ),
                div(said[active] if active >= 0 and not showing_table else "", aria_live="polite", className="sr-only"),
            ],
        )
    )


# A funnel's steps, light to dark through one blue: a validated ordinal ramp, its light end still
# clearing 2:1 against white. Past five steps, neighbours may share a blue.
_CHART_FUNNEL = ["bg-[#84b9f3] dark:bg-[#9dc8f7]", "bg-[#519ced] dark:bg-[#6aabf1]", "bg-[#257de0] dark:bg-[#338ced]", "bg-[#1b64be] dark:bg-[#2370cd]", "bg-[#0f4a96] dark:bg-[#1757ac]"]


def _chart_percent_of(part: float, whole: float) -> str:
    """`part` as a share of `whole`, as a funnel or a goal reads it: 45%."""
    return f"{round(part / whole * 100)}%" if whole else "–"


@component
def FunnelChart(
    rows: list,
    name: str,
    value: str,
    prefix: str = "",
    suffix: str = "",
    decimals: Optional[int] = None,
    label: str = "",
    empty: str = "No data yet",
    className: str = "",
):
    """Where people drop out of a sequence of steps: a row per step, in
    order, each bar as wide as its share of the first::

        FunnelChart(steps, name="step", value="people", label="From visit to order")

    `rows` is a list of dicts, as `Table` takes them, in the funnel's order:
    `row[name]` names each step and `row[value]` is how many reached it. The
    bars are centred, in one blue from light to dark, and each step's name,
    count and share of the first sit on its left ("21,700 · 45%").

    `prefix`, `suffix` and `decimals` go round every count. `label` names the
    chart for screen readers and the table. With no rows it shows `empty`.

    Hovering or tapping a step shows its count, its share of the first and
    of the step before. The plot takes the focus, and the arrow keys, Home
    and End move from step to step, each said by screen readers ("Added to
    cart: 6,900, 14% of Visited, 32% of the step before"). The Table button
    shows the same numbers as a table."""
    active, set_active = state(-1)
    showing_table, set_showing_table = state(False)
    count = len(rows)
    first = rows[0][value] if count else 0
    top = max([row[value] for row in rows], default=0)
    steps = [
        {
            "step": str(row[name]),
            "count": _chart_number(row[value], prefix, suffix, decimals),
            "first": _chart_percent_of(row[value], first),
            "before": _chart_percent_of(row[value], rows[i - 1][value]) if i else "",
            "width": round(max(row[value], 0) / top * 100, 3) if top > 0 else 0,
            "fill": _CHART_FUNNEL[round(i * 4 / (count - 1)) if count > 1 else 2],
        }
        for i, row in enumerate(rows)
    ]
    first_name = steps[0]["step"] if count else ""
    said = [
        f"{s['step']}: {s['count']}" + (f", {s['first']} of {first_name}, {s['before']} of the step before" if s["before"] else "")
        for s in steps
    ]
    line = 46
    return (
        div(
            className=merge_classes("rounded-2xl px-5 py-10 text-center text-sm text-zinc-500 dark:text-zinc-400 " + SURFACE, className),
            children=[span(empty)],
        )
        if not count
        else div(
            className=merge_classes("@container flex w-full flex-col gap-2", className),
            children=[
                _ChartHeader([], showing_table, lambda: set_showing_table(not showing_table)),
                Table(
                    [
                        {"key": "step", "label": name.replace("_", " ").capitalize(), "sortable": False},
                        {"key": "count", "label": value.replace("_", " ").capitalize(), "align": "right", "sortable": False},
                        {"key": "first", "label": f"Of {first_name}", "align": "right", "sortable": False},
                        {"key": "before", "label": "Of the step before", "align": "right", "sortable": False},
                    ],
                    steps,
                    label=label,
                )
                if showing_table
                else div(
                    role="group",
                    aria_label=f"{label}: {count} steps. The arrow keys read each one." if label else f"{count} steps. The arrow keys read each one.",
                    tabindex="0",
                    on_keydown=lambda key: set_active(_chart_move(key, active, count)),
                    on_focus=lambda: set_active(0) if active < 0 else None,
                    on_pointerleave=lambda: set_active(-1),
                    on_focusout=lambda: set_active(-1),
                    style="position: relative",
                    className="rounded-sm focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-accent/50",
                    children=[
                        div(
                            key=str(i),
                            aria_hidden="true",
                            on_mouseenter=lambda: set_active(i),
                            on_click=lambda: set_active(i),
                            style=f"display: grid; grid-template-columns: minmax(5rem, min(11rem, 36%)) minmax(0, 1fr); align-items: center; column-gap: 12px; height: {line}px",
                            className="transition-opacity " + ("opacity-45" if active >= 0 and active != i else ""),
                            children=[
                                div(
                                    className="flex min-w-0 flex-col",
                                    children=[
                                        span(s["step"], className="truncate text-sm text-zinc-700 dark:text-zinc-300"),
                                        span(f"{s['count']} · {s['first']}", className="text-xs text-zinc-500 dark:text-zinc-400 tabular-nums"),
                                    ],
                                ),
                                div(
                                    style="display: flex; justify-content: center; height: 26px",
                                    children=[
                                        div(
                                            style=f"width: {s['width']}%; min-width: 4px; height: 26px; border-radius: 5px",
                                            className="forced-colors:bg-[CanvasText] " + s["fill"],
                                        )
                                    ],
                                ),
                            ],
                        )
                        for i, s in enumerate(steps)
                    ]
                    + [
                        _ChartTooltip(
                            steps[active],
                            "step",
                            ["count"] if active == 0 else ["count", "first", "before"],
                            [value.replace("_", " ").capitalize()] if active == 0 else [value.replace("_", " ").capitalize(), f"Of {first_name}", "Of the step before"],
                            99,
                            active * line + line - 2,
                            "",
                            "",
                            None,
                            [steps[active]["fill"], "bg-transparent", "bg-transparent"],
                        )
                        if active >= 0
                        else None
                    ],
                ),
                div(said[active] if active >= 0 and not showing_table else "", aria_live="polite", className="sr-only"),
            ],
        )
    )


@component
def GoalBars(
    rows: list,
    name: str,
    value: str,
    goal: str,
    prefix: str = "",
    suffix: str = "",
    decimals: Optional[int] = None,
    label: str = "",
    empty: str = "No data yet",
    className: str = "",
):
    """Each value against its goal: a row per item, its value as a bar in
    the accent over a light track, and its goal as a line across it::

        GoalBars(channels, name="channel", value="revenue", goal="goal",
                 label="Revenue against goal", prefix="$")

    `rows` is a list of dicts, as `Table` takes them: `row[name]` names each
    item, `row[value]` is where it is and `row[goal]` where it should get
    to. Each row has its own scale, to a fifth past the larger of the two,
    so a small goal reads as clearly as a large one. The share of the goal
    sits at the right ("95%", "110%"), and the goal under its line ("goal
    $20k").

    `prefix`, `suffix` and `decimals` go round every value. `label` names
    the chart for screen readers and the table. With no rows it shows
    `empty`.

    Hovering or tapping a row shows its value and goal. The plot takes the
    focus, and the arrow keys, Home and End move from row to row, each said
    by screen readers ("Online: $18,949 of a $20,000 goal, 95%"). The Table
    button shows the same numbers as a table."""
    active, set_active = state(-1)
    showing_table, set_showing_table = state(False)
    count = len(rows)
    items = [
        {
            "item": str(row[name]),
            "value": _chart_number(row[value], prefix, suffix, decimals),
            "goal": _chart_number(row[goal], prefix, suffix, decimals),
            "share": _chart_percent_of(row[value], row[goal]),
            "short": _chart_compact(row[goal], prefix, suffix),
            # The row's scale: a fifth past the larger of value and goal.
            "bar": round(max(row[value], 0) / (max(row[value], row[goal], 0) * 1.2) * 100, 3) if max(row[value], row[goal]) > 0 else 0,
            "line": round(max(row[goal], 0) / (max(row[value], row[goal], 0) * 1.2) * 100, 3) if max(row[value], row[goal]) > 0 else 0,
        }
        for row in rows
    ]
    said = [f"{it['item']}: {it['value']} of a {it['goal']} goal, {it['share']}" for it in items]
    line = 50
    return (
        div(
            className=merge_classes("rounded-2xl px-5 py-10 text-center text-sm text-zinc-500 dark:text-zinc-400 " + SURFACE, className),
            children=[span(empty)],
        )
        if not count
        else div(
            className=merge_classes("@container flex w-full flex-col gap-2", className),
            children=[
                _ChartHeader([], showing_table, lambda: set_showing_table(not showing_table)),
                Table(
                    [
                        {"key": "item", "label": name.replace("_", " ").capitalize(), "sortable": False},
                        {"key": "value", "label": value.replace("_", " ").capitalize(), "align": "right", "sortable": False},
                        {"key": "goal", "label": goal.replace("_", " ").capitalize(), "align": "right", "sortable": False},
                        {"key": "share", "label": "Of the goal", "align": "right", "sortable": False},
                    ],
                    items,
                    label=label,
                )
                if showing_table
                else div(
                    role="group",
                    aria_label=f"{label}: {count} goals. The arrow keys read each one." if label else f"{count} goals. The arrow keys read each one.",
                    tabindex="0",
                    on_keydown=lambda key: set_active(_chart_move(key, active, count)),
                    on_focus=lambda: set_active(0) if active < 0 else None,
                    on_pointerleave=lambda: set_active(-1),
                    on_focusout=lambda: set_active(-1),
                    style="position: relative",
                    className="rounded-sm focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-accent/50",
                    children=[
                        div(
                            key=str(i),
                            aria_hidden="true",
                            on_mouseenter=lambda: set_active(i),
                            on_click=lambda: set_active(i),
                            style=f"display: grid; grid-template-columns: minmax(3rem, min(9rem, 30%)) minmax(0, 1fr) auto; align-items: center; column-gap: 12px; height: {line}px",
                            className="transition-opacity " + ("opacity-45" if active >= 0 and active != i else ""),
                            children=[
                                span(it["item"], className="truncate text-sm text-zinc-700 dark:text-zinc-300"),
                                div(
                                    style="position: relative; height: 34px",
                                    children=[
                                        # The track, the value on it, and the goal across both.
                                        div(style="position: absolute; left: 0; right: 0; top: 0; height: 16px; border-radius: 4px", className="bg-zinc-100 dark:bg-zinc-800 forced-colors:border"),
                                        div(
                                            style=f"position: absolute; left: 0; top: 3px; height: 10px; width: {it['bar']}%; border-radius: 0 4px 4px 0",
                                            className="bg-accent forced-colors:bg-[CanvasText]",
                                        ),
                                        div(
                                            style=f"position: absolute; left: {it['line']}%; top: -3px; height: 22px; width: 2px; transform: translateX(-50%)",
                                            className="bg-zinc-500 dark:bg-zinc-400 forced-colors:bg-[CanvasText]",
                                        ),
                                        span(
                                            f"goal {it['short']}",
                                            style=f"position: absolute; left: {it['line']}%; top: 22px; transform: {_chart_shift(it['line'] / 100)}; white-space: nowrap",
                                            className="text-[11px] leading-none text-zinc-500 dark:text-zinc-400",
                                        ),
                                    ],
                                ),
                                span(it["share"], className="text-right text-sm font-semibold text-zinc-900 dark:text-zinc-100 tabular-nums"),
                            ],
                        )
                        for i, it in enumerate(items)
                    ]
                    + [
                        _ChartTooltip(
                            items[active],
                            "item",
                            ["value", "goal", "share"],
                            [value.replace("_", " ").capitalize(), goal.replace("_", " ").capitalize(), "Of the goal"],
                            99,
                            active * line + line - 6,
                            "",
                            "",
                            None,
                            ["bg-accent", "bg-zinc-500 dark:bg-zinc-400", "bg-transparent"],
                        )
                        if active >= 0
                        else None
                    ],
                ),
                div(said[active] if active >= 0 and not showing_table else "", aria_live="polite", className="sr-only"),
            ],
        )
    )


# A scatter's groups: the first three of the parts' order, the most that stay apart for every pair;
# a fourth group and later ones are grey.
_CHART_GROUPS = ["bg-[#257de0] dark:bg-[#338ced]", "bg-[#f47230] dark:bg-[#e76624]", "bg-[#00b894] dark:bg-[#00a888]"]


@component
def ScatterChart(
    rows: list,
    x: str,
    y: str,
    name: str = "",
    group: str = "",
    x_prefix: str = "",
    x_suffix: str = "",
    prefix: str = "",
    suffix: str = "",
    decimals: Optional[int] = None,
    label: str = "",
    height: int = 240,
    empty: str = "No data yet",
    className: str = "",
):
    """How two measures move together: a dot per row, `row[x]` across and
    `row[y]` up::

        ScatterChart(days, x="orders", y="revenue", name="day",
                     label="Orders against revenue", prefix="$")

    `rows` is a list of dicts, as `Table` takes them. The dots are ringed in
    white, so they stay apart where they overlap, and drawn in the accent.
    `group` is a key to colour them by: up to three groups, in blue, orange
    and aqua, the most that stay apart for every pair, with a legend; a
    fourth and later ones are grey. Both axes span the values, from a round
    number under the lowest to one over the highest, since a scatter shows
    how two values move together, not how big they are.

    `name` is a key that names each dot ("day"): it leads the dot's tooltip,
    and the highest dot is labelled with it ("Nov 27 · $5,410").
    `x_prefix` and `x_suffix` go round the values across; `prefix`, `suffix`
    and `decimals` round the values up, as in the other charts.

    `label` names the chart for screen readers and the table. `height` is
    the plot's height in pixels; the width is the container's. With no rows
    it shows `empty`.

    Hovering or tapping a dot shows its values. The plot takes the focus,
    and the arrow keys, Home and End move from dot to dot, left to right,
    each said by screen readers ("Nov 27: orders 160, revenue $5,410"). The
    Table button lists every dot."""
    active, set_active = state(-1)
    showing_table, set_showing_table = state(False)
    ordered = sorted(rows, key=lambda row: row[x] * 1.0 + row[y] / 1e15)
    count = len(ordered)
    seen = [str(row[group]) for row in ordered] if group else []
    # The groups, each once, in the order they first appear.
    groups = [g for i, g in enumerate(seen) if g not in seen[:i]]
    across = _chart_ticks(min([row[x] for row in ordered], default=0), max([row[x] for row in ordered], default=0))
    ticks = _chart_ticks(min([row[y] for row in ordered], default=0), max([row[y] for row in ordered], default=0))
    left, right = across[0], across[-1]
    low, high = ticks[0], ticks[-1]
    x_title = x.replace("_", " ").capitalize()
    y_title = y.replace("_", " ").capitalize()
    dots = [
        {
            "dot": str(row[name]) if name else f"{x_title} {_chart_number(row[x], x_prefix, x_suffix)}",
            "x": _chart_number(row[x], x_prefix, x_suffix),
            "y": _chart_number(row[y], prefix, suffix, decimals),
            "group": str(row[group]) if group else "",
            "at": round((row[x] - left) / (right - left) * 100, 3),
            "top": round(_chart_y(row[y], low, high, height), 2),
            "fill": (_CHART_GROUPS[groups.index(str(row[group]))] if groups.index(str(row[group])) < 3 else "bg-zinc-400 dark:bg-zinc-500") if group else "bg-accent",
        }
        for row in ordered
    ]
    highest = [row[y] for row in ordered].index(max([row[y] for row in ordered])) if count else 0
    # Each dot as said: led by its name, when it has one ("Nov 27: orders 160, revenue $5,410").
    said = [
        (f"{d['dot']}: " if name else "") + f"{x.replace('_', ' ')} {d['x']}, {y.replace('_', ' ')} {d['y']}" + (f", {d['group']}" if d["group"] else "")
        for d in dots
    ]
    return (
        div(
            className=merge_classes("rounded-2xl px-5 py-10 text-center text-sm text-zinc-500 dark:text-zinc-400 " + SURFACE, className),
            children=[span(empty)],
        )
        if not count
        else div(
            className=merge_classes("@container flex w-full flex-col gap-2", className),
            children=[
                _ChartHeader(
                    groups[:3] + (["Other"] if len(groups) > 3 else []),
                    showing_table,
                    lambda: set_showing_table(not showing_table),
                    _CHART_GROUPS[: min(len(groups), 3)] + (["bg-zinc-400 dark:bg-zinc-500"] if len(groups) > 3 else []),
                ),
                Table(
                    ([{"key": "dot", "label": name.replace("_", " ").capitalize(), "sortable": False}] if name else [])
                    + [
                        {"key": "x", "label": x_title, "align": "right", "sortable": False},
                        {"key": "y", "label": y_title, "align": "right", "sortable": False},
                    ]
                    + ([{"key": "group", "label": group.replace("_", " ").capitalize(), "sortable": False}] if group else []),
                    dots,
                    label=label,
                )
                if showing_table
                else div(
                    style=f"position: relative; height: {height + 44}px",
                    children=[
                        _ChartAxis(ticks, height, prefix, suffix),
                        # The values across, under the plot, and what they are.
                        div(
                            aria_hidden="true",
                            style=f"position: absolute; left: {_CHART_GUTTER}px; right: 0; top: {height + 8}px; height: 32px",
                            children=[
                                span(
                                    _chart_compact(tick, x_prefix, x_suffix),
                                    key=str(tick),
                                    style=f"position: absolute; left: {round((tick - left) / (right - left) * 100, 3)}%; top: 0; white-space: nowrap; transform: {_chart_shift((tick - left) / (right - left))}",
                                    className="text-[11px] leading-none text-zinc-500 dark:text-zinc-400",
                                )
                                for tick in across
                            ]
                            + [span(x_title, style="position: absolute; right: 0; top: 18px; white-space: nowrap", className="text-[11px] leading-none text-zinc-500 dark:text-zinc-400")],
                        ),
                        div(
                            role="group",
                            aria_label=f"{label}: {count} dots. The arrow keys read each one." if label else f"{count} dots. The arrow keys read each one.",
                            tabindex="0",
                            on_keydown=lambda key: set_active(_chart_move(key, active, count)),
                            on_focus=lambda: set_active(0) if active < 0 else None,
                            on_pointerleave=lambda: set_active(-1),
                            on_focusout=lambda: set_active(-1),
                            style=f"position: absolute; left: {_CHART_GUTTER}px; right: 0; top: 0; height: {height}px",
                            className="rounded-sm focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-accent/50",
                            children=[
                                # Each dot, ringed in the page's colour, and a wider ring round it for the pointer to find.
                                div(
                                    key=str(i),
                                    aria_hidden="true",
                                    on_mouseenter=lambda: set_active(i),
                                    on_click=lambda: set_active(i),
                                    style=f"position: absolute; left: {d['at']}%; top: {d['top']}px; width: 20px; height: 20px; transform: translate(-50%, -50%); display: flex; align-items: center; justify-content: center",
                                    children=[
                                        div(
                                            style="width: 9px; height: 9px; border-radius: 9999px",
                                            className="ring-2 ring-white dark:ring-zinc-900 forced-colors:bg-[CanvasText] "
                                            + d["fill"]
                                            + (" opacity-35" if active >= 0 and active != i else "")
                                            + (" outline-2 outline-offset-2 outline-zinc-900 dark:outline-zinc-100" if active == i else ""),
                                        )
                                    ],
                                )
                                for i, d in enumerate(dots)
                            ]
                            + [
                                span(
                                    f"{dots[highest]['dot']} · {dots[highest]['y']}",
                                    aria_hidden="true",
                                    style=f"position: absolute; left: {dots[highest]['at']}%; top: {dots[highest]['top'] - 22}px; transform: {_chart_shift(dots[highest]['at'] / 100)}; white-space: nowrap",
                                    className="text-xs font-semibold text-zinc-900 dark:text-zinc-100",
                                )
                                if name and active < 0
                                else None
                            ]
                            + [
                                _ChartTooltip(
                                    dots[active],
                                    "dot",
                                    ["x", "y"] + (["group"] if group else []),
                                    [x_title, y_title] + ([group.replace("_", " ").capitalize()] if group else []),
                                    dots[active]["at"],
                                    max(dots[active]["top"] - 40, 0),
                                    "",
                                    "",
                                    None,
                                    [dots[active]["fill"], "bg-transparent", "bg-transparent"],
                                )
                                if active >= 0
                                else None
                            ],
                        ),
                    ],
                ),
                div(said[active] if active >= 0 and not showing_table else "", aria_live="polite", className="sr-only"),
            ],
        )
    )


# A heatmap's cells, light to dark through one blue as their values rise: the sequential ramp.
_CHART_HEAT = ["bg-[#cce3fd] dark:bg-[#0e3d7e]", "bg-[#9dc8f7] dark:bg-[#1757ac]", "bg-[#6aabf1] dark:bg-[#2370cd]", "bg-[#338ced]", "bg-[#2370cd] dark:bg-[#6aabf1]", "bg-[#1757ac] dark:bg-[#9dc8f7]", "bg-[#0e3d7e] dark:bg-[#cce3fd]"]
_CHART_WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
_CHART_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def _chart_heat(value: float, low: float, high: float) -> str:
    """A cell's blue: the lowest value nearest the page, the highest
    farthest from it (lightest to darkest in light, the other way in dark)."""
    return _CHART_HEAT[0 if high <= low else min(int((value - low) / (high - low) * 7), 6)]


def _chart_calendar(rows: list, day: str, value: str) -> list:
    """Each row as a calendar cell, by date: its week (a column, from the
    first row's Monday), its weekday (a row, Monday first) and its name."""
    ordered = sorted(rows, key=lambda row: row[day])
    first = date.fromisoformat(ordered[0][day]) if ordered else date(2000, 1, 3)
    monday = first - timedelta(days=first.weekday())
    return [
        {
            "col": (when - monday).days // 7,
            "row": when.weekday(),
            "name": f"{_CHART_WEEKDAYS[when.weekday()]}, {_CHART_MONTHS[when.month - 1]} {when.day}",
            # Each month is named over the week that holds its first day.
            "month": _CHART_MONTHS[when.month - 1] if when.day == 1 or i == 0 else "",
            "value": row[value],
        }
        for i, row in enumerate(ordered)
        for when in [date.fromisoformat(row[day])]
    ]


def _chart_firsts(values: list) -> list:
    """`values` without repeats, in the order they first appear."""
    return [v for i, v in enumerate(values) if v not in values[:i]]


@component
def Heatmap(
    rows: list,
    value: str,
    date: str = "",
    x: str = "",
    y: str = "",
    prefix: str = "",
    suffix: str = "",
    decimals: Optional[int] = None,
    label: str = "",
    empty: str = "No data yet",
    className: str = "",
):
    """Values on a grid, each cell coloured by its value, from light to dark
    in one blue. A calendar, by `date`::

        Heatmap(days, date="day", value="revenue", label="Revenue per day", prefix="$")

    or any grid of two categories, by `x` and `y`::

        Heatmap(orders, x="hour", y="weekday", value="orders", label="Orders by hour")

    `rows` is a list of dicts, as `Table` takes them. With `date`, the key of
    ISO dates ("2026-11-22"), it's a calendar: a column per week and a row
    per weekday, Monday first, each month named over the week that holds its
    first day, and a day without a row left blank. With `x` and `y`, the columns and rows are
    those keys' values, in the order they first appear.

    The cells are square, up to 34 pixels, and seven blues span the lowest
    value to the highest; the legend under them shows the two, so the
    colour isn't read alone. `prefix`, `suffix` and `decimals` go round
    every value. `label` names the grid for screen readers and the table.
    With no rows it shows `empty`.

    Hovering or tapping a cell shows its value under the grid. The grid
    takes the focus, and the arrow keys, Home and End move from cell to cell
    through the ones with values, by date or along the rows, each said by
    screen readers ("Mon, Nov 23: $3,790"). The Table button lists every
    value."""
    active, set_active = state(-1)
    showing_table, set_showing_table = state(False)
    calendar = date != ""
    columns = [] if calendar else _chart_firsts([row[x] for row in rows])
    lines = [] if calendar else _chart_firsts([row[y] for row in rows])
    placed = (
        _chart_calendar(rows, date, value)
        if calendar
        else sorted(
            [
                {"col": columns.index(row[x]), "row": lines.index(row[y]), "name": f"{row[y]}, {row[x]}", "month": "", "value": row[value]}
                for row in rows
            ],
            key=lambda cell: cell["row"] * 100000 + cell["col"],
        )
    )
    count = len(placed)
    values = [cell["value"] for cell in placed]
    low, high = min(values, default=0), max(values, default=0)
    cells = [
        {
            "name": cell["name"],
            "shown": _chart_number(cell["value"], prefix, suffix, decimals),
            "fill": _chart_heat(cell["value"], low, high),
            "place": f"grid-column: {cell['col'] + 2}; grid-row: {cell['row'] + 2}",
            "month": cell["month"],
            "col": cell["col"],
        }
        for cell in placed
    ]
    wide = (max([cell["col"] for cell in placed], default=0) + 1) if calendar else len(columns)
    tall = 7 if calendar else len(lines)
    every = 1 if wide <= 12 else (wide + 7) // 8
    said = [f"{cell['name']}: {cell['shown']}" for cell in cells]
    return (
        div(
            className=merge_classes("rounded-2xl px-5 py-10 text-center text-sm text-zinc-500 dark:text-zinc-400 " + SURFACE, className),
            children=[span(empty)],
        )
        if not count
        else div(
            className=merge_classes("@container flex w-full flex-col gap-2", className),
            children=[
                _ChartHeader([], showing_table, lambda: set_showing_table(not showing_table)),
                Table(
                    ([{"key": "name", "label": "Date", "sortable": False}] if calendar else [{"key": "name", "label": f"{y.replace('_', ' ').capitalize()}, {x.replace('_', ' ')}", "sortable": False}])
                    + [{"key": "shown", "label": value.replace("_", " ").capitalize(), "align": "right", "sortable": False}],
                    cells,
                    label=label,
                )
                if showing_table
                else div(
                    className="flex flex-col gap-3",
                    children=[
                        div(
                            role="group",
                            aria_label=f"{label}: {count} values. The arrow keys read each one." if label else f"{count} values. The arrow keys read each one.",
                            tabindex="0",
                            on_keydown=lambda key: set_active(_chart_move(key, active, count)),
                            on_focus=lambda: set_active(0) if active < 0 else None,
                            on_pointerleave=lambda: set_active(-1),
                            on_focusout=lambda: set_active(-1),
                            style=f"display: grid; grid-template-columns: auto repeat({wide}, minmax(0, 1fr)); gap: 3px; max-width: calc({wide} * 37px + 3rem)",
                            className="rounded-sm focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-accent/50",
                            children=[
                                # The weekdays, or the rows' names, down the side.
                                span(
                                    _CHART_WEEKDAYS[r] if calendar else str(lines[r]),
                                    key=f"row-{r}",
                                    aria_hidden="true",
                                    style=f"grid-column: 1; grid-row: {r + 2}; align-self: center; padding-right: 6px; white-space: nowrap",
                                    className="text-[11px] leading-none text-zinc-500 dark:text-zinc-400",
                                )
                                for r in range(tall)
                                if not calendar or r % 2 == 0
                            ]
                            # The months, or the columns' names, along the top.
                            + [
                                span(
                                    cell["month"],
                                    key=f"month-{cell['col']}",
                                    aria_hidden="true",
                                    style=f"grid-column: {cell['col'] + 2} / span 3; grid-row: 1; white-space: nowrap",
                                    className="text-[11px] leading-none text-zinc-500 dark:text-zinc-400",
                                )
                                for cell in cells
                                if cell["month"]
                            ]
                            + [
                                span(
                                    str(columns[c]),
                                    key=f"col-{c}",
                                    aria_hidden="true",
                                    style=f"grid-column: {c + 2}; grid-row: 1; text-align: center; white-space: nowrap",
                                    className="text-[11px] leading-none text-zinc-500 dark:text-zinc-400",
                                )
                                for c in range(wide)
                                if not calendar and c % every == 0
                            ]
                            + [
                                div(
                                    key=f"cell-{i}",
                                    aria_hidden="true",
                                    on_mouseenter=lambda: set_active(i),
                                    on_click=lambda: set_active(i),
                                    style=cell["place"] + "; aspect-ratio: 1; border-radius: 4px; max-width: 34px",
                                    className="forced-colors:border "
                                    + cell["fill"]
                                    + (" outline-2 outline-offset-1 outline-zinc-900 dark:outline-zinc-100" if active == i else ""),
                                )
                                for i, cell in enumerate(cells)
                            ],
                        ),
                        # The active cell's value, and the legend of the blues.
                        div(
                            className="flex flex-wrap items-center justify-between gap-x-6 gap-y-2 text-xs text-zinc-500 dark:text-zinc-400",
                            children=[
                                span(said[active] if active >= 0 else "", aria_hidden="true", className="min-h-4 font-medium text-zinc-900 dark:text-zinc-100"),
                                # In a very narrow chart the words go; the two values still say which end is which.
                                div(
                                    aria_hidden="true",
                                    className="flex flex-wrap items-center gap-1",
                                    children=[span("Less", className="@max-xs:hidden"), span(_chart_number(low, prefix, suffix, decimals), className="tabular-nums")]
                                    + [span(key=fill, className="size-2.5 rounded-[3px] forced-colors:border " + fill) for fill in _CHART_HEAT]
                                    + [span(_chart_number(high, prefix, suffix, decimals), className="tabular-nums"), span("More", className="@max-xs:hidden")],
                                ),
                            ],
                        ),
                    ],
                ),
                div(said[active] if active >= 0 and not showing_table else "", aria_live="polite", className="sr-only"),
            ],
        )
    )
