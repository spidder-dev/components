from __future__ import annotations

from json import dumps
from typing import Callable
from urllib.parse import quote

from spidder import (
    Element,
    after,
    button,
    component,
    div,
    download,
    fetch,
    focus,
    merge_classes,
    p,
    span,
    state,
    td,
    tfoot,
    th,
    tr,
    unique_id,
)

from .alert import Alert
from .button import Button
from .chart_cell import ChartCell
from .date_picker import _calendar_short
from .spinner import Spinner
from .styles import ACCENT_RING, SURFACE
from .table import _TableEmpty, _TableFooter, _TableGrid
from .text_field import TextField


@component
def DataTable(
    url: str,
    columns: list = None,
    label: str = "",
    empty: str = "Nothing here yet",
    striped: bool = False,
    cell: Callable[[dict, str], Element] = None,
    search: bool = False,
    download: bool = False,
    page_size: int = 50,
    headers: dict = None,
    className: str = "",
):
    """A table of rows that stay on your server, however many there are: it
    asks for one page at a time, and again when someone sorts or turns the
    page. `url` is a route made with `table_route`::

        # On your server
        from spidder.server import table_route
        table_route(app, "/api/sales", df, columns=["order", "date", "total"])

        # In your app
        DataTable("/api/sales", label="Sales")

    The server says which columns there are, with their labels and types:
    numbers go to the right, a date shows as "24 Dec 2026", a time as it was
    sent ("24 Dec 2026, 18:00", with its offset if it has one), and a
    missing value as "–".

    `columns` changes how some of them look, as a list of `Table`'s column
    dicts. Name only those you change, by their `key`::

        DataTable("/api/sales", columns=[
            {"key": "total", "label": "Total (USD)", "format": lambda value: f"${value:,.2f}"},
            {"key": "status", "badge": {"Paid": "green"}},
        ])

    One the server doesn't send comes last, for `cell` to fill:
    `{"key": "actions", "label": "", "sortable": False}`. `cell`, `label`,
    `empty` and `striped` are as in `Table`.

    `search=True` puts a search box above the rows. It looks in the text
    columns, for the letters in any case, and asks a quarter of a second
    after the last key rather than at every one.

    A column's `"filter"` puts a Filters button there, which opens a panel to
    narrow the rows by it::

        DataTable("/api/sales", columns=[
            {"key": "status", "filter": ["Open", "Paid", None]},
            {"key": "total", "filter": True},
            {"key": "date", "filter": True},
        ])

    A list is the choices to turn on and off: `None` is a missing value, and
    each reads as it does in the table. `True` gives "from" and "to" for
    numbers and dates, both included, and Yes and No for true or false.

    A column's `"chart"` draws a small chart in each row, from a list of
    numbers the row holds, such as a customer's sales month by month, or from
    one number out of 100::

        DataTable("/api/customers", columns=[
            {"key": "sales", "chart": "line", "label": "Last 12 months"},
            {"key": "profit", "chart": "bars"},
            {"key": "stock", "chart": "progress"},
        ])

    `ChartCell` says what else such a column can have. A column of lists
    can't be sorted: put a number beside it to sort by.

    A route with `totals=["price"]` has a row of totals under the others: the
    sums over every row that matches the search and the filters, not only the
    page, each with its column's `format`.

    `download=True` puts a Download button there: every row that matches the
    search and the filters, in the order showing, as a CSV that opens in
    Excel. The server says how many rows that is at most (`table_route`'s
    `download=`), and when there are more, so does the button, before anyone
    clicks it.

    The rows stay while the next ones load. If they can't, it says why, with
    a button to try again; without sign-in (401) or access (403), it says
    that instead. `headers` are sent with each request, such as a sign-in
    token's: `headers={"Authorization": f"Bearer {token}"}`."""
    sort_by, set_sort_by = state("")
    descending, set_descending = state(False)
    sought, set_sought = state("")
    # As the server takes them: {"status": ["Open"], "total": {"min": 10}}.
    filters, set_filters = state({})
    filtering, set_filtering = state(False)
    # Clearing the filters makes their boxes anew, empty.
    cleared, set_cleared = state(0)
    opener = unique_id("table-filters")
    # The page turned to, and of what: another address or search starts at its
    # first.
    turned, set_turned = state({"of": "", "page": 1})
    route = url + ("&" if "?" in url else "?")
    view = (f"&sort={quote(sort_by, safe='')}&dir={'desc' if descending else 'asc'}" if sort_by else "") + (
        f"&search={quote(sought, safe='')}" if sought else ""
    ) + (f"&filters={quote(dumps(filters, ensure_ascii=False), safe='')}" if filters else "")
    asked = f"{route}size={page_size}{view}"
    page = turned["page"] if turned["of"] == asked else 1
    answer, loading, error, reload = fetch(f"{asked}&page={page}", headers=headers)

    own = {column["key"]: column for column in columns or []}
    narrows = any(column.get("filter") for column in columns or [])
    sent = [column["key"] for column in answer["columns"]] if answer else []
    shown = [
        {**column, **_sent_as(column["type"]), **({"align": "left"} if own.get(column["key"], {}).get("chart") else {}), **own.get(column["key"], {})}
        for column in answer["columns"]
    ] + [column for column in columns or [] if column["key"] not in sent] if answer else []
    by_key = {column["key"]: column for column in shown}
    filterable = [{**column, "made": cleared} for column in shown if column.get("filter") and column["key"] in sent]
    # The first row's number; the server's page, which past the end is the last.
    first = (answer["page"] - 1) * answer["size"] + 1 if answer else 1
    total = answer["total"] if answer else 0
    nothing = f"No matches for “{sought}”" if sought else "No matches" if filters else empty
    refused = _table_refused(error)
    # A route with no download doesn't say how many rows one gives.
    most = answer.get("download", 0) if answer and download else 0

    def sort(key: str):
        again = sort_by == key
        stop = again and descending
        set_sort_by("" if stop else key)
        set_descending(again and not stop)
        set_turned({"of": "", "page": 1})

    def clear():
        set_filters({})
        set_cleared(cleared + 1)
        # The button that did this goes, with the filters.
        focus(opener)

    return div(
        aria_busy="true" if loading else "false",
        className=merge_classes("relative overflow-hidden rounded-2xl " + SURFACE, className),
        children=[
            # What a screen reader hears as rows come and go.
            p(
                "Loading"
                if loading
                else ""
                if error or not answer
                else f"Showing {first:,}–{first + len(answer['rows']) - 1:,} of {total:,}"
                if total
                else nothing,
                role="status",
                className="sr-only",
            ),
            div(
                className="flex flex-wrap items-center gap-3 border-b border-zinc-950/[0.06] dark:border-white/10 p-3",
                children=[
                    _TableSearch(f"Search {label}" if label else "Search", sought, set_sought) if search else None,
                    Button(
                        f"Filters ({len(filters)})" if filters else "Filters",
                        on_click=lambda: set_filtering(not filtering),
                        variant="secondary",
                        end_icon="chevron-up" if filtering else "chevron-down",
                        expanded=filtering,
                        disabled=not filterable,
                        id=opener,
                    )
                    if narrows
                    else None,
                    _TableDownload(f"{route}format=csv{view}", headers, most, total, loading) if most else None,
                ],
            )
            if (search or narrows or most) and not refused
            else None,
            div(
                # Hidden, not gone: what is typed in its boxes stays.
                hidden=not filtering,
                className="border-b border-zinc-950/[0.06] dark:border-white/10 bg-zinc-50/70 dark:bg-white/[0.02] p-4",
                children=[
                    div(
                        className="flex flex-wrap items-end gap-x-8 gap-y-5",
                        children=[
                            _TableFilter(
                                column,
                                filters.get(column["key"]),
                                lambda value: set_filters(_table_filters(filters, column["key"], value)),
                                key=f"{column['made']} {column['key']}",
                            )
                            for column in filterable
                        ],
                    ),
                    div(className="-ml-3 mt-4", children=[Button("Clear filters", on_click=clear, variant="ghost", size="sm")])
                    if filters
                    else None,
                ],
            )
            if filterable and not refused
            else None,
            div(
                className="p-4",
                children=[
                    Alert(refused, tone="warning")
                    if refused
                    else Alert(
                        "The rows didn't load",
                        tone="error",
                        children=div(
                            className="flex flex-col items-start gap-3",
                            children=[
                                p(error),
                                Button("Try again", on_click=reload, variant="secondary", size="sm"),
                            ],
                        ),
                    )
                ],
            )
            if error
            else None,
            div(
                # relative: see Table. The dimming waits, so a quick answer doesn't flicker.
                className="relative overflow-x-auto transition-opacity motion-reduce:transition-none "
                + ("opacity-50 delay-200" if loading else ""),
                children=[
                    _TableGrid(
                        shown,
                        answer["rows"],
                        sort_by,
                        descending,
                        sort,
                        # A column with no chart gets the table's own cell from ChartCell.
                        lambda row, key: cell(row, key) or ChartCell(by_key[key], row) if cell else ChartCell(by_key[key], row),
                        striped,
                        label,
                        children=[_TableTotals(shown, answer["totals"]) if total and answer.get("totals") else None],
                    ),
                    _TableEmpty(nothing) if not total else None,
                ],
            )
            if answer and not refused
            else div(
                className="flex justify-center py-14",
                aria_hidden="true",
                children=[Spinner("Loading")],
            )
            if loading
            else None,
            _TableFooter(
                first,
                first + len(answer["rows"]) - 1,
                f"{total:,}",
                page if loading else answer["page"],
                (total + answer["size"] - 1) // answer["size"],
                lambda number: set_turned({"of": asked, "page": number}),
                label,
            )
            if answer and not refused and total > answer["size"]
            else None,
        ],
    )


