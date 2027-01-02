from __future__ import annotations

from spidder import a, button, component, div, focus, li, merge_classes, nav, ol, span, state, ul, unique_id

from .icon import Icon
from .styles import ACCENT_RING


@component
def Breadcrumbs(items: list, home: str = "", most: int = 4, label: str = "Breadcrumbs", className: str = ""):
    """Where a page is, and the way back up::

        Breadcrumbs([
            {"label": "Customers", "href": "/customers"},
            {"label": "Maya Rao", "href": "/customers/7"},
            {"label": "Order 1042"},
        ])

    `items` is a list of dicts, from the top down. The last is the page
    itself, and needs no `"href"`. `home="/"` puts a house before them, which
    links there.

    With more than `most`, the ones in the middle fold into a menu. A name
    too long for its place is cut with "…". On a phone, or anywhere as
    narrow, it is one link back to the page above."""
    crumbs = unique_id("crumbs")
    open, set_open = state(False)
    last = len(items) - 1
    # The first, the folded ones, and the ones after them.
    folds = most > 1 and len(items) > most
    after = len(items) - most + 2 if folds else 1
    folded = items[1:after] if folds else []
    above = items[last - 1] if last > 0 else {"label": "Home", "href": home}

    def close(key):
        if key == "Escape":
            set_open(False)
            focus(f"{crumbs}-more")

    return nav(
        ol(
            li(
                a(
                    Icon("home", size="sm"),
                    href=home,
                    aria_label="Home",
                    className="grid size-6 place-items-center rounded-md text-zinc-500 dark:text-zinc-400 transition-colors hover:text-zinc-900 "
                    "dark:hover:text-zinc-100 " + ACCENT_RING,
                ),
                Icon("chevron-right", size="sm", className="size-3.5 shrink-0 text-zinc-400 dark:text-zinc-500"),
                className="flex shrink-0 items-center gap-1.5",
            )
            if home
            else None,
            [
                li(
                    # The menu comes before the first of the ones it leaves.
                    div(
                        button(
                            Icon("more", size="sm", className="stroke-3"),
                            id=f"{crumbs}-more",
                            type="button",
                            aria_label=f"{len(folded)} more",
                            aria_expanded="true" if open else "false",
                            aria_controls=f"{crumbs}-folded" if open else None,
                            on_click=lambda: set_open(not open),
                            className="grid h-6 w-7 cursor-pointer place-items-center rounded-md bg-zinc-950/[0.06] dark:bg-white/10 text-zinc-700 dark:text-zinc-300 "
                            "transition-colors hover:bg-zinc-950/10 dark:hover:bg-white/15 " + ACCENT_RING,
                        ),
                        div(on_click=lambda: set_open(False), className="fixed inset-0 z-40") if open else None,
                        ul(
                            [
                                li(
                                    a(
                                        Icon("folder", size="sm", className="shrink-0 text-zinc-500 dark:text-zinc-400"),
                                        span(one["label"], className="truncate"),
                                        href=one["href"],
                                        on_click=lambda: set_open(False),
                                        className="flex h-9 items-center gap-2.5 rounded-lg px-2.5 text-sm text-zinc-800 dark:text-zinc-200 transition-colors "
                                        "hover:bg-zinc-100 dark:hover:bg-zinc-800 " + ACCENT_RING,
                                    ),
                                    key=one["href"],
                                )
                                for one in folded
                            ],
                            id=f"{crumbs}-folded",
                            className="absolute top-full left-0 z-50 mt-2 flex w-max max-w-64 min-w-44 origin-top-left flex-col gap-px rounded-xl bg-white/95 "
                            "dark:bg-zinc-900/95 p-1.5 ring-1 ring-zinc-950/[0.08] dark:ring-white/[0.11] backdrop-blur-xl forced-colors:border "
                            "shadow-[0_2px_6px_rgb(24_24_27/0.05),0_16px_40px_-12px_rgb(24_24_27/0.25)] transition duration-200 "
                            "ease-[cubic-bezier(.34,1.56,.64,1)] starting:-translate-y-1 starting:scale-95 starting:opacity-0 motion-reduce:transition-none",
                        )
                        if open
                        else None,
                        on_keydown=close,
                        className="relative shrink-0",
                    )
                    if folds and i == after
                    else None,
                    Icon("chevron-right", size="sm", className="size-3.5 shrink-0 text-zinc-400 dark:text-zinc-500") if folds and i == after else None,
                    a(
                        item["label"],
                        href=item["href"],
                        className="max-w-48 truncate rounded-sm text-zinc-500 dark:text-zinc-400 transition-colors hover:text-zinc-900 dark:hover:text-zinc-100 "
                        + ACCENT_RING,
                    )
                    if i < last
                    else span(item["label"], aria_current="page", className="truncate font-medium text-zinc-950 dark:text-zinc-50"),
                    Icon("chevron-right", size="sm", className="size-3.5 shrink-0 text-zinc-400 dark:text-zinc-500") if i < last else None,
                    key=i,
                    className="flex items-center gap-1.5 " + ("shrink-0" if i < last else "min-w-0"),
                )
                for i, item in enumerate(items)
                if not folds or i == 0 or i >= after
            ],
            className="hidden min-w-0 items-center gap-1.5 text-sm @sm:flex",
        ),
        # One step back.
        a(
            Icon("chevron-left", size="sm", className="shrink-0 text-zinc-500 dark:text-zinc-400"),
            span("Back to ", className="sr-only"),
            span(above["label"], className="truncate"),
            href=above["href"],
            className="-ml-1 flex h-9 w-fit max-w-full items-center gap-1 rounded-lg pr-2 text-sm font-medium text-zinc-800 dark:text-zinc-200 @sm:hidden "
            + ACCENT_RING,
        )
        if last > 0 or home
        else None,
        aria_label=label,
        className=merge_classes("@container relative w-full min-w-0 text-left " + ("z-30" if open else ""), className),
    )
