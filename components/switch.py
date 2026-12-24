from __future__ import annotations

from typing import Callable

from spidder import merge_classes, button, component, span, unique_id

from .styles import ACCENT_RING


@component
def Switch(checked: bool, on_change: Callable[[bool], None], label: str = "", description: str = "", disabled: bool = False, className: str = ""):
    """An on/off switch, with its label beside it. `on_change` receives the
    new state; clicking the label toggles it too. Its knob stretches while
    pressed and springs across.
    `disabled` locks it as it is: it is dimmed, and neither mouse, keyboard nor
    a click on the label can toggle it. Screen readers read the description
    after the label."""
    switch = unique_id("switch")
    # A label around the button: a click on the text presses the switch, and
    # the text belongs to it, so it is exempt from contrast rules when the
    # switch is disabled, as WCAG allows.
    return label(
        for_=f"{switch}-control",
        className=merge_classes(
            "flex w-fit items-start gap-3" + (" cursor-not-allowed opacity-50" if disabled else ""), className
        ),
        children=[
            button(
                id=f"{switch}-control",
                type="button",
                role="switch",
                aria_checked="true" if checked else "false",
                aria_label=label if label else None,
                aria_describedby=f"{switch}-description" if description and label else None,
                disabled=disabled,
                on_click=lambda: on_change(not checked) if not disabled else None,
                className="group/switch relative mt-px inline-flex h-6 w-11 shrink-0 items-center "
                + ("cursor-not-allowed " if disabled else "cursor-pointer ")
                + "rounded-full p-0.5 transition-colors duration-200 ease-out motion-reduce:transition-none " + ACCENT_RING + " "
                + "forced-colors:border forced-colors:border-[color:CanvasText] forced-colors:p-px "
                + (
                    "bg-accent inset-shadow-[0_1px_2px_rgb(0_0_0/0.25)] "
                    "forced-colors:forced-color-adjust-none forced-colors:border-[color:CanvasText] "
                    "forced-colors:bg-[color:CanvasText] justify-end"
                    if checked
                    else "bg-zinc-200 dark:bg-zinc-700 inset-shadow-[0_1px_2px_rgb(0_0_0/0.1)] justify-start"
                    + ("" if disabled else " hover:bg-zinc-300 dark:hover:bg-zinc-600")
                ),
                children=[
                    span(
                        className="h-5 w-5 rounded-full bg-white dark:bg-zinc-900 shadow-[0_1px_3px_rgb(0_0_0/0.25),0_1px_1px_rgb(0_0_0/0.06)] "
                        "transition-all duration-300 ease-[cubic-bezier(.34,1.56,.64,1)] motion-reduce:transition-none "
                        "forced-colors:forced-color-adjust-none "
                        + ("forced-colors:bg-[color:Canvas]" if checked else "forced-colors:bg-[color:CanvasText]")
                        + ("" if disabled else " group-active/switch:w-6"),
                    ),
                ],
            ),
            span(
                className="flex flex-col gap-0.5 select-none " + ("cursor-not-allowed" if disabled else "cursor-pointer"),
                children=[
                    span(label, className="text-sm font-medium text-zinc-900 dark:text-zinc-100"),
                    span(description, id=f"{switch}-description", className="text-sm text-zinc-500 dark:text-zinc-400") if description else None,
                ],
            )
            if label
            else None,
        ],
    )
