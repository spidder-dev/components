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
    post,
    span,
    state,
    table,
    tbody,
    td,
    tfoot,
    th,
    thead,
    tr,
    unique_id,
)

from .alert import Alert
from .button import Button
from .chart_cell import ChartCell
from .date_picker import _calendar_short
from .icon import Icon
from .spinner import Spinner
from .styles import ACCENT_RING, BOX_OFF, BOX_ON, SURFACE
from .table import TABLE, TABLE_BODY, TABLE_HEAD, TABLE_ROW, TABLE_STRIPE, _TableData, _TableEmpty, _TableFooter, _TableHeader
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
    hide_columns: bool = False,
    pick: str = "",
    actions: dict = None,
    on_pick: Callable[[list], None] = None,
    on_act: Callable[[list], None] = None,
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
    `"chart"` is for a text column with too many values to list, such as a
    customer: only a `DataChart` narrows the rows by it, when someone presses
    a bar.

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

    `hide_columns=True` puts a Columns button there, for people to show only
    the columns they need. A column's `"hidden"` starts it hidden::

        DataTable("/api/sales", hide_columns=True, columns=[
            {"key": "email", "hidden": True},
        ])

    Without the button such a column never shows, but `cell` still has its
    value. The search skips hidden columns, and the downloaded file leaves
    them out. A filter on one goes on. The rows still have the values, so for
    what someone must not see, leave the column out of `table_route`.

    `link=True` keeps what is showing in the page's link: the sorting, the
    search, the filters, the hidden columns and the page. A refresh and the
    Back button return to it, and someone who opens a copied link sees the
    same::

        DataTable("/api/orders", search=True, link=True)
        # /orders?search=kite&status=Open,Late&total=500..&sort=total&dir=desc&page=2

    Anything else in the link stays. When the page has two such tables, or
    keeps a word of its own there that is also a column's, give the table a
    name to write in front of its words: `link="orders"` gives
    `orders.sort=total`. The link has the words someone searches for, and the
    browser's history keeps them. It doesn't have the rows: the server
    decides who sees those, as before.

    With `link=True`, a `DataChart` of the same `url` goes with the table:
    pressing a bar shows its rows, and the bars follow the search and the
    filters.

    `pick` puts a box to tick in each row, and `actions` the buttons for the
    picked rows, each with the address it calls::

        DataTable("/api/orders", pick="order", actions={
            "Mark as paid": "/api/orders/paid",
            "Delete": {"url": "/api/orders/delete", "confirm": "Delete these orders?"},
        })

        # On your server
        @app.post("/api/orders/paid")
        def paid(picked: list[str]): ...

    `pick` is the column that tells the rows apart, and the button sends its
    values as a list. Then the rows load again, so give `table_route` a
    function for data that changes. The table says what was done, or what
    your route answers, if that is a text: "2 sent, 1 has no email". If it
    goes wrong it says why, and the rows stay picked. `confirm` asks before
    it sends. Picked rows stay picked on the other pages and through a search
    or a filter, and the table says how many aren't on the page. Another
    `url` starts with none. `on_pick` is given the list each time someone
    picks, to use it yourself, and `on_act` the rows a button was for, once it
    has worked, to load whatever else on the page shows them.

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
            hide_columns=hide_columns,
            pick=pick,
            actions=actions,
            on_pick=on_pick,
            on_act=on_act,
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
            hide_columns=hide_columns,
            pick=pick,
            actions=actions,
            on_pick=on_pick,
            on_act=on_act,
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
    hide_columns: bool,
    pick: str,
    actions: dict,
    on_pick: Callable[[list], None],
    on_act: Callable[[list], None],
    className: str = "",
):
    """The table with what is showing in the page's address. On its own,
    since an app that reads its address handles its own links: a table that
    doesn't need that leaves them to the browser."""
    _, query = location()

    def show(changes: dict, again: bool):
        to = _link_with(query, {prefix + name: changes[name] for name in changes})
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
        hide_columns=hide_columns,
        pick=pick,
        actions=actions,
        on_pick=on_pick,
        on_act=on_act,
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
    hide_columns: bool,
    pick: str,
    actions: dict,
    on_pick: Callable[[list], None],
    on_act: Callable[[list], None],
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
    # Names as a link has them: what it says, or else what starts hidden.
    starts = [_choice_text(column["key"]) for column in columns or [] if column.get("hidden")]
    said = showing.get("hide", "") if hide_columns else ""
    hidden = [] if said == "none" else said.split(",") if said else starts
    without = f"&hide={quote(','.join(hidden), safe='')}" if hidden else ""
    choosing, set_choosing = state(False)
    chooser = unique_id("table-columns")
    view = (f"&sort={quote(sort_by, safe='')}&dir={'desc' if descending else 'asc'}" if sort_by else "") + (
        f"&search={quote(sought, safe='')}{without}" if sought else ""
    ) + (f"&filters={quote(dumps(filters, ensure_ascii=False), safe='')}" if filters else "")
    by = f"&pick={quote(pick, safe='')}" if pick else ""
    answer, loading, error, reload = fetch(f"{route}size={page_size}{view}&page={page}{by}", headers=headers)

    own = {column["key"]: column for column in columns or []}
    # One that a chart picks has nothing to choose here.
    narrows = any(column.get("filter") and column["filter"] != "chart" for column in columns or [])
    sent = [column["key"] for column in answer["columns"]] if answer else []
    every = [
        {**column, **_sent_as(column["type"]), **({"align": "left"} if own.get(column["key"], {}).get("chart") else {}), **own.get(column["key"], {})}
        for column in answer["columns"]
    ] + [column for column in columns or [] if column["key"] not in sent] if answer else []
    by_key = {column["key"]: column for column in every}
    # A link can say to hide them all: then none is.
    shown = [column for column in every if _choice_text(column["key"]) not in hidden] or every
    # A column of buttons has no name to count, or to press.
    named = len([column for column in every if column["label"]])
    seen = len([column for column in shown if column["label"]])
    filterable = [column for column in every if column.get("filter") and column["filter"] != "chart" and column["key"] in sent]
    # The first row's number; the server's page, which past the end is the last.
    first = (answer["page"] - 1) * answer["size"] + 1 if answer else 1
    total = answer["total"] if answer else 0
    nothing = f"No matches for “{sought}”" if sought else "No matches" if filters else empty
    refused = _table_refused(error)
    # A route with no download doesn't say how many rows one gives.
    most = answer.get("download", 0) if answer and download else 0

    # The picked rows, by their value in the `pick` column, in the order they
    # were picked. Like the page, they are of one address. `all` is the search
    # and filters whose every row was picked.
    picks, set_picks = state({"url": url, "keys": [], "all": None})
    picked = picks["keys"] if picks["url"] == url else []
    is_picked = set(picked)
    here = [row[pick] for row in answer["rows"]] if answer and pick else []
    picked_here = len([key for key in here if key in is_picked])
    whole = picked_here > 0 and picked_here == len(here)
    narrowed = f"{sought}{without if sought else ''} {dumps(filters)}" if sought or filters else ""
    # The first few that match, when there are more than the server gives.
    at_once = min(total, answer.get("pick_all", 0)) if answer else 0

    unfiltered = {_link_name(column["key"]): "" for column in columns or [] if column.get("filter")}

    def show(changes: dict, typing: bool):
        # Any other change starts at the first page again.
        set_turned_in(source)
        on_show({"page": "", **changes}, typing and all(changes[name] and showing.get(name) for name in changes))

    def sort(key: str):
        again = sort_by == key
        stop = again and descending
        show({"sort": "" if stop else key, "dir": "desc" if again and not stop else ""}, False)

    def told(names: list, text: str) -> str:
        """What the link says is hidden: nothing, for what starts hidden. But
        a search skips those columns, so with one it says them too, for a
        DataChart that reads it."""
        return "" if set(names) == set(starts) and not (text and starts) else ",".join(names) or "none"

    def seek(text: str):
        show({"search": text, **({"hide": told(hidden, text)} if starts else {})}, True)

    def hide(keys: list):
        names = [_choice_text(key) for key in keys]
        again = set(names) != set(starts) and set(hidden) != set(starts)
        if sought:
            # Other rows can match now.
            show({"hide": told(names, sought)}, again)
        else:
            on_show({"hide": told(names, "")}, again)

    def show_all():
        hide([])
        # The button that did this goes, as nothing is hidden.
        focus(chooser)

    def clear():
        show(unfiltered, False)
        # The button that did this goes, with the filters.
        focus(opener)

    def start_over():
        show({"sort": "", "dir": "", "search": "", **({"hide": told(hidden, "")} if starts else {}), **unfiltered}, False)

    def choose(keys: list, every: str = None):
        set_picks({"url": url, "keys": keys, "all": every})
        if on_pick:
            on_pick(keys)

    def choose_page():
        if whole:
            gone = set(here)
            choose([key for key in picked if key not in gone])
        else:
            choose(picked + [key for key in here if key not in is_picked])

    def choose_all(keys: list):
        choose(picked + [key for key in keys if key not in is_picked], narrowed)

    def acted(sent: list):
        # What was picked since stays.
        gone = set(sent)
        choose([key for key in picked if key not in gone])
        reload()
        if on_act:
            on_act(sent)

    return div(
        aria_busy="true" if loading else "false",
        # clip, not hidden: the bar for the picked rows stays in sight.
        className=merge_classes("relative overflow-clip rounded-2xl " + SURFACE, className),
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
                    _TableSearch(f"Search {label}" if label else "Search", sought, seek) if search else None,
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
                    Button(
                        f"Columns ({seen} of {named})" if seen < named else "Columns",
                        on_click=lambda: set_choosing(not choosing),
                        variant="secondary",
                        end_icon="chevron-up" if choosing else "chevron-down",
                        expanded=choosing,
                        disabled=not answer,
                        id=chooser,
                    )
                    if hide_columns
                    else None,
                    _TableDownload(f"{route}format=csv{view}{'' if sought else without}", headers, most, total, loading) if most else None,
                ],
            )
            if (search or narrows or hide_columns or most) and not refused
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
            _TableColumns(every, [column["key"] for column in shown], hide, show_all) if choosing and answer and not refused else None,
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
                    table(
                        aria_label=label or None,
                        className=TABLE,
                        children=[
                            thead(
                                className=TABLE_HEAD,
                                children=[
                                    tr(
                                        children=[
                                            th(
                                                _PickBox("Pick every row on this page", whole, picked_here > 0 and not whole, choose_page, not here),
                                                scope="col",
                                                className=_PICK_CELL,
                                            )
                                            if pick
                                            else None,
                                            [
                                                _TableHeader(
                                                    column,
                                                    ("descending" if descending else "ascending") if column["key"] == sort_by else "",
                                                    sort,
                                                    key=column["key"],
                                                )
                                                for column in shown
                                            ],
                                        ]
                                    )
                                ],
                            ),
                            tbody(
                                className=TABLE_BODY,
                                children=[
                                    tr(
                                        className="bg-accent/[0.07] transition-colors hover:bg-accent/[0.11] dark:bg-accent/[0.16] dark:hover:bg-accent/[0.22] "
                                        if pick and row[pick] in is_picked
                                        else TABLE_ROW + (TABLE_STRIPE if striped else ""),
                                        children=[
                                            td(
                                                _PickBox(
                                                    f"Pick {row[pick]}",
                                                    row[pick] in is_picked,
                                                    False,
                                                    lambda: choose(
                                                        [key for key in picked if key != row[pick]]
                                                        if row[pick] in is_picked
                                                        else picked + [row[pick]]
                                                    ),
                                                ),
                                                className=_PICK_CELL,
                                            )
                                            if pick
                                            else None,
                                            [
                                                _TableData(
                                                    column,
                                                    row,
                                                    column["key"] == shown[0]["key"],
                                                    # A column with no chart gets the table's own cell from ChartCell.
                                                    lambda row, key: cell(row, key) or ChartCell(by_key[key], row) if cell else ChartCell(by_key[key], row),
                                                    key=column["key"],
                                                )
                                                for column in shown
                                            ],
                                        ],
                                    )
                                    for row in answer["rows"]
                                ],
                            ),
                            _TableTotals(shown, answer["totals"], 2 if pick else 1)
                            if total and any(column["key"] in answer.get("totals", {}) for column in shown)
                            else None,
                        ],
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
            _PickBar(
                picked,
                len(picked) - picked_here,
                # Offered once the page is picked, if there are more.
                at_once if whole and not loading and at_once > len(here) and picks["all"] != narrowed else 0,
                (f"Pick the first {at_once:,}" if at_once < total else f"Pick all {total:,}") + (" that match" if narrowed else ""),
                f"{route}format=keys{view}{by}",
                headers,
                actions or {},
                choose_all,
                lambda: choose([]),
                acted,
            )
            if pick and not refused
            else None,
        ],
    )