@component
def _TableTotals(columns: list, totals: dict):
    """The sums the server sent, each under its column."""

    def text(column: dict) -> str:
        value = totals.get(column["key"])
        return "–" if value is None else column["format"](value) if column.get("format") else str(value)

    first = columns[0]
    return tfoot(
        className="border-t border-zinc-950/[0.06] dark:border-white/10 bg-zinc-50/80 dark:bg-zinc-800/40 "
        "font-semibold text-zinc-950 dark:text-zinc-50",
        children=[
            tr(
                children=[
                    th(
                        f"Total {text(first)}" if first["key"] in totals else "Total",
                        scope="row",
                        className="px-5 py-3.5 text-left font-semibold whitespace-nowrap tabular-nums",
                    ),
                    [
                        td(
                            text(column) if column["key"] in totals else "",
                            key=column["key"],
                            className="px-5 py-3.5 whitespace-nowrap tabular-nums "
                            + ("text-right" if column.get("align", "left") == "right" else ""),
                        )
                        for column in columns[1:]
                    ],
                ]
            )
        ],
    )


@component
def _TableSearch(name: str, sought: str, on_search: Callable[[str], None]):
    """The search box, which waits for a pause in the typing: a request that
    is cancelled still costs the server its work."""
    typed, set_typed = state(sought)
    return div(
        className="w-full max-w-xs",
        children=[
            TextField(typed, set_typed, placeholder=name, type="search", icon="search", autocomplete="off"),
            # Each new text starts its own wait, and ends the one before it.
            div(
                hidden=True,
                children=[_TableSearchWait(lambda: on_search(text), key=text) for text in [typed] if text != sought],
            ),
        ],
    )


