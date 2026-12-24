from __future__ import annotations

from typing import Callable, Optional

from spidder import merge_classes, component, div, input, span, unique_id

from .icon import Icon


@component
def TextField(
    value: str,
    on_input: Callable[[str], None],
    label: str = "",
    placeholder: str = "",
    type: str = "text",
    hint: str = "",
    error: str = "",
    icon: str = "",
    id: str = "",
    autocomplete: str = "",
    on_blur: Optional[Callable[[], None]] = None,
    className: str = "",
):
    """A text box with an optional label, hint and leading `icon`. `on_input`
    receives the text on every keystroke. `error` shows the box in red with
    the message under it, in place of the hint.

    `id` is the box's id, for `focus(id)`: a form can move the keyboard to
    its first field with an error. `autocomplete` tells the browser what the
    box holds, so it can offer what it knows: `"name"`, `"email"`, `"tel"`,
    `"username"`, `"current-password"`, `"new-password"`, `"one-time-code"`,
    or `"off"`. `on_blur` runs when the box loses focus, for checking a
    field once the person has left it rather than at every keystroke.

    Without a `label`, screen readers name the box by its `placeholder`:
    give it one or the other. They read the hint, or the error, after the
    name."""
    generated = unique_id("field")
    field = id if id else generated
    return label(
        className="group/field flex flex-col gap-1.5",
        children=[
            span(label, className="text-sm font-medium text-zinc-800 dark:text-zinc-200") if label else None,
            div(
                className="relative flex items-center",
                children=[
                    span(
                        className="pointer-events-none absolute left-3 transition-colors duration-150 "
                        + ("text-red-400" if error else "text-zinc-400 dark:text-zinc-500 group-focus-within/field:text-accent-ink"),
                        children=[Icon(icon)],
                    )
                    if icon
                    else None,
                    input(
                        id=id if id else None,
                        type=type,
                        value=value,
                        autocomplete=autocomplete if autocomplete else None,
                        placeholder=placeholder,
                        aria_label=label if label else placeholder if placeholder else None,
                        aria_invalid="true" if error else None,
                        aria_describedby=f"{field}-error" if error else f"{field}-hint" if hint else None,
                        on_input=on_input,
                        on_blur=on_blur,
                        className=merge_classes(
            "h-10 w-full rounded-lg bg-white dark:bg-zinc-900 px-3 text-sm text-zinc-950 dark:text-zinc-50 "
                        "shadow-[0_1px_2px_rgb(24_24_27/0.05)] ring-1 ring-inset transition duration-150 forced-colors:border "
                        "placeholder:text-zinc-500 dark:placeholder:text-zinc-400 focus:outline-4 focus:outline-offset-0 "
                        + ("pl-9.5 " if icon else "")
                        + (
                            "ring-red-300 dark:ring-red-500/50 focus:ring-red-500 focus:outline-red-500/15"
                            if error
                            else "ring-zinc-950/12 dark:ring-white/[0.17] hover:ring-zinc-950/20 dark:hover:ring-white/[0.28] focus:ring-accent focus:outline-accent/10"
                        ), className
        ),
                    ),
                ],
            ),
            span(
                id=f"{field}-error",
                className="flex items-center gap-1.5 text-xs font-medium text-red-600 dark:text-red-400",
                children=[Icon("error", size="sm"), span(error)],
            )
            if error
            else span(hint, id=f"{field}-hint", className="text-xs text-zinc-500 dark:text-zinc-400")
            if hint
            else None,
        ],
    )
