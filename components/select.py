from __future__ import annotations

from typing import Callable

from spidder import merge_classes, component, div, option, select, span

from .icon import Icon


@component
def Select(value: str, options: list, on_change: Callable[[str], None], label: str = "", placeholder: str = "", className: str = ""):
    """A drop-down of `options`, a list of strings. `on_change` receives the
    option picked. `placeholder` is shown while `value` is `""`, and can't be
    picked itself."""
    return label(
        className="group/field flex flex-col gap-1.5",
        children=[
            span(label, className="text-sm font-medium text-zinc-800 dark:text-zinc-200") if label else None,
            div(
                className="relative flex items-center",
                children=[
                    select(
                        value=value,
                        aria_label=label if label else None,
                        on_change=on_change,
                        className=merge_classes(
            "h-10 w-full cursor-pointer appearance-none rounded-lg bg-white dark:bg-zinc-900 pr-9 pl-3 text-sm "
                        + ("text-zinc-500 dark:text-zinc-400 " if placeholder and value == "" else "text-zinc-950 dark:text-zinc-50 ") +
                        "shadow-[0_1px_2px_rgb(24_24_27/0.05)] ring-1 ring-inset ring-zinc-950/12 dark:ring-white/[0.17] "
                        "transition duration-150 hover:ring-zinc-950/20 dark:hover:ring-white/[0.28] focus:outline-4 focus:outline-offset-0 "
                        "focus:outline-accent/10 focus:ring-accent forced-colors:border", className
        ),
                        # The placeholder is its own option, with a fixed value="": one
                        # made in the comprehension below lost its empty value, so the
                        # select matched nothing and showed a blank box (#95).
                        children=[option(placeholder, value="", disabled=True) if placeholder else None]
                        + [option(choice, value=choice, key=choice) for choice in options],
                    ),
                    span(
                        className="pointer-events-none absolute right-2.5 text-zinc-400 dark:text-zinc-500 transition-colors "
                        "group-focus-within/field:text-accent-ink",
                        children=[Icon("chevrons-up-down")],
                    ),
                ],
            ),
        ],
    )
