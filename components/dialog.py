from __future__ import annotations

from typing import Callable

from spidder import merge_classes, button, component, dialog, div, h2, p, span, unique_id

from .icon import Icon
from .styles import ACCENT_RING


@component
def Dialog(
    title: str,
    on_close: Callable[[], None],
    *content,
    children=None,
    description: str = "",
    size: str = "md",
    icon: str = "",
    tone: str = "default",
    className: str = "",
):
    """A window over the page. Show it conditionally, and hide it in
    `on_close`, which runs on its close button, on Escape and on a click
    outside it::

        Dialog("Delete project?", lambda: set_asking(False), p("..."), Stack(...)) if asking else None

    The content goes after `on_close`, by position, so `on_close` is passed
    by position too: Python allows no positional argument after a keyword
    one. Or pass `on_close=` and the content as `children=`.

    While it is open, focus stays inside it and the page behind cannot be
    clicked or tabbed to; when it closes, focus returns to where it was.
    `size` is "sm", "md" or "lg". `icon` (an `Icon` name) is shown in a
    glowing badge beside the title; `tone="danger"` makes it red, for
    something that cannot be undone. Screen readers read the title and the
    description when it opens."""
    window = unique_id("dialog")
    return dialog(
        modal=True,
        aria_labelledby=f"{window}-title",
        aria_describedby=f"{window}-description" if description else None,
        on_close=on_close,
        className="fixed inset-0 m-0 h-dvh max-h-none w-full max-w-none overflow-y-auto bg-transparent p-0 "
        "backdrop:bg-transparent",
        children=[
            div(
                on_click=on_close,
                className="fixed inset-0 bg-zinc-950/40 dark:bg-black/60 backdrop-blur-sm transition-opacity duration-200 "
                "starting:opacity-0 motion-reduce:transition-none",
            ),
            div(
                className="pointer-events-none relative flex min-h-full items-center justify-center p-4",
                children=[
                    # Focus lands on the panel when it opens, not on its first
                    # button, so no focus ring appears until Tab is pressed.
                    div(
                        tabindex="-1",
                        autofocus=True,
                        className=merge_classes(
            "pointer-events-auto relative flex w-full flex-col gap-6 rounded-2xl bg-white dark:bg-zinc-900 p-6 "
                        "focus:outline-none "
                        "ring-1 ring-zinc-950/10 dark:ring-white/[0.14] shadow-[0_24px_64px_-16px_rgb(24_24_27/0.4)] forced-colors:border transition duration-300 "
                        "ease-[cubic-bezier(.34,1.56,.64,1)] starting:translate-y-3 starting:scale-95 starting:opacity-0 "
                        "motion-reduce:transition-none "
                        + ("max-w-sm" if size == "sm" else "max-w-2xl" if size == "lg" else "max-w-md"), className
        ),
                        children=[
                            div(
                                className="flex items-start gap-4 pr-8",
                                children=[
                                    span(
                                        className="flex size-10 shrink-0 items-center justify-center rounded-full ring-8 "
                                        + (
                                            "bg-red-100 dark:bg-red-500/15 text-red-600 dark:text-red-400 ring-red-50 dark:ring-red-500/10"
                                            if tone == "danger"
                                            else "bg-accent-soft text-accent-ink ring-accent/5"
                                        ),
                                        children=[Icon(icon, size="lg")],
                                    )
                                    if icon
                                    else None,
                                    div(
                                        className="flex flex-col gap-1.5 " + ("pt-1" if icon else ""),
                                        children=[
                                            h2(title, id=f"{window}-title", className="text-lg font-semibold tracking-tight text-zinc-950 dark:text-zinc-50"),
                                            p(description, id=f"{window}-description", className="text-sm/6 text-zinc-500 dark:text-zinc-400")
                                            if description
                                            else None,
                                        ],
                                    ),
                                ],
                            ),
                            button(
                                type="button",
                                aria_label="Close",
                                on_click=on_close,
                                className="absolute top-4 right-4 cursor-pointer rounded-lg p-1.5 text-zinc-500 dark:text-zinc-400 transition "
                                "hover:rotate-90 hover:bg-zinc-950/5 dark:hover:bg-white/[0.06] hover:text-zinc-700 dark:hover:text-zinc-300 motion-reduce:hover:rotate-0 "
                                + ACCENT_RING,
                                children=[Icon("x")],
                            ),
                            div(content, children, className="text-sm text-zinc-700 dark:text-zinc-300"),
                        ],
                    ),
                ],
            ),
        ],
    )
