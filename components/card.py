from __future__ import annotations

from spidder import merge_classes, component, div, h3, p, span

from .icon import Icon
from .styles import SURFACE


@component
def Card(title: str = "", *content, children=None, description: str = "", icon: str = "", highlight: bool = False, className: str = ""):
    """A panel. The title, description and `icon` (an `Icon` name, shown in a
    tinted tile beside the title) are optional; the content goes below, after
    the title by position, `Card("Plan", p("..."), p("..."))`, or as
    `children=`. A card without a title takes `Card("", ...)`.
    `highlight=True` sends light round its border and gives it a soft glow,
    to set one card apart, such as the plan you recommend."""
    return div(
        className=merge_classes(
            "flex flex-col gap-6 rounded-2xl p-6 "
        + (
            "border border-transparent animate-spidder-beam motion-reduce:animate-none "
            "[background:linear-gradient(white,white)_padding-box,conic-gradient(from_var(--spidder-angle),"
            "var(--color-zinc-200)_0%,var(--color-zinc-200)_50%,var(--color-accent-light)_72%,"
            "var(--color-accent)_86%,var(--color-zinc-200)_100%)_border-box] "
            "dark:[background:linear-gradient(var(--color-zinc-900),var(--color-zinc-900))_padding-box,conic-gradient(from_var(--spidder-angle),"
            "var(--color-zinc-700)_0%,var(--color-zinc-700)_50%,var(--color-accent-light)_72%,"
            "var(--color-accent)_86%,var(--color-zinc-700)_100%)_border-box] "
            "shadow-xl shadow-accent/10"
            if highlight
            else SURFACE
        ), className
        ),
        children=[
            div(
                className="flex items-start gap-3.5",
                children=[
                    span(
                        className="flex size-10 shrink-0 items-center justify-center rounded-xl bg-accent-soft text-accent-ink "
                        "ring-1 ring-inset ring-accent/10",
                        children=[Icon(icon, size="lg")],
                    )
                    if icon
                    else None,
                    div(
                        className="flex flex-col gap-1",
                        children=[
                            h3(title, className="text-base font-semibold tracking-tight text-zinc-950 dark:text-zinc-50"),
                            p(description, className="text-sm text-zinc-500 dark:text-zinc-400") if description else None,
                        ],
                    ),
                ],
            )
            if title
            else None,
            content,
            children,
        ],
    )