@component
def _TableSearchWait(on_pause: Callable[[], None]):
    after(0.25, lambda: on_pause())
    return span()


def _table_filters(filters: dict, key: str, value) -> dict:
    """`filters` with this column's changed, or without it."""
    rest = {name: filters[name] for name in filters if name != key}
    return {**rest, key: value} if value else rest


@component
def _TableFilter(column: dict, value, on_change: Callable[[object], None]):
    """What narrows the rows by one column: its choices, or a from and a to."""
    name = column["label"] or column["key"]
    kind = column["type"]
    choices = column["filter"] if column["filter"] is not True else [True, False] if kind == "bool" else []
    ranged = not choices and (kind == "number" or kind == "date" or kind == "datetime")
    group = unique_id("table-filter")
    chosen = value or []
    return div(
        className="min-w-0",
        children=[
            _TableRange(name, kind == "number", value or {}, on_change)
            if ranged
            else div(
                role="group",
                aria_labelledby=group,
                className="flex flex-col gap-1.5",
                children=[
                    span(name, id=group, className="text-sm font-medium text-zinc-800 dark:text-zinc-200"),
                    div(
                        className="flex min-h-10 flex-wrap items-center gap-2",
                        children=[
                            [
                                button(
                                    "No value" if choice is None else column["format"](choice) if column.get("format") else str(choice),
                                    type="button",
                                    aria_pressed="true" if choice in chosen else "false",
                                    on_click=lambda: on_change([one for one in choices if (one in chosen) != (one == choice)]),
                                    className="h-8 cursor-pointer rounded-full px-3 text-sm ring-1 ring-inset transition motion-reduce:transition-none "
                                    + ACCENT_RING
                                    + (
                                        " bg-accent text-accent-contrast ring-accent-strong forced-colors:border-4"
                                        if choice in chosen
                                        else " bg-white text-zinc-700 ring-zinc-950/12 hover:ring-zinc-950/25 forced-colors:border "
                                        "dark:bg-zinc-900 dark:text-zinc-300 dark:ring-white/[0.17] dark:hover:ring-white/[0.28]"
                                    ),
                                )
                                for choice in choices
                            ],
                            p('A text column needs its choices: "filter": ["Open", "Paid"]', className="text-sm text-zinc-500 dark:text-zinc-400")
                            if not choices
                            else None,
                        ],
                    ),
                ],
            )
        ],
    )


