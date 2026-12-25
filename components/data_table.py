from __future__ import annotations

from json import dumps
from typing import Callable
from urllib.parse import quote, quote_plus

from spidder import (
    Element,
    after,
    button,
    component,
    div,
    download,
    fetch,
    focus,
    location,
    merge_classes,
    navigate,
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
    link: bool | str = False,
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

    `link=True` keeps what is showing in the page's link: the sorting, the
    search, the filters and the page. A refresh and the Back button return to
    it, and someone who opens a copied link sees the same::

        DataTable("/api/orders", search=True, link=True)
        # /orders?search=kite&status=Open,Late&total=500..&sort=total&dir=desc&page=2

    Anything else in the link stays. When the page has two such tables, or
    keeps a word of its own there that is also a column's, give the table a
    name to write in front of its words: `link="orders"` gives
    `orders.sort=total`. The link has the words someone searches for, and the
    browser's history keeps them. It doesn't have the rows: the server
    decides who sees those, as before.

    `download=True` puts a Download button there: every row that matches the
    search and the filters, in the order showing, as a CSV that opens in
    Excel. The server says how many rows that is at most (`table_route`'s
    `download=`), and when there are more, so does the button, before anyone
    clicks it.

    The rows stay while the next ones load. If they can't, it says why, with
    a button to try again; without sign-in (401) or access (403), it says
    that instead. `headers` are sent with each request, such as a sign-in
    token's: `headers={"Authorization": f"Bearer {token}"}`."""
    # What is showing, when it isn't in the link: see _TableShown.
    kept, set_kept = state({})
    return (
        _TableInLink(
            "" if link is True else f"{link}.",
            url=url,
            columns=columns,
            label=label,
            empty=empty,
            striped=striped,
            cell=cell,
            search=search,
            download=download,
            page_size=page_size,
            headers=headers,
            className=className,
        )
        if link
        else _TableShown(
            kept,
            lambda changes, again: set_kept({**kept, **changes}),
            linked=False,
            url=url,
            columns=columns,
            label=label,
            empty=empty,
            striped=striped,
            cell=cell,
            search=search,
            download=download,
            page_size=page_size,
            headers=headers,
            className=className,
        )
    )


@component
def _TableInLink(
    prefix: str,
    url: str,
    columns: list,
    label: str,
    empty: str,
    striped: bool,
    cell: Callable[[dict, str], Element],
    search: bool,
    download: bool,
    page_size: int,
    headers: dict,
    className: str = "",
):
    """The table with what is showing in the page's address. On its own,
    since an app that reads its address handles its own links: a table that
    doesn't need that leaves them to the browser."""
    _, query = location()

    def show(changes: dict, again: bool):
        written = {prefix + name: changes[name] for name in changes}
        after_it = {**query, **written}
        # A word of the page's own stays, even with nothing after its "=".
        words = [
            f"{quote_plus(name)}={quote_plus(after_it[name], safe=',')}"
            for name in after_it
            if after_it[name] or name not in written
        ]
        to = "?" + "&".join(words)
        if again:
            navigate(to, replace=True, scroll=False)
        else:
            navigate(to, scroll=False)

    return _TableShown(
        {name[len(prefix) :]: query[name] for name in query if name.startswith(prefix)},
        show,
        linked=True,
        url=url,
        columns=columns,
        label=label,
        empty=empty,
        striped=striped,
        cell=cell,
        search=search,
        download=download,
        page_size=page_size,
        headers=headers,
        className=className,
    )


@component
def _TableShown(
    showing: dict,
    on_show: Callable[[dict, bool], None],
    linked: bool,
    url: str,
    columns: list,
    label: str,
    empty: str,
    striped: bool,
    cell: Callable[[dict, str], Element],
    search: bool,
    download: bool,
    page_size: int,
    headers: dict,
    className: str = "",
):
    """The table itself. `showing` is what it shows, as a link has it:
    `{"sort": "total", "dir": "desc", "status": "Open,Late", "total": "500..",
    "page": "2"}`. `on_show` is given what changes, with "" for what goes, and
    whether that goes on with the change before it, as more typing does: then
    it is one step for the Back button."""
    sort_by = showing.get("sort", "")
    descending = showing.get("dir", "") == "desc"
    sought = showing.get("search", "")
    filters = _shown_filters(showing, columns or [])
    filtering, set_filtering = state(False)
    opener = unique_id("table-filters")
    # The page is of one address: another starts at its first. In a link, the
    # link says, so that Back returns to the page it left.
    source = f"{url} {page_size}"
    turned_in, set_turned_in = state(source)
    turned = showing.get("page", "")
    page = max(1, int(turned)) if turned.isdecimal() and (linked or turned_in == source) else 1
    route = url + ("&" if "?" in url else "?")
    view = (f"&sort={quote(sort_by, safe='')}&dir={'desc' if descending else 'asc'}" if sort_by else "") + (
        f"&search={quote(sought, safe='')}" if sought else ""
    ) + (f"&filters={quote(dumps(filters, ensure_ascii=False), safe='')}" if filters else "")
    answer, loading, error, reload = fetch(f"{route}size={page_size}{view}&page={page}", headers=headers)

    own = {column["key"]: column for column in columns or []}
    narrows = any(column.get("filter") for column in columns or [])
    sent = [column["key"] for column in answer["columns"]] if answer else []
    shown = [
        {**column, **_sent_as(column["type"]), **({"align": "left"} if own.get(column["key"], {}).get("chart") else {}), **own.get(column["key"], {})}
        for column in answer["columns"]
    ] + [column for column in columns or [] if column["key"] not in sent] if answer else []
    by_key = {column["key"]: column for column in shown}
    filterable = [column for column in shown if column.get("filter") and column["key"] in sent]
    # The first row's number; the server's page, which past the end is the last.
    first = (answer["page"] - 1) * answer["size"] + 1 if answer else 1
    total = answer["total"] if answer else 0
    nothing = f"No matches for “{sought}”" if sought else "No matches" if filters else empty
    refused = _table_refused(error)
    # A route with no download doesn't say how many rows one gives.
    most = answer.get("download", 0) if answer and download else 0

    unfiltered = {_link_name(column["key"]): "" for column in columns or [] if column.get("filter")}

    def show(changes: dict, typing: bool):
        # Any other change starts at the first page again.
        set_turned_in(source)
        on_show({"page": "", **changes}, typing and all(changes[name] and showing.get(name) for name in changes))

    def sort(key: str):
        again = sort_by == key
        stop = again and descending
        show({"sort": "" if stop else key, "dir": "desc" if again and not stop else ""}, False)

    def clear():
        show(unfiltered, False)
        # The button that did this goes, with the filters.
        focus(opener)

    def start_over():
        show({"sort": "", "dir": "", "search": "", **unfiltered}, False)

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
                    _TableSearch(f"Search {label}" if label else "Search", sought, lambda text: show({"search": text}, True)) if search else None,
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
                                showing.get(_link_name(column["key"]), ""),
                                lambda text, typing: show({_link_name(column["key"]): text}, typing),
                                key=column["key"],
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
                                div(
                                    className="flex flex-wrap gap-2",
                                    children=[
                                        Button("Try again", on_click=reload, variant="secondary", size="sm"),
                                        # A link that someone changed can ask for a column that isn't there.
                                        Button("Start over", on_click=start_over, variant="ghost", size="sm") if linked and (view or page > 1) else None,
                                    ],
                                ),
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
                lambda number: show({"page": str(number) if number > 1 else ""}, False),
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
    # What is typed and not searched for yet, or None.
    typed, set_typed = state(None)
    now = sought if typed is None else typed

    def search():
        on_search(now)
        set_typed(None)

    return div(
        className="w-full max-w-xs",
        children=[
            TextField(now, set_typed, placeholder=name, type="search", icon="search", autocomplete="off"),
            # Each new text starts its own wait, and ends the one before it.
            div(hidden=True, children=[_TableSearchWait(search, key=text) for text in [now] if text != sought]),
        ],
    )


@component
def _TableSearchWait(on_pause: Callable[[], None]):
    after(0.25, lambda: on_pause())
    return span()


def _link_name(key: str) -> str:
    """What a column's filter is called in a link, where these four words are
    the table's own."""
    return f"filter.{key}" if key in ["sort", "dir", "search", "page"] else key


def _choice_text(choice) -> str:
    """A choice as a link has it. Commas go between choices."""
    return "none" if choice is None else "yes" if choice is True else "no" if choice is False else str(choice).replace(",", "%2C")


def _range_end(text: str):
    """One end of a range: a date as it is written, a number, or None for
    anything else. The server says which its column takes."""
    if len(text) == 10 and text[4] == "-" and text[7] == "-":
        return text
    try:
        value = float(text)
    except ValueError:
        return None
    return value if abs(value) < 1e300 else None


def _shown_filter(choices, text: str):
    """A column's filter, as the server takes it: ["Open"], or {"min": 500.0}.
    What makes no sense is left out, since anyone can change a link."""
    if choices is True and ".." in text:
        low, high = text.split("..")[:2]
        ends = {"min": _range_end(low), "max": _range_end(high)}
        return {name: ends[name] for name in ends if ends[name] is not None}
    return [choice for choice in ([True, False] if choices is True else choices) if text and _choice_text(choice) in text.split(",")]


def _shown_filters(showing: dict, columns: list) -> dict:
    found = {
        column["key"]: _shown_filter(column["filter"], showing.get(_link_name(column["key"]), "")) for column in columns if column.get("filter")
    }
    return {key: found[key] for key in found if found[key]}


@component
def _TableFilter(column: dict, value, text: str, on_change: Callable[[str, bool], None]):
    """What narrows the rows by one column: its choices, or a from and a to.
    `text` is the filter as a link has it, and `on_change` is given the new
    one, and whether it was typed."""
    name = column["label"] or column["key"]
    kind = column["type"]
    choices = column["filter"] if column["filter"] is not True else [True, False] if kind == "bool" else []
    ranged = not choices and (kind == "number" or kind == "date" or kind == "datetime")
    group = unique_id("table-filter")
    chosen = value or []
    return div(
        className="min-w-0",
        children=[
            _TableRange(name, kind == "number", text, lambda now: on_change(now, True))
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
                                    on_click=lambda: on_change(",".join([_choice_text(one) for one in choices if (one in chosen) != (one == choice)]), False),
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
def _TableRange(name: str, number: bool, text: str, on_change: Callable[[str], None]):
    """A from and a to, either of which can be empty: "500..", "..20". Both
    wait for a pause in the typing, as the search does."""
    typed, set_typed = state(None)
    now = text if typed is None else typed
    low, high = now.split("..")[:2] if ".." in now else ["", ""]
    kind = "number" if number else "date"
    width = "w-32" if number else "w-38"

    def narrow():
        on_change(now)
        set_typed(None)

    def write(start: str, end: str):
        set_typed(f"{start}..{end}" if start or end else "")

    return div(
        className="flex flex-wrap items-end gap-3",
        children=[
            div(className=width, children=[TextField(low, lambda start: write(start, high), label=f"{name} from", type=kind)]),
            div(className=width, children=[TextField(high, lambda end: write(low, end), label=f"{name} to", type=kind)]),
            div(hidden=True, children=[_TableSearchWait(narrow, key=one) for one in [now] if one != text]),
        ],
    )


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
