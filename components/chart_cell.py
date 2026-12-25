from __future__ import annotations

from spidder import component, div, merge_classes, path, span, state, svg

from .table import TableCell

# A small chart's height in pixels: an Avatar's, so it doesn't make its row taller.
_CELL_CHART_HEIGHT = 28


@component
def ChartCell(column: dict, row: dict, className: str = ""):
    """A small chart in a table's cell, beside the numbers it explains. A
    `DataTable` draws one in each column that has a `"chart"`::

        DataTable("/api/customers", columns=[
            {"key": "sales", "chart": "line", "label": "Last 12 months"},
            {"key": "stock", "chart": "progress"},
        ])

    In a `Table`, put it there with `cell`::

        SALES = {"key": "sales", "chart": "bars", "label": "Sales", "sortable": False}

        Table([NAME, SALES], rows, cell=lambda row, key: ChartCell(SALES, row) if key == "sales" else None)

    `column["chart"]` is one of:

    - `"line"`, for a trend: the row's value is a list of numbers;
    - `"bars"`, for amounts, one bar each, up from zero or down for a
      negative one: a list of numbers too, up to about 40;
    - `"progress"`, for one number out of 100, with its percentage beside it.

    The column can also have:

    - `"max"`: the value at the top of a line or bars, or at the end of the
      progress, `"max": 1` for a share. Without it, progress goes to 100, and
      each row's line or bars to its own highest: compare their shapes, and
      read the size from a number beside them;
    - `"points"`: what each value in the list is, `["Jan", "Feb", "Mar"]`, for
      the tooltip;
    - `"format"`: a function that gives the text to show for each value.

    Lines and bars start from zero, so a steady row looks steady. Hovering or
    tapping one shows the value there. `None` in a list is a gap, and a row
    with no value shows "–". Screen readers hear the first and last values,
    the highest and the lowest."""
    value = row[column["key"]]
    chart = column.get("chart", "")
    listed = isinstance(value, list)
    there = listed and any(number is not None for number in value)
    return (
        _CellProgress(value, column.get("max") or 100, column, className)
        if chart == "progress" and isinstance(value, (int, float))
        else _CellTrend(value, chart == "bars", column, className)
        if there and (chart == "line" or chart == "bars")
        # A list with nothing in it is a missing value.
        else TableCell(column, {column["key"]: None} if listed and not there else row, className=className)
    )


def _cell_said(column: dict, value) -> str:
    """One value as the chart's tooltip says it."""
    return "–" if value is None else column["format"](value) if column.get("format") else str(value)


@component
def _CellProgress(value: float, most: float, column: dict, className: str = ""):
    return div(
        className=merge_classes("flex items-center gap-2.5", className),
        children=[
            div(
                aria_hidden="true",
                className="h-2 w-16 shrink-0 overflow-hidden rounded-full bg-zinc-950/[0.08] dark:bg-white/[0.12] sm:w-23 "
                "forced-colors:border forced-colors:border-[color:CanvasText]",
                children=[
                    div(
                        style=f"width: {round(min(max(value / most, 0), 1) * 100, 1)}%",
                        className="h-full rounded-full bg-accent forced-colors:bg-[CanvasText]",
                    )
                ],
            ),
            span(
                column["format"](value) if column.get("format") else f"{round(value / most * 100)}%",
                className="tabular-nums",
            ),
        ],
    )


def _cell_path(places: list, zero: float, filled: bool) -> str:
    """The line through `places`, each `[x, y]` or `None` for a gap, or the
    area between that line and `zero`."""
    parts = []
    for i, place in enumerate(places):
        if place:
            x, y = place
            starts = i == 0 or not places[i - 1]
            ends = i == len(places) - 1 or not places[i + 1]
            # h0: a value between two gaps is a dot.
            parts.append((f"M{x},{zero} L{x},{y}" if filled else f"M{x},{y} h0") if starts else f"L{x},{y}")
            if filled and ends:
                parts.append(f"L{x},{zero} Z")
    return " ".join(parts)


