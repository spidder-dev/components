from __future__ import annotations

from typing import Callable

from spidder import merge_classes, button, component, li, nav, span, ul

from .icon import Icon
from .styles import ACCENT_RING

_STEP = (
    "inline-flex h-9 items-center gap-1.5 rounded-lg px-2.5 text-sm font-medium transition duration-150 "
    "select-none motion-reduce:transition-none "
)


@component
def Pagination(
    page: int,
    pages: int,
    on_change: Callable[[int], None],
    variant: str = "numbers",
    siblings: int = 1,
    label: str = "Pages",
    className: str = "",
):
    """Move between the pages of a long list. `page` is the one showing,
    counting from 1, of `pages`; `on_change` receives the page picked.

    `variant` is "numbers" (the first and last pages, the pages either side
    of this one, `siblings` to a side, and … for the rest) or "simple"
    (Previous and Next either side of "Page 3 of 10"). On a phone, the
    numbers give way to "Page 3 of 10" too, so the row fits.

    Screen readers hear it as a navigation region named `label`, with the
    page showing marked as the current one. Previous and Next stay in reach
    of Tab at the ends, saying they are unavailable, so the keyboard focus
    is never lost."""
    # A gap of a single page shows that page: "1 2 3 4" reads better than "1 … 3 4".
    shown = [
        n
        for n in range(1, pages + 1)
        if n == 1
        or n == pages
        or abs(n - page) <= siblings
        or (n == 2 and page - siblings == 3)
        or (n == pages - 1 and page + siblings == pages - 2)
    ]
    first = page <= 1
    last = page >= pages
    return nav(
        aria_label=label,
        className=merge_classes("flex", className),
        children=[
            ul(
                className="flex items-center gap-1",
                children=[
                    li(
                        children=[
                            button(
                                type="button",
                                aria_label="Previous page",
                                aria_disabled="true" if first else None,
                                on_click=lambda: on_change(page - 1) if not first else None,
                                className=_STEP
                                + ACCENT_RING
                                + (
                                    " cursor-not-allowed text-zinc-400 dark:text-zinc-500"
                                    if first
                                    else " text-zinc-700 dark:text-zinc-300 hover:bg-zinc-950/[0.04] dark:hover:bg-white/5 hover:text-zinc-950 dark:hover:text-zinc-50"
                                )
                                + (" pr-3 ring-1 ring-zinc-950/10 dark:ring-white/[0.14] shadow-xs" if variant == "simple" else ""),
                                children=[Icon("chevron-left", size="sm"), span("Previous", className="max-sm:sr-only")],
                            )
                        ]
                    ),
                    # "Page 3 of 10": the simple look, and the numbers' stand-in on phones,
                    # where a row of them would not fit.
                    li(
                        className="px-3 text-sm whitespace-nowrap text-zinc-500 dark:text-zinc-400 tabular-nums "
                        + ("" if variant == "simple" else "sm:hidden"),
                        children=[
                            span("Page "),
                            span(str(page), className="font-medium text-zinc-900 dark:text-zinc-100"),
                            span(f" of {pages}"),
                        ],
                    ),
                    [
                        li(
                            key=str(n),
                            className="flex items-center gap-1 max-sm:hidden",
                            children=[
                                span("…", aria_hidden="true", className="grid w-6 place-items-center text-zinc-400 dark:text-zinc-500")
                                if i > 0 and n - shown[i - 1] > 1
                                else None,
                                button(
                                    str(n),
                                    type="button",
                                    aria_label=f"Page {n}",
                                    aria_current="page" if n == page else None,
                                    on_click=lambda: on_change(n),
                                    className="grid h-9 min-w-9 place-items-center rounded-lg px-2 text-sm "
                                    "tabular-nums transition duration-150 motion-reduce:transition-none "
                                    + ACCENT_RING
                                    + (
                                        " bg-accent bg-linear-to-b from-white/15 to-transparent font-semibold "
                                        "text-accent-contrast shadow-sm shadow-accent/25 ring-1 ring-accent-strong "
                                        "forced-colors:forced-color-adjust-none forced-colors:bg-[color:CanvasText] "
                                        "forced-colors:text-[color:Canvas]"
                                        if n == page
                                        else " font-medium text-zinc-600 dark:text-zinc-400 hover:bg-zinc-950/[0.04] dark:hover:bg-white/5 hover:text-zinc-950 dark:hover:text-zinc-50"
                                    ),
                                ),
                            ],
                        )
                        for i, n in enumerate(shown)
                    ]
                    if variant != "simple"
                    else None,
                    li(
                        children=[
                            button(
                                type="button",
                                aria_label="Next page",
                                aria_disabled="true" if last else None,
                                on_click=lambda: on_change(page + 1) if not last else None,
                                className=_STEP
                                + ACCENT_RING
                                + (
                                    " cursor-not-allowed text-zinc-400 dark:text-zinc-500"
                                    if last
                                    else " text-zinc-700 dark:text-zinc-300 hover:bg-zinc-950/[0.04] dark:hover:bg-white/5 hover:text-zinc-950 dark:hover:text-zinc-50"
                                )
                                + (" pl-3 ring-1 ring-zinc-950/10 dark:ring-white/[0.14] shadow-xs" if variant == "simple" else ""),
                                children=[span("Next", className="max-sm:sr-only"), Icon("chevron-right", size="sm")],
                            )
                        ]
                    ),
                ],
            )
        ],
    )
