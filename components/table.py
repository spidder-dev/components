from __future__ import annotations

from typing import Callable

from spidder import (
    Element,
    merge_classes,
    button,
    component,
    div,
    span,
    state,
    table,
    tbody,
    td,
    th,
    thead,
    tr,
)

from .avatar import Avatar
from .badge import Badge
from .icon import Icon
from .styles import ACCENT_RING, SURFACE


@component
def Table(
    columns: list,
    rows: list,
    empty: str = "Nothing here yet",
    striped: bool = False,
    cell: Callable[[dict, str], Element] = None,
    className: str = "",
    label: str = "",
):
    """A table. `columns` is a list of dicts: `{"key": "name", "label":
    "Name"}`, plus any of:

    - `"align": "right"`, for numbers;
    - `"sortable": False`;
    - `"avatar": True`, to show the value (a name) with its `Avatar`;
    - `"badge": {"Active": "green", "Away": "amber"}`, to show the value as
      a `Badge`, coloured by the tone given for it (others are grey).

    `rows` is a list of dicts, one per row. Clicking a column's header sorts
    by it; clicking again reverses the order, and a third time restores the
    original. With no rows it shows `empty`.

    `cell` puts your own elements in cells: a lambda given the row and the
    column's key, which returns elements for that cell, or `None` for the
    table's own (`TableCell`)::

        Table(columns, people, cell=lambda row, key: Button(
            "Remove", size="sm", on_click=lambda: remove(row["id"])
        ) if key == "actions" else None)

    The lambda can use your component's state. A column only your lambda
    fills needs no value in the rows, if it is not sortable:
    `{"key": "actions", "label": "", "sortable": False}`. A header with no
    label is still named, for screen readers, by its key.

    `label` names the table for screen readers, e.g. `label="Team"`."""
    sort_by, set_sort_by = state("")
    descending, set_descending = state(False)
    shown = sorted(rows, key=lambda row: row[sort_by], reverse=descending) if sort_by else rows
    # relative: the scroll box holds the hidden header text of a column
    # without a label too, which is absolutely positioned; without it, that
    # text sits outside the box and makes a narrow page scroll sideways.
    return div(
        className=merge_classes(
            "relative overflow-x-auto rounded-2xl " + SURFACE, className
        ),
        children=[
            table(
                aria_label=label if label else None,
                className="w-full border-collapse text-left text-sm",
                children=[
                    thead(
                        className="border-b border-zinc-950/[0.06] bg-zinc-50/80",
                        children=[
                            tr(
                                children=[
                                    th(
                                        key=column["key"],
                                        scope="col",
                                        aria_sort=("descending" if descending else "ascending")
                                        if column["key"] == sort_by
                                        else None,
                                        className="px-5 py-3 text-[11px] font-semibold tracking-wider text-zinc-500 uppercase "
                                        + ("text-right" if column.get("align", "left") == "right" else "text-left"),
                                        children=[
                                            button(
                                                type="button",
                                                on_click=lambda: (set_sort_by(column["key"]), set_descending(False))
                                                if sort_by != column["key"]
                                                else set_descending(True)
                                                if not descending
                                                else (set_sort_by(""), set_descending(False)),
                                                className="group -mx-1.5 inline-flex cursor-pointer items-center gap-1 rounded-md "
                                                "px-1.5 py-0.5 uppercase transition hover:text-zinc-950 " + ACCENT_RING + " "
                                                + ("text-zinc-950" if column["key"] == sort_by else ""),
                                                children=[
                                                    span(column["label"]),
                                                    span(
                                                        className="transition "
                                                        + (
                                                            "opacity-100"
                                                            if column["key"] == sort_by
                                                            else "opacity-0 group-hover:opacity-50"
                                                        ),
                                                        children=[
                                                            Icon(
                                                                "chevron-up"
                                                                if column["key"] == sort_by and not descending
                                                                else "chevron-down",
                                                                size="sm",
                                                            )
                                                        ],
                                                    ),
                                                ],
                                            )
                                            if column.get("sortable", True)
                                            else span(column["label"])
                                            if column["label"]
                                            else span(column["key"], className="sr-only"),
                                        ],
                                    )
                                    for column in columns
                                ]
                            )
                        ],
                    ),
                    tbody(
                        className="divide-y divide-zinc-950/[0.05]",
                        children=[
                            tr(
                                className="transition-colors hover:bg-zinc-50/80 "
                                "hover:shadow-[inset_3px_0_0_var(--color-accent)] "
                                + ("even:bg-zinc-50/60" if striped else ""),
                                children=[
                                    td(
                                        key=column["key"],
                                        className="px-5 py-3.5 whitespace-nowrap "
                                        + (
                                            "text-right text-zinc-700 tabular-nums"
                                            if column.get("align", "left") == "right"
                                            else "font-medium text-zinc-950"
                                            if column["key"] == columns[0]["key"]
                                            else "text-zinc-600"
                                        ),
                                        children=[
                                            cell(row, column["key"]) or TableCell(column, row)
                                            if cell
                                            else TableCell(column, row)
                                        ],
                                    )
                                    for column in columns
                                ],
                            )
                            for row in shown
                        ],
                    ),
                ],
            ),
            div(
                className="flex flex-col items-center gap-3 px-4 py-14 text-center",
                children=[
                    span(
                        className="flex size-12 items-center justify-center rounded-2xl bg-linear-to-b from-zinc-50 "
                        "to-zinc-100 text-zinc-400 ring-1 ring-inset ring-zinc-950/5",
                        children=[Icon("search", size="lg")],
                    ),
                    span(empty, className="text-sm font-medium text-zinc-500"),
                ],
            )
            if not shown
            else None,
        ],
    )


@component
def TableCell(column: dict, row: dict, className: str = ""):
    """What `Table` shows in a cell: the row's value for the column, as text,
    with its `Avatar`, or as a `Badge`, as the column says. A `cell` lambda
    can show it beside elements of its own."""
    return (
        div(
            className=merge_classes("flex items-center gap-3", className),
            children=[Avatar(str(row[column["key"]]), size="sm"), span(str(row[column["key"]]))],
        )
        if column.get("avatar", False)
        else Badge(
            str(row[column["key"]]),
            tone=column["badge"].get(str(row[column["key"]]), "slate"),
            dot=True,
            className=className,
        )
        if column.get("badge", None)
        else span(str(row[column["key"]]), className=className)
    )
