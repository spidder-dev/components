from __future__ import annotations

from typing import Callable

from spidder import merge_classes, component, div, input, span, unique_id

# Every thumb rule twice: Chrome, Safari and Edge style ::-webkit-slider-thumb,
# Firefox ::-moz-range-thumb, and a selector list naming both would be dropped.
_THUMB = (
    "[&::-webkit-slider-thumb]:appearance-none [&::-webkit-slider-thumb]:rounded-full "
    "[&::-webkit-slider-thumb]:bg-white dark:[&::-webkit-slider-thumb]:bg-zinc-900 [&::-webkit-slider-thumb]:transition-transform "
    "[&::-webkit-slider-thumb]:duration-150 [&::-webkit-slider-thumb]:ease-[cubic-bezier(.34,1.56,.64,1)] "
    "[&::-moz-range-thumb]:rounded-full [&::-moz-range-thumb]:bg-white dark:[&::-moz-range-thumb]:bg-zinc-900 "
    "[&::-moz-range-thumb]:transition-transform [&::-moz-range-thumb]:duration-150 "
    "[&::-moz-range-thumb]:ease-[cubic-bezier(.34,1.56,.64,1)] "
    "focus-visible:[&::-webkit-slider-thumb]:outline-3 focus-visible:[&::-webkit-slider-thumb]:outline-offset-2 "
    "focus-visible:[&::-webkit-slider-thumb]:outline-accent/50 "
    "focus-visible:[&::-moz-range-thumb]:outline-3 focus-visible:[&::-moz-range-thumb]:outline-offset-2 "
    "focus-visible:[&::-moz-range-thumb]:outline-accent/50 "
    "motion-reduce:[&::-webkit-slider-thumb]:transition-none motion-reduce:[&::-moz-range-thumb]:transition-none "
    # High Contrast: a Canvas handle ringed in CanvasText, on the CanvasText fill.
    "forced-colors:[&::-webkit-slider-thumb]:forced-color-adjust-none "
    "forced-colors:[&::-webkit-slider-thumb]:bg-[color:Canvas] "
    "forced-colors:[&::-webkit-slider-thumb]:shadow-[0_0_0_2px_CanvasText] "
    "forced-colors:[&::-moz-range-thumb]:forced-color-adjust-none "
    "forced-colors:[&::-moz-range-thumb]:bg-[color:Canvas] "
    "forced-colors:[&::-moz-range-thumb]:shadow-[0_0_0_2px_CanvasText] "
)


@component
def Slider(
    value: float,
    on_input: Callable[[float], None],
    label: str = "",
    min: float = 0,
    max: float = 100,
    step: float = 1,
    suffix: str = "",
    variant: str = "default",
    disabled: bool = False,
    className: str = "",
):
    """Pick a number in a range by dragging, or with the arrow keys. `on_input`
    receives the number as it moves. `label` and the value (with `suffix`,
    such as "%") sit above the bar.

    `variant` is "default" (a thin bar with a round handle) or "thick" (a
    tall bar the fill runs through, with the handle inside it).

    It is a real range input, so keyboards, touch and forms treat it as one:
    arrows move it a `step`, Page Up and Page Down further, Home and End to
    the ends. Screen readers read the value with its `suffix`."""
    slider = unique_id("slider")
    thick = variant == "thick"
    # The handle's centre runs from half its width in from one end to half its
    # width in from the other, so the fill ends there, not at the bare percentage.
    thumb = 24 if thick else 18
    part = (min(max(value, min), max) - min) / (max - min) * 100 if max > min else 0
    reach = thumb - part * thumb / 100 if thick else thumb / 2 - part * thumb / 100
    return div(
        className=merge_classes(
            "flex w-full flex-col gap-2.5 " + ("opacity-50" if disabled else ""), className
        ),
        children=[
            label(
                for_=slider,
                className="flex items-center justify-between text-sm",
                children=[
                    span(label, className="font-medium text-zinc-800 dark:text-zinc-200"),
                    span(f"{value}{suffix}", aria_hidden="true", className="text-zinc-500 dark:text-zinc-400 tabular-nums"),
                ],
            )
            if label
            else None,
            div(
                className="relative flex items-center " + ("h-6" if thick else "h-[18px]"),
                children=[
                    div(
                        className="absolute inset-x-0 overflow-hidden rounded-full forced-colors:border forced-colors:border-[color:CanvasText] "
                        + (
                            "h-6 bg-zinc-950/[0.06] dark:bg-white/[0.07] inset-shadow-[0_1px_2px_rgb(24_24_27/0.1)]"
                            if thick
                            else "h-1.5 bg-zinc-950/[0.08] dark:bg-white/10 inset-shadow-[0_1px_1px_rgb(24_24_27/0.08)]"
                        ),
                        children=[
                            div(
                                style=f"width: calc({part}% + {reach}px)",
                                className="h-full rounded-full bg-accent bg-linear-to-b from-white/15 to-transparent "
                                "forced-colors:forced-color-adjust-none forced-colors:bg-[color:CanvasText] forced-colors:bg-none",
                            )
                        ],
                    ),
                    input(
                        type="range",
                        id=slider,
                        # After min, max and step: set first, the browser would fit the
                        # value to the default 0 to 100 in steps of 1, and keep it there.
                        min=min,
                        max=max,
                        step=step,
                        value=value,
                        disabled=disabled,
                        aria_label=label if label else None,
                        aria_valuetext=f"{value}{suffix}",
                        on_input=on_input,
                        className="relative m-0 w-full appearance-none bg-transparent focus:outline-none "
                        "[&::-webkit-slider-runnable-track]:h-full [&::-moz-range-track]:h-full "
                        "[&::-moz-range-track]:bg-transparent "
                        + _THUMB
                        + ("cursor-not-allowed " if disabled else "cursor-grab active:cursor-grabbing ")
                        + (
                            "h-6 [&::-webkit-slider-thumb]:size-6 [&::-webkit-slider-thumb]:border-[3px] "
                            "[&::-webkit-slider-thumb]:border-solid [&::-webkit-slider-thumb]:border-transparent "
                            "[&::-webkit-slider-thumb]:bg-clip-padding "
                            "[&::-webkit-slider-thumb]:shadow-[0_1px_3px_rgb(24_24_27/0.3)] "
                            "[&::-moz-range-thumb]:size-6 [&::-moz-range-thumb]:border-[3px] "
                            "[&::-moz-range-thumb]:border-solid [&::-moz-range-thumb]:border-transparent "
                            "[&::-moz-range-thumb]:bg-clip-padding "
                            "[&::-moz-range-thumb]:shadow-[0_1px_3px_rgb(24_24_27/0.3)] "
                            if thick
                            else "h-[18px] [&::-webkit-slider-thumb]:size-[18px] "
                            "[&::-webkit-slider-thumb]:shadow-[0_0_0_1px_rgb(24_24_27/0.12),0_1px_3px_rgb(24_24_27/0.2)] "
                            "[&::-moz-range-thumb]:size-[18px] [&::-moz-range-thumb]:border-0 "
                            "[&::-moz-range-thumb]:shadow-[0_0_0_1px_rgb(24_24_27/0.12),0_1px_3px_rgb(24_24_27/0.2)] "
                        )
                        + (
                            ""
                            if disabled
                            else "hover:[&::-webkit-slider-thumb]:scale-110 hover:[&::-moz-range-thumb]:scale-110 "
                            "active:[&::-webkit-slider-thumb]:scale-95 active:[&::-moz-range-thumb]:scale-95"
                        ),
                    ),
                ],
            ),
        ],
    )