# The boxes are 44 px to tap, without making the rows taller.
_PICK_CELL = "w-px py-0 pr-0 pl-2"


@component
def _PickBox(name: str, on: bool, some: bool, on_click: Callable[[], None], disabled: bool = False):
    """A row's box, or the one above them: ticked, empty, or with a dash when
    some of the page's rows are picked."""
    return button(
        type="button",
        role="checkbox",
        aria_checked="mixed" if some else "true" if on else "false",
        aria_label=name,
        disabled=disabled,
        on_click=on_click,
        className="group -my-2.5 flex size-11 cursor-pointer items-center justify-center rounded-xl disabled:cursor-default disabled:opacity-50 " + ACCENT_RING,
        children=[
            span(
                className="flex size-[18px] items-center justify-center rounded-[6px] transition duration-150 motion-reduce:transition-none "
                "forced-colors:border forced-colors:border-[color:CanvasText] " + (BOX_ON if on or some else BOX_OFF + "group-hover:ring-accent/40"),
                children=[Icon("check", size="sm") if on else span(className="h-0.5 w-2.5 rounded-full bg-current") if some else None],
            )
        ],
    )


@component
def _PickBar(
    picked: list,
    away: int,
    more: int,
    more_text: str,
    url: str,
    headers: dict,
    actions: dict,
    on_all: Callable[[list], None],
    on_clear: Callable[[], None],
    on_done: Callable[[list], None],
):
    """How many rows are picked, and what to do with them. It comes in under
    the rows, so that none of them moves away from the pointer, and stays in
    sight in a table longer than the screen."""
    said, set_said = state("")
    # The button that is asking "Are you sure?", and of which rows: picking
    # others takes the question back.
    question, set_question = state({"name": "", "of": []})
    asking = question["name"] if question["of"] == picked else ""
    spot = unique_id("table-picked")
    count = f"{len(picked):,} picked"

    def clear():
        on_clear()
        # This button goes, with the bar.
        focus(spot)

    def ask(name: str):
        set_question({"name": name, "of": picked})
        set_said("")

    def done(sent: list, text: str):
        on_done(sent)
        set_said(text)

    return div(
        className="sticky bottom-0",
        children=[
            # What a screen reader hears, always there to be heard.
            p(said or (count if picked else ""), id=spot, role="status", tabindex="-1", className="sr-only"),
            div(
                # Hidden, not gone: a request that is on its way goes on.
                hidden=not picked and not said,
                className="border-t border-zinc-950/[0.06] bg-white dark:border-white/10 dark:bg-zinc-900",
                children=[
                    div(
                        className="flex min-h-14 flex-wrap items-center gap-x-1 gap-y-2 bg-accent/[0.07] py-2.5 pr-3 pl-5 dark:bg-accent/[0.16]",
                        children=[
                            _PickSaid(said, lambda: set_said("")) if said else None,
                            p(
                                className="mr-2 text-sm text-zinc-600 tabular-nums dark:text-zinc-300",
                                aria_hidden="true",
                                children=[
                                    span(count, className="font-semibold text-zinc-950 dark:text-zinc-50"),
                                    f", {away:,} not on this page" if away else "",
                                ],
                            )
                            if picked
                            else None,
                            _PickAll(more_text, url, headers, spot, on_all) if more else None,
                            Button("Clear", on_click=clear, variant="ghost", size="sm") if picked else None,
                            div(
                                hidden=not picked,
                                className="ml-auto flex flex-wrap items-center justify-end gap-2",
                                children=[
                                    _PickAction(
                                        name,
                                        actions[name],
                                        name == list(actions)[0],
                                        picked,
                                        headers,
                                        asking,
                                        ask,
                                        spot,
                                        done,
                                        key=name,
                                    )
                                    for name in actions
                                ],
                            ),
                        ],
                    )
                ],
            ),
        ],
    )


