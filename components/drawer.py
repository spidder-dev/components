from __future__ import annotations

from typing import Callable

from spidder import merge_classes, button, component, dialog, div, h2, p, span, unique_id

from .icon import Icon
from .styles import ACCENT_RING

# Where the panel sits, per side and look, and the edge it slides in from.
_PANEL = {
    "right": "inset-y-0 right-0 h-dvh w-full border-l",
    "left": "inset-y-0 left-0 h-dvh w-full border-r",
    "bottom": "inset-x-0 bottom-0 max-h-[85dvh] w-full rounded-t-3xl border-t",
}
_FLOATING = {
    "right": "inset-y-3 right-3 h-[calc(100dvh-1.5rem)] w-[calc(100%-1.5rem)] rounded-3xl",
    "left": "inset-y-3 left-3 h-[calc(100dvh-1.5rem)] w-[calc(100%-1.5rem)] rounded-3xl",
    "bottom": "inset-x-3 bottom-3 mx-auto max-h-[85dvh] rounded-3xl",
}
_SLIDE_FROM = {
    "right": "starting:translate-x-full",
    "left": "starting:-translate-x-full",
    "bottom": "starting:translate-y-full",
}
_WIDTH = {"sm": "max-w-sm", "md": "max-w-md", "lg": "max-w-xl"}


@component
def Drawer(
    title: str,
    on_close: Callable[[], None],
    *content,
    children=None,
    description: str = "",
    side: str = "right",
    size: str = "md",
    variant: str = "attached",
    className: str = "",
):
    """A panel that slides in from the edge of the screen, over the page:
    settings, a form, details of something picked, a share sheet. Show it
    conditionally, and hide it in `on_close`, which runs on its close
    button, on Escape and on a click outside it::

        Drawer("Edit profile", lambda: set_editing(False), TextField(...), DrawerFooter(...)) if editing else None

    As with `Dialog`, the content goes after `on_close`, by position, or as
    `children=` with `on_close=`.

    `side` is "right", "left" or "bottom" (a sheet, with a handle on top).
    `size` ("sm", "md" or "lg") sets the width of a side panel, or of a
    floating sheet. `variant` is "attached" (flush with the edge) or
    "floating" (held off the edges, with round corners).

    End the content with a `DrawerFooter` for its actions: it stays at the
    bottom while the rest scrolls.

    Like `Dialog`, it keeps focus inside while open, the page behind can't
    be clicked or tabbed to, and focus goes back where it was on close.
    Screen readers read the title and the description when it opens."""
    panel = unique_id("drawer")
    floating = variant == "floating"
    return dialog(
        modal=True,
        aria_labelledby=f"{panel}-title",
        aria_describedby=f"{panel}-description" if description else None,
        on_close=on_close,
        className="fixed inset-0 m-0 h-dvh max-h-none w-full max-w-none overflow-hidden bg-transparent p-0 "
        "backdrop:bg-transparent",
        children=[
            div(
                on_click=on_close,
                className="fixed inset-0 bg-zinc-950/40 dark:bg-black/60 backdrop-blur-[2px] transition-opacity duration-300 "
                "starting:opacity-0 motion-reduce:transition-none",
            ),
            div(
                tabindex="-1",
                autofocus=True,
                className=merge_classes(
                    "fixed flex flex-col overflow-hidden bg-white dark:bg-zinc-900 focus:outline-none transition-transform duration-500 "
                    "ease-[cubic-bezier(.32,.72,0,1)] motion-reduce:transition-none forced-colors:border "
                    + (_FLOATING[side] if floating else _PANEL[side])
                    + " "
                    + _SLIDE_FROM[side]
                    + " "
                    + ("" if side == "bottom" and not floating else _WIDTH[size])
                    + (
                        " ring-1 ring-zinc-950/10 dark:ring-white/[0.14] shadow-[0_24px_64px_-16px_rgb(24_24_27/0.45)]"
                        if floating
                        else " border-zinc-950/10 dark:border-white/[0.14] shadow-[0_0_64px_-16px_rgb(24_24_27/0.4)]"
                    ),
                    className,
                ),
                children=[
                    span(
                        aria_hidden="true",
                        className="mx-auto mt-3 h-1.5 w-12 shrink-0 rounded-full bg-zinc-950/10 dark:bg-white/[0.12]",
                    )
                    if side == "bottom"
                    else None,
                    div(
                        className="flex shrink-0 items-start justify-between gap-4 px-6 "
                        + ("pt-4 pb-2" if side == "bottom" else "pt-6 pb-4"),
                        children=[
                            div(
                                className="flex flex-col gap-1",
                                children=[
                                    h2(title, id=f"{panel}-title", className="text-lg font-semibold tracking-tight text-zinc-950 dark:text-zinc-50"),
                                    p(description, id=f"{panel}-description", className="text-sm/6 text-zinc-500 dark:text-zinc-400")
                                    if description
                                    else None,
                                ],
                            ),
                            button(
                                type="button",
                                aria_label="Close",
                                on_click=on_close,
                                className="-mt-1 -mr-2 shrink-0 cursor-pointer rounded-lg p-1.5 text-zinc-500 dark:text-zinc-400 transition "
                                "hover:rotate-90 hover:bg-zinc-950/5 dark:hover:bg-white/[0.06] hover:text-zinc-700 dark:hover:text-zinc-300 motion-reduce:hover:rotate-0 "
                                + ACCENT_RING,
                                children=[Icon("x")],
                            ),
                        ],
                    ),
                    # The footer, if any, ends the scrolling part: no padding under it.
                    div(
                        content,
                        children,
                        className="flex min-h-0 flex-1 flex-col overflow-y-auto px-6 pb-6 text-sm text-zinc-700 dark:text-zinc-300 "
                        "has-[>[data-drawer-footer]]:pb-0",
                    ),
                ],
            ),
        ],
    )


@component
def DrawerFooter(*content, children=None, className: str = ""):
    """A `Drawer`'s actions, such as Cancel and Save, by position:
    `DrawerFooter(Button("Cancel", ...), Button("Save", ...))`. Put it last in
    the drawer's content: it sits at the bottom, and stays there while the
    rest scrolls."""
    return div(
        content,
        children,
        data_drawer_footer="",
        className=merge_classes(
            "sticky bottom-0 -mx-6 mt-auto flex items-center justify-end gap-2 border-t border-zinc-950/[0.06] dark:border-white/10 "
            "bg-white/90 dark:bg-zinc-900/90 px-6 py-4 backdrop-blur-md",
            className,
        ),
    )
