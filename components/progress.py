from __future__ import annotations

from spidder import merge_classes, component, div, span


@component
def Progress(value: float, label: str = "", tone: str = "accent", className: str = ""):
    """A progress bar for `value`, from 0 to 100, with an optional label and
    the percentage above it. `tone` is "accent" or "green" (done)."""
    shown = min(max(value, 0), 100)
    return div(
        className=merge_classes(
            "flex w-full flex-col gap-2", className
        ),
        children=[
            div(
                className="flex items-center justify-between text-sm",
                children=[
                    span(label, className="font-medium text-zinc-800 dark:text-zinc-200"),
                    span(f"{round(shown)}%", className="text-zinc-500 dark:text-zinc-400 tabular-nums"),
                ],
            )
            if label
            else None,
            div(
                role="progressbar",
                aria_label=label if label else "Progress",
                aria_valuemin="0",
                aria_valuemax="100",
                aria_valuenow=str(round(shown)),
                className="relative h-2 w-full overflow-hidden rounded-full bg-zinc-950/[0.06] dark:bg-white/[0.07] "
                "inset-shadow-[0_1px_2px_rgb(24_24_27/0.08)] forced-colors:border forced-colors:border-[color:CanvasText]",
                children=[
                    div(
                        style=f"width: {shown}%",
                        className="relative h-full overflow-hidden rounded-full transition-[width] duration-500 ease-out "
                        "motion-reduce:transition-none forced-colors:forced-color-adjust-none "
                        "forced-colors:bg-[color:CanvasText] forced-colors:bg-none "
                        + (
                            "bg-linear-to-r from-emerald-400 to-teal-500"
                            if tone == "green"
                            else "bg-accent"
                        ),
                        children=[
                            span(
                                className="absolute inset-0 bg-[linear-gradient(90deg,transparent,rgb(255_255_255/0.4),"
                                "transparent)] bg-size-[200%_100%] animate-spidder-shimmer motion-reduce:hidden forced-colors:hidden"
                            )
                        ],
                    ),
                ],
            ),
        ],
    )