@component
def _PickSaid(text: str, on_over: Callable[[], None]):
    """What a button did, for as long as it takes to read."""
    after(8, lambda: on_over())
    return p(text, aria_hidden="true", className="mr-3 text-sm font-medium text-zinc-950 dark:text-zinc-50")


@component
def _PickAll(text: str, url: str, headers: dict, spot: str, on_keys: Callable[[list], None]):
    """Picks every row that matches. The server says which they are."""
    asked, set_asked = state(False)
    answer, loading, error, reload = fetch(url if asked else None, headers=headers)

    def go():
        if error:
            reload()
        set_asked(True)
        # This button can't keep the focus: it waits for the answer, and goes.
        focus(spot)

    return div(
        className="contents",
        children=[
            Button(text, on_click=go, variant="ghost", size="sm", loading=loading),
            _PickWrong(error) if error else None,
            div(hidden=True, children=[_PickAnswer(lambda: on_keys(answer["keys"]))]) if answer else None,
        ],
    )


@component
def _PickAnswer(on_answer: Callable[[], None]):
    after(0, lambda: on_answer())
    return span()


@component
def _PickWrong(error: str):
    """Why a button didn't work, on a line of its own: in the server's words,
    without the "409 Conflict: " that `post` puts before them."""
    why = error.split(": ", 1)[-1] if error[:1].isdigit() else error
    return p(
        _table_refused(error) or f"That didn't work: {why}",
        role="alert",
        className="order-first basis-full text-right text-sm text-red-700 dark:text-red-400",
    )


