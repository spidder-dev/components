from __future__ import annotations

from typing import Callable, Optional

from spidder import merge_classes, button, component, div, span

from .icon import Icon
from .styles import ACCENT_RING


@component
def Alert(title: str, *content, children=None, tone: str = "info", on_close: Optional[Callable[[], None]] = None, className: str = ""):
    """A message box with an icon. `tone` is "info", "success", "warning" or
    "error". Screen readers read an error or a warning out as soon as it
    appears, interrupting; an info or success message waits its turn. When
    `on_close` is given, a close button sits in the top-right corner and runs
    `on_close` on a click; the app decides whether to hide the alert, so the
    alert keeps no state of its own.

    The message goes after the title, by position, or as `children=`::

        Alert("Saved", p("Your changes are live."), tone="success")"""
    return div(
        role="alert" if tone == "error" or tone == "warning" else "status",
        className=merge_classes(
            "relative flex gap-3.5 overflow-hidden rounded-xl bg-white dark:bg-zinc-900 p-4 text-sm ring-1 "
        "shadow-[0_1px_2px_rgb(24_24_27/0.04)] forced-colors:border "
        + (
            "bg-linear-to-r from-emerald-50 dark:from-emerald-500/10 via-white dark:via-zinc-900 to-white dark:to-zinc-900 ring-emerald-600/15 dark:ring-emerald-400/25"
            if tone == "success"
            else "bg-linear-to-r from-amber-50 dark:from-amber-500/10 via-white dark:via-zinc-900 to-white dark:to-zinc-900 ring-amber-600/20 dark:ring-amber-400/30"
            if tone == "warning"
            else "bg-linear-to-r from-red-50 dark:from-red-500/10 via-white dark:via-zinc-900 to-white dark:to-zinc-900 ring-red-600/15 dark:ring-red-400/25"
            if tone == "error"
            else "bg-linear-to-r from-sky-50 dark:from-sky-500/10 via-white dark:via-zinc-900 to-white dark:to-zinc-900 ring-sky-600/15 dark:ring-sky-400/25"
        ), className
        ),
        children=[
            span(
                className="absolute inset-y-0 left-0 w-1 "
                + (
                    "bg-emerald-500"
                    if tone == "success"
                    else "bg-amber-500"
                    if tone == "warning"
                    else "bg-red-500"
                    if tone == "error"
                    else "bg-sky-500"
                ),
            ),
            span(
                className="flex size-8 shrink-0 items-center justify-center rounded-lg ring-1 ring-inset "
                + (
                    "bg-emerald-100 dark:bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 ring-emerald-600/15 dark:ring-emerald-400/25"
                    if tone == "success"
                    else "bg-amber-100 dark:bg-amber-500/15 text-amber-600 dark:text-amber-400 ring-amber-600/20 dark:ring-amber-400/30"
                    if tone == "warning"
                    else "bg-red-100 dark:bg-red-500/15 text-red-600 dark:text-red-400 ring-red-600/15 dark:ring-red-400/25"
                    if tone == "error"
                    else "bg-sky-100 dark:bg-sky-500/15 text-sky-600 dark:text-sky-400 ring-sky-600/15 dark:ring-sky-400/25"
                ),
                children=[Icon(tone if tone == "success" or tone == "warning" or tone == "error" else "info")],
            ),
            div(
                className="flex flex-col gap-1 pt-1" + (" pr-8" if on_close else ""),
                children=[
                    span(title, className="font-semibold text-zinc-950 dark:text-zinc-50"),
                    div(content, children, className="text-zinc-600 dark:text-zinc-400"),
                ],
            ),
            button(
                type="button",
                aria_label="Dismiss",
                on_click=on_close,
                className="absolute top-3 right-3 cursor-pointer rounded-md p-1 text-zinc-500 dark:text-zinc-400 transition hover:text-zinc-700 dark:hover:text-zinc-300 "
                + ACCENT_RING,
                children=[Icon("x", size="sm")],
            )
            if on_close
            else None,
        ],
    )