@component
def _CellTrend(values: list, bars: bool, column: dict, className: str = ""):
    active, set_active = state(-1)
    count = len(values)
    there = [value for value in values if value is not None]
    names = column.get("points") or []
    low = min(0, min(there))
    # Nothing but zeros is a flat line at the bottom.
    high = max(0, max(there), column.get("max") or 0) or (0 if low else 1)
    # Room for the line's own thickness and its dots.
    edge = 0 if bars else 4
    room = (_CELL_CHART_HEIGHT - 2 * edge) / (high - low)
    zero = round(edge + high * room, 1)
    places = [None if value is None else [round((i + 0.5) / count * 100, 2), round(edge + (high - value) * room, 1)] for i, value in enumerate(values)]
    last = max([i for i, value in enumerate(values) if value is not None])
    first_said, last_said = _cell_said(column, there[0]), _cell_said(column, there[-1])
    return div(
        role="img",
        aria_label=f"From {first_said} to {last_said}, highest {_cell_said(column, max(there))}, lowest {_cell_said(column, min(there))}"
        if len(there) > 1
        else first_said,
        style=f"height: {_CELL_CHART_HEIGHT}px",
        # Out of the text's line height, so the row stays as tall as one with an Avatar.
        className=merge_classes("relative -my-1 flex w-20 outline-none sm:w-33", className),
        # Not on_mouseleave: phones send one right after a tap, and the value
        # would only flash. A tap gives the chart focus, and one elsewhere takes it.
        tabindex="-1",
        on_pointerleave=lambda: set_active(-1),
        on_focusout=lambda: set_active(-1),
        children=[
            svg(
                aria_hidden="true",
                view_box=f"0 0 100 {_CELL_CHART_HEIGHT}",
                preserve_aspect_ratio="none",
                className="absolute inset-0 size-full overflow-visible",
                children=[
                    path(d=_cell_path(places, zero, True), className="fill-accent opacity-10 forced-colors:hidden"),
                    path(
                        d=_cell_path(places, zero, False),
                        fill="none",
                        stroke_width="2",
                        stroke_linejoin="round",
                        stroke_linecap="round",
                        vector_effect="non-scaling-stroke",
                        className="stroke-accent forced-colors:stroke-[CanvasText]",
                    ),
                ],
            )
            if not bars
            else None,
            [
                div(
                    key=str(i),
                    className="relative flex-1",
                    on_mouseenter=lambda: set_active(i),
                    on_click=lambda: set_active(i),
                    children=[
                        div(
                            # A pixel at least, so zero isn't a gap.
                            style=f"top: {round(zero - max(value * room, 1) if value >= 0 else zero, 1)}px; height: {round(max(abs(value) * room, 1), 1)}px",
                            className="absolute inset-x-0 forced-colors:bg-[CanvasText] "
                            + ("mr-px " if count > 24 else "mr-[2px] ")
                            + ("rounded-t-[2px] bg-accent " if value >= 0 else "rounded-b-[2px] bg-[#e5484d] ")
                            + ("opacity-60" if active == i else ""),
                        )
                        if bars and value is not None
                        else None
                    ],
                )
                for i, value in enumerate(values)
            ],
            [
                _CellDot(places[i], key=f"dot {i}")
                for i in ([last] if active == -1 or active == last or not places[active] else [last, active])
            ]
            if not bars
            else None,
            span(
                (f"{names[active]}: " if active < len(names) else "") + _cell_said(column, values[active]),
                aria_hidden="true",
                style=f"left: {(active + 0.5) / count * 100}%; transform: translateX({_cell_shift((active + 0.5) / count)})",
                className="pointer-events-none absolute bottom-full z-10 mb-1 rounded-md bg-zinc-900 px-2 py-1 text-xs font-medium "
                "whitespace-nowrap text-white tabular-nums shadow-md dark:bg-zinc-100 dark:text-zinc-900 forced-colors:border",
            )
            if active >= 0 and active < count
            else None,
        ],
    )


def _cell_shift(at: float) -> str:
    """How far a tooltip moves back from its point, so it stays by the chart:
    a first column's would be cut off at the table's edge."""
    return "-12px" if at < 0.2 else "calc(-100% + 12px)" if at > 0.8 else "-50%"


@component
def _CellDot(place: list):
    return span(
        aria_hidden="true",
        style=f"left: {place[0]}%; top: {place[1]}px",
        className="pointer-events-none absolute size-[7px] -translate-x-1/2 -translate-y-1/2 rounded-full bg-accent "
        "ring-2 ring-white dark:ring-zinc-900 forced-colors:bg-[CanvasText]",
    )