@component
def _PickAction(
    name: str,
    action,
    first: bool,
    picked: list,
    headers: dict,
    asking: str,
    on_ask: Callable[[str], None],
    spot: str,
    on_done: Callable[[list, str], None],
):
    """A button that sends the picked rows to one of the app's addresses,
    after a question, if it has one."""
    url = action["url"] if isinstance(action, dict) else action
    question = action.get("confirm", "") if isinstance(action, dict) else ""
    sent, set_sent = state([])
    send, sending, error = post(
        url,
        headers=headers,
        then=lambda answer: on_done(
            sent, answer if isinstance(answer, str) and answer else f"{name}: done for {len(sent):,} {'row' if len(sent) == 1 else 'rows'}"
        ),
    )
    opener = unique_id("table-action")

    def go():
        on_ask("")
        set_sent(picked)
        send(picked)
        # As in "Pick all", this button can't keep the focus.
        focus(spot)

    def ask():
        on_ask(name)
        focus(f"{opener}-no")

    def leave():
        on_ask("")
        focus(opener)

    return div(
        # One question at a time, with nothing beside it to press by mistake.
        hidden=asking != "" and asking != name,
        className="contents",
        children=[
            # Until other rows are picked.
            _PickWrong(error) if error and asking != name and sent == picked else None,
            div(
                role="group",
                aria_labelledby=f"{opener}-question",
                on_keydown=lambda key: leave() if key == "Escape" else None,
                className="flex flex-wrap items-center justify-end gap-2",
                children=[
                    span(question, id=f"{opener}-question", className="mr-1 text-sm font-medium text-zinc-950 dark:text-zinc-50"),
                    Button("Cancel", on_click=leave, variant="secondary", size="sm", id=f"{opener}-no"),
                    Button(name, on_click=go, variant="danger", size="sm"),
                ],
            )
            if asking == name
            else Button(
                name,
                on_click=lambda: ask() if question else go(),
                variant="primary" if first and not question else "secondary",
                size="sm",
                loading=sending,
                id=opener,
            ),
        ],
    )


