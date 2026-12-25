from __future__ import annotations

from typing import Callable
from urllib.parse import quote

from spidder import Element, after, merge_classes, component, div, download, fetch, p, span, state

from .alert import Alert
from .button import Button
from .date_picker import _calendar_short
from .spinner import Spinner
from .styles import SURFACE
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

    `download=True` puts a Download button there: every row that matches the
    search, in the order showing, as a CSV that opens in Excel. The server
    says how many rows that is at most (`table_route`'s `download=`), and
    when there are more, so does the button, before anyone clicks it.

    The rows stay while the next ones load. If they can't, it says why, with
    a button to try again; without sign-in (401) or access (403), it says
    that instead. `headers` are sent with each request, such as a sign-in
    token's: `headers={"Authorization": f"Bearer {token}"}`."""
    sort_by, set_sort_by = state("")
    descending, set_descending = state(False)
    sought, set_sought = state("")
    # The page turned to, and of what: another address or search starts at its
    # first.
    turned, set_turned = state({"of": "", "page": 1})
    route = url + ("&" if "?" in url else "?")
    view = (f"&sort={quote(sort_by, safe='')}&dir={'desc' if descending else 'asc'}" if sort_by else "") + (
        f"&search={quote(sought, safe='')}" if sought else ""
    )
    asked = f"{route}size={page_size}{view}"
    page = turned["page"] if turned["of"] == asked else 1
    answer, loading, error, reload = fetch(f"{asked}&page={page}", headers=headers)

    own = {column["key"]: column for column in columns or []}
    sent = [column["key"] for column in answer["columns"]] if answer else []
    shown = [
        {**column, **_sent_as(column["type"]), **own.get(column["key"], {})} for column in answer["columns"]
    ] + [column for column in columns or [] if column["key"] not in sent] if answer else []
    # The first row's number; the server's page, which past the end is the last.
    first = (answer["page"] - 1) * answer["size"] + 1 if answer else 1
    total = answer["total"] if answer else 0
    nothing = f"No matches for “{sought}”" if sought else empty
    refused = _table_refused(error)
    # A route with no download doesn't say how many rows one gives.
    most = answer.get("download", 0) if answer and download else 0

    def sort(key: str):
        again = sort_by == key
        stop = again and descending
        set_sort_by("" if stop else key)
        set_descending(again and not stop)
        set_turned({"of": "", "page": 1})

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
                    _TableDownload(f"{route}format=csv{view}", headers, most, total, loading) if most else None,
                ],
            )
            if (search or most) and not refused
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
                    _TableGrid(shown, answer["rows"], sort_by, descending, sort, cell, striped, label),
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
