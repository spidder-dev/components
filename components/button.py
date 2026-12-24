from __future__ import annotations

from typing import Callable, Optional

from spidder import merge_classes, button, component, span

from .icon import Icon
from .spinner import Spinner
from .styles import ACCENT_RING


@component
def Button(
    label: str,
    on_click: Optional[Callable[[], None]] = None,
    variant: str = "primary",
    size: str = "md",
    disabled: bool = False,
    type: str = "button",
    icon: str = "",
    loading: bool = False,
    end_icon: str = "",
    className: str = "",
    expanded: Optional[bool] = None,
    popup: str = "",
    id: str = "",
):
    """A button. `variant` is "primary", "secondary", "soft", "ghost",
    "danger" or "beam" (light travels round its border: for the one action
    a page is about, used sparingly); `size` is "sm", "md" or "lg". `icon` names an `Icon` shown
    before the label, `end_icon` one after it (`"chevron-down"`, say).
    `loading=True` shows a spinner and disables it, e.g. `loading=saving`
    with `save, saving, error = post(...)`. `type="submit"` submits its form.

    For a button that shows and hides something, `expanded` says whether
    it is showing (`expanded=open`), and `popup` what it opens: "menu",
    "listbox" or "dialog". Screen readers announce both.

    `id` is the button's id, for `focus(id)`: after a dialog closes or an
    edit is cancelled, focus can go back to the button that started it.

    Primary and danger buttons catch a sweep of light on hover."""
    return button(
        id=id if id else None,
        type=type,
        disabled=disabled or loading,
        aria_busy="true" if loading else None,
        aria_expanded=None if expanded is None else "true" if expanded else "false",
        aria_haspopup=popup if popup else None,
        on_click=on_click,
        className=merge_classes(
            "group/button relative isolate inline-flex w-fit shrink-0 cursor-pointer items-center "
        "justify-center gap-2 overflow-hidden font-medium whitespace-nowrap transition duration-150 ease-out "
        "select-none active:translate-y-px disabled:pointer-events-none disabled:opacity-50 "
        "motion-reduce:transition-none motion-reduce:active:translate-y-0 " + ACCENT_RING + " "
        + ("h-8 rounded-lg px-3 text-xs " if size == "sm" else "h-11 rounded-xl px-5 text-base " if size == "lg" else "h-9 rounded-lg px-3.5 text-sm ")
        + (
            "bg-white dark:bg-zinc-900 text-zinc-800 dark:text-zinc-200 ring-1 ring-zinc-950/10 dark:ring-white/[0.14] shadow-[0_1px_2px_rgb(24_24_27/0.06)] "
            "hover:bg-zinc-50 dark:hover:bg-zinc-800/50 hover:text-zinc-950 dark:hover:text-zinc-50 hover:ring-zinc-950/15 dark:hover:ring-white/[0.21] forced-colors:border"
            if variant == "secondary"
            else "bg-accent-soft text-accent-ink ring-1 ring-inset ring-accent/10 hover:bg-accent/10 forced-colors:border"
            if variant == "soft"
            else "text-zinc-600 dark:text-zinc-400 hover:bg-zinc-950/5 dark:hover:bg-white/[0.06] hover:text-zinc-950 dark:hover:text-zinc-50"
            if variant == "ghost"
            else "border border-transparent font-semibold text-zinc-900 dark:text-zinc-100 animate-spidder-beam "
            "[background:linear-gradient(white,white)_padding-box,conic-gradient(from_var(--spidder-angle),"
            "var(--color-zinc-200)_0%,var(--color-zinc-200)_55%,var(--color-accent-light)_75%,"
            "var(--color-accent)_88%,var(--color-zinc-200)_100%)_border-box] "
            "dark:[background:linear-gradient(var(--color-zinc-900),var(--color-zinc-900))_padding-box,conic-gradient(from_var(--spidder-angle),"
            "var(--color-zinc-700)_0%,var(--color-zinc-700)_55%,var(--color-accent-light)_75%,"
            "var(--color-accent)_88%,var(--color-zinc-700)_100%)_border-box] "
            "shadow-md shadow-accent/15 hover:shadow-lg hover:shadow-accent/20 "
            "motion-reduce:animate-none"
            if variant == "beam"
            else "bg-red-600 bg-linear-to-b from-red-600 to-red-700 text-white ring-1 ring-red-700/70 "
            "inset-shadow-[0_1px_0_rgb(255_255_255/0.22)] "
            "shadow-[0_1px_2px_rgb(127_29_29/0.25),0_6px_16px_-6px_rgb(220_38_38/0.55)] "
            "hover:from-red-700 hover:to-red-800 forced-colors:border " + "before:absolute before:inset-0 before:-z-10 before:-translate-x-full "
            "before:bg-linear-to-r before:from-transparent before:via-white/25 before:to-transparent "
            "before:transition-transform before:duration-700 hover:before:translate-x-full motion-reduce:before:hidden"
            if variant == "danger"
            else "bg-accent bg-linear-to-b from-white/15 to-transparent text-accent-contrast ring-1 ring-accent-strong "
            "inset-shadow-[0_1px_0_rgb(255_255_255/0.18)] shadow-md shadow-accent/25 "
            "hover:shadow-lg hover:shadow-accent/30 forced-colors:border "
            "before:absolute before:inset-0 before:-z-10 before:-translate-x-full "
            "before:bg-linear-to-r before:from-transparent before:via-white/25 before:to-transparent "
            "before:transition-transform before:duration-700 hover:before:translate-x-full motion-reduce:before:hidden"
        ), className
        ),
        children=[
            Spinner("", size="sm") if loading else Icon(icon, size="sm" if size == "sm" else "md") if icon else None,
            span(label),
            span(
                className="-mr-1 opacity-60 transition-transform duration-150 group-hover/button:translate-x-0.5",
                children=[Icon(end_icon, size="sm")],
            )
            if end_icon
            else None,
        ],
    )
