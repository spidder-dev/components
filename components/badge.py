from __future__ import annotations

from spidder import merge_classes, component, span


@component
def Badge(label: str, tone: str = "slate", dot: bool = False, className: str = ""):
    """A small label. `tone` is "slate", "green", "amber", "red", "blue" or
    "indigo"; `dot=True` adds a status dot (a green one gently pulses, for
    something live)."""
    return span(
        className=merge_classes(
            "inline-flex w-fit items-center gap-1.5 rounded-full px-2.5 py-0.5 text-xs font-medium "
        "whitespace-nowrap ring-1 ring-inset "
        + (
            "bg-emerald-50 dark:bg-emerald-500/10 text-emerald-700 dark:text-emerald-300 ring-emerald-600/20 dark:ring-emerald-400/30"
            if tone == "green"
            else "bg-amber-50 dark:bg-amber-500/10 text-amber-800 dark:text-amber-200 ring-amber-600/25 dark:ring-amber-400/35"
            if tone == "amber"
            else "bg-red-50 dark:bg-red-500/10 text-red-700 dark:text-red-300 ring-red-600/20 dark:ring-red-400/30"
            if tone == "red"
            else "bg-sky-50 dark:bg-sky-500/10 text-sky-700 dark:text-sky-300 ring-sky-600/20 dark:ring-sky-400/30"
            if tone == "blue"
            else "bg-indigo-50 dark:bg-indigo-500/10 text-indigo-700 dark:text-indigo-300 ring-indigo-600/20 dark:ring-indigo-400/30"
            if tone == "indigo"
            else "bg-zinc-50 dark:bg-zinc-800/50 text-zinc-700 dark:text-zinc-300 ring-zinc-500/20"
        ), className
        ),
        children=[
            span(
                className="relative flex size-1.5",
                children=[
                    span(
                        className="absolute inline-flex size-full animate-ping rounded-full bg-emerald-400 opacity-60 "
                        "motion-reduce:hidden"
                    )
                    if tone == "green"
                    else None,
                    span(
                        className="relative inline-flex size-1.5 rounded-full "
                        + (
                            "bg-emerald-500"
                            if tone == "green"
                            else "bg-amber-500"
                            if tone == "amber"
                            else "bg-red-500"
                            if tone == "red"
                            else "bg-sky-500"
                            if tone == "blue"
                            else "bg-indigo-500"
                            if tone == "indigo"
                            else "bg-zinc-400 dark:bg-zinc-500"
                        ),
                    ),
                ],
            )
            if dot
            else None,
            span(label),
        ],
    )