@component
def _TableTotals(columns: list, totals: dict, across: int):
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
                        colspan=across,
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
        # It gives way to the buttons beside it, down to 12rem.
        className="min-w-48 max-w-xs flex-1 basis-48",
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


# A choice to turn on and off, in the panels above the rows.
_CHOICE = "h-8 cursor-pointer rounded-full px-3 text-sm ring-1 ring-inset transition motion-reduce:transition-none " + ACCENT_RING
_CHOICE_ON = " bg-accent text-accent-contrast ring-accent-strong forced-colors:border-4"
_CHOICE_OFF = (
    " bg-white text-zinc-700 ring-zinc-950/12 hover:ring-zinc-950/25 forced-colors:border "
    "dark:bg-zinc-900 dark:text-zinc-300 dark:ring-white/[0.17] dark:hover:ring-white/[0.28]"
)


@component
def _TableColumns(columns: list, showing: list, on_hide: Callable[[list], None], on_all: Callable[[], None]):
    """A button for each column, on while it shows. `on_hide` is given the
    keys of those that don't. The last one can't be hidden, nor can one
    with no label, such as a column of buttons."""
    named = [column for column in columns if column["label"]]
    last = len([column for column in named if column["key"] in showing]) == 1
    return div(
        role="group",
        aria_label="Columns that show",
        className="flex flex-wrap items-center gap-2 border-b border-zinc-950/[0.06] dark:border-white/10 bg-zinc-50/70 dark:bg-white/[0.02] p-4",
        children=[
            [
                button(
                    Icon("check", size="sm") if column["key"] in showing else None,
                    column["label"],
                    key=column["key"],
                    type="button",
                    aria_pressed="true" if column["key"] in showing else "false",
                    disabled=last and column["key"] in showing,
                    on_click=lambda: on_hide([one["key"] for one in columns if (one["key"] in showing) == (one["key"] == column["key"])]),
                    className="inline-flex items-center gap-1.5 disabled:cursor-default disabled:opacity-60 "
                    + _CHOICE
                    + (_CHOICE_ON if column["key"] in showing else _CHOICE_OFF),
                )
                for column in named
            ],
            Button("Show all", on_click=on_all, variant="ghost", size="sm") if len(showing) < len(columns) else None,
        ],
    )


