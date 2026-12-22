from __future__ import annotations

from typing import Callable

from spidder import merge_classes, component, div, option, select, span

from .icon import Icon


@component
def Select(value: str, options: list, on_change: Callable[[str], None], label: str = "", placeholder: str = "", className: str = ""):
    """A drop-down of `options`, a list of strings. `on_change` receives the
    option picked. `placeholder` is shown while `value` is `""`, and can't be
    picked itself."""
    entries = ([""] + options) if placeholder else options
    return label(
        className="group/field flex flex-col gap-1.5",
        children=[
            span(label, className="text-sm font-medium text-zinc-800") if label else None,
            div(
                className="relative flex items-center",
                children=[
                    select(
                        value=value,
                        aria_label=label if label else None,
                        on_change=on_change,
                        className=merge_classes(
            "h-10 w-full cursor-pointer appearance-none rounded-lg bg-white pr-9 pl-3 text-sm "
                        + ("text-zinc-500 " if placeholder and value == "" else "text-zinc-950 ") +
                        "shadow-[0_1px_2px_rgb(24_24_27/0.05)] ring-1 ring-inset ring-zinc-950/12 "
                        "transition duration-150 hover:ring-zinc-950/20 focus:outline-4 focus:outline-offset-0 "
                        "focus:outline-accent/10 focus:ring-accent forced-colors:border", className
        ),
                        children=[
                            option(
                                placeholder if choice == "" else choice,
                                value=choice,
                                disabled=choice == "",
                                key=choice,
                            )
                            for choice in entries
                        ],
                    ),
                    span(
                        className="pointer-events-none absolute right-2.5 text-zinc-400 transition-colors "
                        "group-focus-within/field:text-accent-ink",
                        children=[Icon("chevrons-up-down")],
                    ),
                ],
            ),
        ],
    )
