from __future__ import annotations

from typing import Callable

from spidder import Element, component, div, merge_classes, span, state

from .styles import ACCENT_RING, SURFACE


@component
def VirtualList(
    items: list,
    row: Callable[[dict], Element] = None,
    row_height: int = 44,
    height: int = 400,
    id_field: str = "",
    label: str = "",
    empty: str = "Nothing here yet",
    overscan: int = 4,
    className: str = "",
):
    """A long list that builds only the rows in view, so 5,000 rows cost what
    a screenful does. `items` is the list; `row` is a lambda that gives the
    elements for one item, or `None` to show the item as text::

        VirtualList(people, row=lambda person: div(
            span(person["name"], className="font-medium"),
            span(person["role"], className="text-zinc-500"),
        ), id_field="id", label="Team")

    The list is a box `height` pixels tall that scrolls, and every row is
    `row_height` pixels tall: that is how it knows where each row is without
    building it, so a row's elements must fit in that height. `overscan`
    rows are built above and below the ones in view, so a quick scroll shows
    no gap.

    `id_field` names the field that tells items apart (`"id"`), so a row
    keeps its elements, and what someone typed in them, when the list
    changes around it. Without it, rows are told apart by their place.

    `label` names the list for screen readers, e.g. `label="Team"`, and
    each row says where it is: "37 of 5,000". The list takes the focus, so
    the arrow keys, Page Up and Page Down, Home and End scroll it.

    What a browser can't see in a row that isn't built: find in page (Ctrl+F)
    finds only the rows built, and a page made at build time holds the first
    screenful. With no items it shows `empty`."""
    top, set_top = state(0.0)
    count = len(items)
    # The rows in view, and `overscan` more on each side.
    fit = (height + row_height - 1) // row_height + 1
    first = min(max(0, int(top // row_height) - overscan), max(0, count - fit - overscan))
    # Each built row's item, where it is in the list, and what tells it apart:
    # a key worked out from the row alone stays put while the list scrolls.
    built = [
        {"item": item, "at": first + place, "id": item[id_field] if id_field else first + place}
        for place, item in enumerate(items[first : first + fit + 2 * overscan])
    ]
    return (
        div(
            role="list",
            aria_label=label if label else None,
            tabindex="0",
            on_scroll=set_top,
            # What makes it scroll and places its rows is in its style, as its
            # height is, not in classes: so it scrolls the same without
            # Tailwind, in a `spidder test` page or an app built --no-css.
            style=f"height: {height}px; overflow-y: auto; position: relative",
            className=merge_classes("overscroll-contain rounded-2xl " + SURFACE + " " + ACCENT_RING, className),
            children=[
                # As tall as every row together, so the scroll bar is the whole list's.
                div(
                    role="presentation",
                    style=f"height: {count * row_height}px; position: relative",
                    children=[
                        div(
                            role="listitem",
                            aria_setsize=count,
                            aria_posinset=entry["at"] + 1,
                            key=entry["id"],
                            style=f"position: absolute; left: 0; right: 0; top: {entry['at'] * row_height}px; height: {row_height}px",
                            className="flex items-center overflow-hidden border-b border-zinc-950/[0.06] dark:border-white/10 px-4 text-sm text-zinc-700 dark:text-zinc-300",
                            children=[row(entry["item"]) or span(str(entry["item"])) if row else span(str(entry["item"]))],
                        )
                        for entry in built
                    ],
                )
            ],
        )
        if count
        else div(
            className=merge_classes("rounded-2xl px-5 py-10 text-center text-sm text-zinc-500 dark:text-zinc-400 " + SURFACE, className),
            children=[span(empty)],
        )
    )