def _link_name(key: str) -> str:
    """What a column's filter is called in a link, where these five words are
    the table's own."""
    return f"filter.{key}" if key in ["sort", "dir", "search", "page", "hide"] else key


def _link_with(query: dict, written: dict) -> str:
    """The page's link with these words in it. One with "" goes, but a word
    of the page's own stays, even with nothing after its "="."""
    after_it = {**query, **written}
    words = [f"{quote_plus(name)}={quote_plus(after_it[name], safe=',')}" for name in after_it if after_it[name] or name not in written]
    return "?" + "&".join(words)


def _choice_text(choice) -> str:
    """A choice, or a column's name, as a link has it. Commas go between them."""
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
    if choices == "chart":
        names = [None if name == "none" else name.replace("%2C", ",") for name in text.split(",") if name]
        # The link has the same word for a missing value and for the text "none".
        return names + ["none"] if None in names else names
    low, high = text.split("..")[:2] if ".." in text else ["", ""]
    if choices is True and ".." in text:
        ends = {"min": _range_end(low), "max": _range_end(high)}
        return {name: ends[name] for name in ends if ends[name] is not None}
    # A chart's bar can be of the missing values, or of one number: from it to it.
    names = text.split(",") + ([low] if low == high else [])
    return [choice for choice in ([True, False, None] if choices is True else choices) if text and _choice_text(choice) in names]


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
                                    className=_CHOICE + (_CHOICE_ON if choice in chosen else _CHOICE_OFF),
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
