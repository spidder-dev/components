from __future__ import annotations

from typing import Callable

from spidder import merge_classes, component, input, span, unique_id

from .icon import Icon


@component
def Checkbox(checked: bool, on_change: Callable[[bool], None], label: str, description: str = "", disabled: bool = False, className: str = ""):
    """A checkbox with its label, and an optional description under it.
    Clicking anywhere on it toggles it; it is a real checkbox underneath, so
    keyboards and forms treat it as one.
    `disabled` locks it as it is: it is dimmed, and neither mouse nor keyboard can toggle it.
    Screen readers read the description after the label."""
    box = unique_id("checkbox")
    return label(
        className=merge_classes(
            "group flex w-fit items-start gap-3 select-none "
            + ("cursor-not-allowed opacity-50" if disabled else "cursor-pointer"),
            className,
        ),
        children=[
            input(
                type="checkbox",
                checked=checked,
                aria_label=label,
                aria_describedby=f"{box}-description" if description else None,
                disabled=disabled,
                on_change=on_change,
                className="peer sr-only",
            ),
            span(
                className="mt-px flex size-[18px] shrink-0 items-center justify-center rounded-[6px] "
                "transition duration-150 peer-focus-visible:outline-3 "
                "peer-focus-visible:outline-offset-2 peer-focus-visible:outline-accent/50 "
                "motion-reduce:transition-none forced-colors:border forced-colors:border-[color:CanvasText] "
                + ("" if disabled else "group-active:scale-90 ")
                + (
                    "bg-accent bg-linear-to-b from-white/15 to-transparent text-accent-contrast ring-1 ring-accent-strong "
                    "inset-shadow-[0_1px_0_rgb(255_255_255/0.18)] shadow-sm shadow-accent/30 "
                    "forced-colors:forced-color-adjust-none forced-colors:border-[color:CanvasText] "
                    "forced-colors:bg-[color:CanvasText] forced-colors:text-[color:Canvas]"
                    if checked
                    else "bg-white dark:bg-zinc-900 text-transparent ring-1 ring-zinc-950/15 dark:ring-white/[0.21] shadow-[0_1px_2px_rgb(24_24_27/0.05)] "
                    + ("" if disabled else "group-hover:ring-accent/40")
                ),
                children=[
                    span(
                        className="transition duration-200 ease-[cubic-bezier(.34,1.56,.64,1)] "
                        + ("scale-100 rotate-0 opacity-100" if checked else "scale-0 -rotate-45 opacity-0"),
                        children=[Icon("check", size="sm")],
                    )
                ],
            ),
            span(
                className="flex flex-col gap-0.5",
                children=[
                    span(label, className="text-sm font-medium text-zinc-900 dark:text-zinc-100"),
                    span(description, id=f"{box}-description", className="text-sm text-zinc-500 dark:text-zinc-400") if description else None,
                ],
            ),
        ],
    )
