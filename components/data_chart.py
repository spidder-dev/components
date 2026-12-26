from __future__ import annotations

from typing import Optional
from urllib.parse import quote, quote_plus

from spidder import component, div, fetch, location, navigate, p

from .alert import Alert
from .button import Button
from .charts import BarChart
from .data_table import _choice_text, _link_name, _link_with, _table_refused
from .date_picker import _calendar_short
from .spinner import Spinner


@component
def DataChart(
    url: str,
    x: str,
    y: str = "",
    by: str = "",
    label: str = "",
    horizontal: bool = False,
    most: int = 0,
    prefix: str = "",
    suffix: str = "",
    decimals: Optional[int] = None,
    link: str = "",
    height: int = 240,
    empty: str = "No data yet",
    headers: dict = None,
    className: str = "",
):
    """A bar chart of the rows a `DataTable` shows, added up on your server.
    Pressing a bar shows its rows in the table, and the bars follow the
    table's search and filters. Give both the same `url`, and the table
    `link=True`::

        DataChart("/api/orders", x="status", y="total", label="Sales by status", prefix="$")
        DataChart("/api/orders", x="date", by="month", y="total", label="Sales by month", prefix="$")
        DataTable("/api/orders", link=True, columns=[
            {"key": "status", "filter": ["Open", "Paid", "Late"]},
            {"key": "date", "filter": True},
        ])

    There is nothing to add on the server: the route made with `table_route`
    adds up the bars, from spidder 0.23.8.

    `x` is the column whose values are the bars, and `y` the column of numbers
    to add up. Without `y` it counts the rows. The largest bar comes first,
    but numbers and dates go in order. Dates go together by month, or as `by`
    says: "day", "week" (named by its Monday), "month" or "year". One without
    rows is a zero.

    The table narrows its rows by `x`, so that column needs its `"filter"`
    there: the choices, with `None` if some rows have no value, or `True` for
    dates and numbers. For a text column with too many values to list, such
    as a customer, it is `"filter": "chart"`, and `most=10` draws the ten
    largest only.

    What is picked is a filter in the page's link, so the Back button, a
    refresh and a copied link keep it. The picked bar's own chart keeps the
    other bars in sight, and any other chart of that `url` on the page follows
    too. A table with a name in the link, `link="orders"`, needs the same name
    here.

    The bars load again when the `url` changes. So when a button of the table's
    changes the rows, count that in it; the server passes over the word::

        changes, set_changes = state(0)

        DataChart(f"/api/orders?changes={changes}", x="status")
        DataTable("/api/orders", link=True, pick="order", on_act=lambda rows: set_changes(changes + 1), actions={
            "Mark as paid": "/api/orders/paid",
        })

    `label` is shown above the bars; without one it says what they are, such
    as "Total by month". `horizontal`, `prefix`, `suffix`, `decimals`,
    `height` and `empty` are as in `BarChart`, and `headers` are sent with
    each request, as in `DataTable`."""
    _, query = location()
    before = f"{link}." if link else ""
    words = {name[len(before) :]: query[name] for name in query if name.startswith(before)}
    own = _link_name(x)
    said = words.get(own, "")
    # What narrows the rows. Not the picked bars, so that the others stay in sight, and hidden
    # columns only with a search, which skips them.
    view = "&".join(
        [
            f"{quote_plus(name)}={quote_plus(words[name], safe=',')}"
            for name in sorted(words)
            if words[name] and name not in [own, "sort", "dir", "page"] and (name != "hide" or words.get("search"))
        ]
    )
    asked = (
        f"{url}{'&' if '?' in url else '?'}format=chart&x={quote(x, safe='')}"
        + (f"&y={quote(y, safe='')}" if y else "")
        + (f"&by={by}" if by else "")
        + (f"&size={most}" if most else "")
        + (f"&view={quote(view, safe='')}" if view else "")
    )
    answer, loading, error, reload = fetch(asked, headers=headers)
    refused = _table_refused(error)
    rows = answer["rows"] if answer else []
    step = answer.get("by", "") if answer else ""
    number = answer["columns"][0]["type"] == "number" if answer else False
    years = len(set([row["x"][:4] for row in rows])) > 1 if step else False
    # Each bar: its name, its amount, and what the link says when it is picked.
    bars = [
        {
            x: _bar_name(row["x"], step, years),
            "_y": row["y"] or 0,
            "_word": f"{row['x']}..{row['to'] if step else row['x']}" if step or (number and row["x"] is not None) else _choice_text(row["x"]),
        }
        for row in rows
    ]
    low, high = said.split("..")[:2] if ".." in said else [said, said]
    chosen = said.split(",")
    # Days are picked when all of them are in the range.
    picked = [
        bar[x]
        for bar, row in zip(bars, rows)
        if said and ((not low or row["x"] >= low) and (not high or row["to"] <= high) if step else bar["_word"] in chosen)
    ]
    heads = [column["label"] for column in answer["columns"]] if answer else ["", ""]
    amount = heads[1] if y else "Count"
    total = answer["total"] if answer else 0

    def pick(names: list):
        now = ",".join([bar["_word"] for bar in bars if bar[x] in names])
        navigate(_link_with(query, {before + own: now, before + "page": ""}), scroll=False)

    return div(
        aria_busy="true" if loading else "false",
        className=className,
        children=[
            Alert(refused, tone="warning")
            if refused
            else Alert(
                "The chart didn't load",
                tone="error",
                children=div(
                    className="flex flex-col items-start gap-3",
                    children=[p(error), Button("Try again", on_click=reload, variant="secondary", size="sm")],
                ),
            )
            if error
            else None,
            div(
                # The dimming waits, so a quick answer doesn't flicker.
                className="transition-opacity motion-reduce:transition-none " + ("opacity-50 delay-200" if loading else ""),
                children=[
                    BarChart(
                        bars,
                        x=x,
                        y="_y",
                        names=[amount],
                        horizontal=horizontal,
                        prefix=prefix,
                        suffix=suffix,
                        decimals=decimals,
                        height=height,
                        empty=empty,
                        # A filter on part of a bar picks none, and can still be cleared here.
                        picked=picked or ([said] if said else []),
                        on_pick=pick,
                        title=label or f"{amount} by {step or heads[0].lower()}",
                    ),
                    p(
                        f"The latest {len(rows):,} of {total:,}" if step else f"The {len(rows):,} largest of {total:,}",
                        className="mt-1 text-xs text-zinc-500 dark:text-zinc-400",
                    )
                    if total > len(rows)
                    else None,
                ],
            )
            if answer and not refused
            else div(
                className="flex items-center justify-center",
                # As tall as the chart, so that what is below stays where it is.
                style=f"height: {140 if horizontal else height + 64}px",
                aria_hidden="true",
                children=[Spinner("Loading")],
            )
            if loading
            else None,
        ],
    )


def _bar_name(value, step: str, years: bool) -> str:
    """What a bar is called: "Open", "May", or "May 2026" when the bars are of
    several years."""
    if value is None:
        return "No value"
    if not step:
        return "Yes" if value is True else "No" if value is False else str(value)
    if step == "year":
        return value[:4]
    day, month, year = _calendar_short(value).split(" ")
    name = month if step == "month" else f"{day} {month}"
    return f"{name} {year}" if years else name
