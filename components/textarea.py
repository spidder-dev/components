from __future__ import annotations

from typing import Callable

from spidder import merge_classes, component, div, span, textarea, unique_id

from .icon import Icon


@component
def Textarea(
    value: str,
    on_input: Callable[[str], None],
    label: str = "",
    placeholder: str = "",
    hint: str = "",
    error: str = "",
    rows: int = 4,
    max_length: int = 0,
    autogrow: bool = False,
    variant: str = "outline",
    disabled: bool = False,
    className: str = "",
):
    """A box for longer text: a bio, a comment, a message. `on_input`
    receives the text on every keystroke. `error` shows it in red with the
    message under it, in place of the hint.

    `max_length` stops the text at that many characters and counts them
    under the box, turning amber near the end. `autogrow=True` lets the box
    grow with its text (up to 18rem) where the browser can, starting from
    `rows` lines. `variant` is "outline" (a white box with an edge) or
    "filled" (a soft grey box that turns white while you type).

    Screen readers read the hint or the error, and the count, after the
    name. Without a `label`, they name the box by its `placeholder`."""
    box = unique_id("textarea")
    count = len(value)
    described = " ".join(
        [f"{box}-error" if error else f"{box}-hint" if hint else ""] + [f"{box}-count" if max_length else ""]
    ).strip()
    return label(
        className="group/field flex flex-col gap-1.5",
        children=[
            span(label, className="text-sm font-medium text-zinc-800 dark:text-zinc-200") if label else None,
            textarea(
                value=value,
                placeholder=placeholder,
                rows=rows,
                maxlength=max_length if max_length else None,
                disabled=disabled,
                aria_label=label if label else placeholder if placeholder else None,
                aria_invalid="true" if error else None,
                aria_describedby=described if described else None,
                on_input=on_input,
                className=merge_classes(
                    "block w-full rounded-xl px-3.5 py-2.5 text-sm/6 text-zinc-950 dark:text-zinc-50 transition duration-150 "
                    "placeholder:text-zinc-500 dark:placeholder:text-zinc-400 focus:outline-4 focus:outline-offset-0 disabled:cursor-not-allowed "
                    "disabled:opacity-50 motion-reduce:transition-none forced-colors:border "
                    + ("field-sizing-content max-h-72 resize-none " if autogrow else "resize-y ")
                    + (
                        "bg-white dark:bg-zinc-900 shadow-[0_1px_2px_rgb(24_24_27/0.05)] ring-1 ring-inset "
                        if variant == "outline"
                        else "bg-zinc-950/[0.04] dark:bg-white/5 ring-1 ring-inset hover:bg-zinc-950/[0.06] dark:hover:bg-white/[0.07] focus:bg-white dark:focus:bg-zinc-900 "
                    )
                    + (
                        "ring-red-300 dark:ring-red-500/50 focus:ring-red-500 focus:outline-red-500/15"
                        if error
                        else "ring-zinc-950/12 dark:ring-white/[0.17] hover:ring-zinc-950/20 dark:hover:ring-white/[0.28] focus:ring-accent focus:outline-accent/10"
                        if variant == "outline"
                        else "ring-transparent focus:ring-accent focus:outline-accent/10"
                    ),
                    className,
                ),
            ),
            div(
                className="flex items-start justify-between gap-3",
                children=[
                    span(
                        id=f"{box}-error",
                        className="flex items-center gap-1.5 text-xs font-medium text-red-600 dark:text-red-400",
                        children=[Icon("error", size="sm"), span(error)],
                    )
                    if error
                    else span(hint, id=f"{box}-hint", className="text-xs text-zinc-500 dark:text-zinc-400")
                    if hint
                    else span(),
                    span(
                        f"{count}/{max_length}",
                        id=f"{box}-count",
                        className="shrink-0 text-xs tabular-nums transition-colors "
                        + (
                            "font-medium text-red-600 dark:text-red-400"
                            if count >= max_length
                            else "font-medium text-amber-700 dark:text-amber-300"
                            if count >= max_length * 0.9
                            else "text-zinc-500 dark:text-zinc-400"
                        ),
                    )
                    if max_length
                    else None,
                ],
            )
            if error or hint or max_length
            else None,
        ],
    )
