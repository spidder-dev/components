from __future__ import annotations

from typing import Callable

from spidder import merge_classes, component, fieldset, input, label, legend, span, unique_id



@component
def RadioGroup(
    options: list,
    value: str,
    on_change: Callable[[str], None],
    label: str = "",
    variant: str = "list",
    columns: int = 1,
    disabled: bool = False,
    className: str = "",
):
    """Pick one of a few choices. Each option is a string, or a dict with a
    `value`, a `label`, and optionally a `description` and `disabled`.
    `on_change` receives the value of the option picked.

    `variant` is "list" (round buttons, one under another) or "cards"
    (each choice a tile, `columns` to a row, the picked one outlined).

    These are real radio buttons, so a keyboard moves between the choices
    with the arrow keys, and Tab enters and leaves the group in one step.
    `label` names the group for screen readers, which read each choice's
    description after its label."""
    group = unique_id("radio")
    items = [
        {"value": option, "label": option} if isinstance(option, str) else option for option in options
    ]
    cards = variant == "cards"
    return fieldset(
        disabled=disabled,
        className=merge_classes("flex min-w-0 flex-col gap-3", className),
        children=[
            legend(label, className="mb-3 text-sm font-medium text-zinc-800 dark:text-zinc-200") if label else None,
            span(
                className="grid gap-3 "
                + ("sm:grid-cols-2" if cards and columns == 2 else "sm:grid-cols-3" if cards and columns >= 3 else ""),
                children=[
                    _RadioChoice(
                        group,
                        i,
                        item,
                        item["value"] == value,
                        cards,
                        disabled or item.get("disabled", False),
                        on_change,
                    )
                    for i, item in enumerate(items)
                ],
            ),
        ],
    )


@component
def _RadioChoice(group: str, i: int, item: dict, picked: bool, cards: bool, off: bool, on_change: Callable[[str], None]):
    description = item.get("description", "")
    return label(
        className="group relative flex items-start gap-3 select-none "
        + ("cursor-not-allowed opacity-50 " if off else "cursor-pointer ")
        + (
            "rounded-xl p-4 ring-1 transition duration-150 motion-reduce:transition-none "
            "has-focus-visible:outline-3 has-focus-visible:outline-offset-2 has-focus-visible:outline-accent/50 "
            "forced-colors:border "
            + (
                "bg-accent-soft ring-2 ring-accent forced-colors:border-[color:Highlight] "
                if picked
                else "bg-white dark:bg-zinc-900 ring-zinc-950/10 dark:ring-white/[0.14] shadow-[0_1px_2px_rgb(24_24_27/0.05)] "
                + ("" if off else "hover:ring-zinc-950/20 dark:hover:ring-white/[0.28] hover:shadow-sm ")
            )
            if cards
            else ""
        ),
        children=[
            input(
                type="radio",
                name=group,
                value=item["value"],
                checked=picked,
                disabled=off,
                aria_label=item["label"],
                aria_describedby=f"{group}-{i}-description" if description else None,
                on_change=lambda _: on_change(item["value"]),
                className="peer sr-only",
            ),
            span(
                className="mt-px flex size-[18px] shrink-0 items-center justify-center rounded-full "
                "transition duration-150 motion-reduce:transition-none "
                "forced-colors:border forced-colors:border-[color:CanvasText] "
                + ("order-last ml-auto " if cards else "peer-focus-visible:outline-3 peer-focus-visible:outline-offset-2 peer-focus-visible:outline-accent/50 ")
                + ("" if off else "group-active:scale-90 ")
                + (
                    "bg-accent bg-linear-to-b from-white/15 to-transparent ring-1 ring-accent-strong "
                    "shadow-sm shadow-accent/30 forced-colors:forced-color-adjust-none "
                    "forced-colors:bg-[color:CanvasText]"
                    if picked
                    else "bg-white dark:bg-zinc-900 ring-1 ring-zinc-950/15 dark:ring-white/[0.21] shadow-[0_1px_2px_rgb(24_24_27/0.05)] "
                    + ("" if off else "group-hover:ring-accent/40")
                ),
                children=[
                    span(
                        className="size-1.5 rounded-full bg-white dark:bg-zinc-900 transition duration-200 "
                        "ease-[cubic-bezier(.34,1.56,.64,1)] forced-colors:bg-[color:Canvas] "
                        + ("scale-100 opacity-100" if picked else "scale-0 opacity-0")
                    )
                ],
            ),
            span(
                className="flex min-w-0 flex-col gap-0.5",
                children=[
                    span(
                        item["label"],
                        className="text-sm font-medium " + ("text-accent-ink" if cards and picked else "text-zinc-900 dark:text-zinc-100"),
                    ),
                    span(
                        description,
                        id=f"{group}-{i}-description",
                        className="text-sm " + ("text-zinc-600 dark:text-zinc-400" if cards and picked else "text-zinc-500 dark:text-zinc-400"),
                    )
                    if description
                    else None,
                ],
            ),
        ],
    )