@component
def _TableRange(name: str, number: bool, value: dict, on_change: Callable[[dict], None]):
    """A from and a to, either of which can be empty. Both wait for a pause
    in the typing, as the search does."""
    low, set_low = state("")
    high, set_high = state("")
    kind = "number" if number else "date"
    width = "w-32" if number else "w-38"
    asked = _table_range(low, high, number)
    return div(
        className="flex flex-wrap items-end gap-3",
        children=[
            div(className=width, children=[TextField(low, set_low, label=f"{name} from", type=kind)]),
            div(className=width, children=[TextField(high, set_high, label=f"{name} to", type=kind)]),
            div(
                hidden=True,
                children=[_TableSearchWait(lambda: on_change(asked), key=text) for text in [f"{low} {high}"] if asked != value],
            ),
        ],
    )


def _table_range(low: str, high: str, number: bool) -> dict:
    """The from and the to, as the server takes them."""
    return {
        **({"min": float(low) if number else low} if low else {}),
        **({"max": float(high) if number else high} if high else {}),
    }


@component
def _TableDownload(url: str, headers: dict, most: int, total: int, loading: bool):
    """Saves the rows as a CSV, with the headers the table's rows come with."""
    save, saving, error = download(url, headers=headers)
    return div(
        className="ml-auto flex flex-wrap items-center justify-end gap-3",
        children=[
            span(
                _table_refused(error) or f"The download didn't work: {error}",
                role="alert",
                className="text-sm text-red-700 dark:text-red-400",
            )
            if error
            else None,
            Button(
                f"Download first {most:,} rows" if total > most else "Download",
                on_click=save,
                icon="download",
                variant="secondary",
                loading=saving,
                # Until the new rows say how many there are.
                disabled=loading,
            ),
        ],
    )


def _table_refused(error: str) -> str:
    """What to say when the server won't show someone the rows. `error`
    starts with the answer's status."""
    return (
        ""
        if not error
        else "You need to sign in to see this."
        if error.startswith("401")
        else "You don't have access to this."
        if error.startswith("403")
        else ""
    )


def _sent_as(kind: str) -> dict:
    """How `DataTable` shows a column of this type, unless told otherwise."""
    return (
        {"align": "right"}
        if kind == "number"
        else {"sortable": False}
        if kind == "numbers"
        else {"format": _sent_date}
        if kind == "date" or kind == "datetime"
        else {"format": lambda value: "Yes" if value else "No"}
        if kind == "bool"
        else {}
    )


def _sent_date(value: str) -> str:
    """`"2026-12-24T18:00:31+05:30"` as "24 Dec 2026, 18:00 +05:30". Read from
    the text: JavaScript would move a date to the viewer's zone, and show the
    day before in New York."""
    day = _calendar_short(value[:10])
    if len(value) < 16:
        return day
    # The offset, after the seconds and any part of one.
    offset = value[-6:] if len(value) > 19 and value[-3] == ":" else ""
    return f"{day}, {value[11:16]}" + (" UTC" if offset == "+00:00" else f" {offset}" if offset else "")
