from __future__ import annotations

from spidder import merge_classes, component, div, span

from .icon import Icon


@component
def Alert(title: str, children=None, tone: str = "info", className: str = ""):
    """A message box with an icon. `tone` is "info", "success", "warning" or
    "error". Screen readers read an error or a warning out as soon as it
    appears, interrupting; an info or success message waits its turn."""
    return div(
        role="alert" if tone == "error" or tone == "warning" else "status",
        className=merge_classes(
            "relative flex gap-3.5 overflow-hidden rounded-xl bg-white p-4 text-sm ring-1 "
        "shadow-[0_1px_2px_rgb(24_24_27/0.04)] forced-colors:border "
        + (
            "bg-linear-to-r from-emerald-50 via-white to-white ring-emerald-600/15"
            if tone == "success"
            else "bg-linear-to-r from-amber-50 via-white to-white ring-amber-600/20"
            if tone == "warning"
            else "bg-linear-to-r from-red-50 via-white to-white ring-red-600/15"
            if tone == "error"
            else "bg-linear-to-r from-sky-50 via-white to-white ring-sky-600/15"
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
                    "bg-emerald-100 text-emerald-600 ring-emerald-600/15"
                    if tone == "success"
                    else "bg-amber-100 text-amber-600 ring-amber-600/20"
                    if tone == "warning"
                    else "bg-red-100 text-red-600 ring-red-600/15"
                    if tone == "error"
                    else "bg-sky-100 text-sky-600 ring-sky-600/15"
                ),
                children=[Icon(tone if tone == "success" or tone == "warning" or tone == "error" else "info")],
            ),
            div(
                className="flex flex-col gap-1 pt-1",
                children=[
                    span(title, className="font-semibold text-zinc-950"),
                    div(children, className="text-zinc-600"),
                ],
            ),
        ],
    )
