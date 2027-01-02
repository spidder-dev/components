from __future__ import annotations

from typing import Callable, Optional

from spidder import button, component, div, li, merge_classes, ol, p, span

from .icon import Icon
from .styles import ACCENT_RING


@component
def StepperDot(number: int, done: bool = False, now: bool = False, wrong: bool = False):
    """The circle of a `Stepper`'s step: its number, a tick, or a cross."""
    return span(
        Icon("x", size="sm") if wrong else Icon("check", size="sm") if done else str(number),
        aria_hidden="true",
        className="grid size-7 shrink-0 place-items-center rounded-full text-[13px] font-semibold tabular-nums transition-colors duration-200 "
        "motion-reduce:transition-none forced-colors:border "
        + (
            "bg-red-600 dark:bg-red-400 text-white dark:text-zinc-950"
            if wrong
            else "bg-accent text-accent-contrast"
            if done
            else "text-zinc-950 dark:text-zinc-50 ring-2 ring-accent ring-inset outline-4 outline-accent/10"
            if now
            else "text-zinc-500 dark:text-zinc-400 ring-[1.5px] ring-zinc-950/15 dark:ring-white/20 ring-inset"
        ),
    )


@component
def Stepper(
    steps: list,
    current: int,
    on_step: Optional[Callable[[int], None]] = None,
    wrong: int = -1,
    notes: Optional[dict] = None,
    vertical: bool = False,
    label: str = "Steps",
    className: str = "",
):
    """Where someone is in a task with several steps, such as a checkout or
    an import::

        step, set_step = state(0)
        Stepper(["Your details", "Delivery", "Payment", "Review"], step, on_step=set_step)

    `steps` is their names, and `current` which one it is now, from 0: those
    before it are done, and at `len(steps)` all are. With `on_step` the done
    ones can be pressed to go back, and it receives the number of the one
    pressed.

    `wrong` is the number of a step with a problem, in red with a cross; say
    what it is near the form. `notes` has a line about a step, by its name:
    `{"Delivery": "Where should it go?"}`, shown with `vertical=True`, which
    puts the steps one under the other.

    Where there is no room for the names side by side, it shows a bar, the
    step it is now and the next one."""
    last = len(steps) - 1
    told = notes or {}
    finished = current > last
    return div(
        # Side by side, or one under the other.
        ol(
            [
                li(
                    div(
                        StepperDot(i + 1, done=i < current, now=i == current, wrong=i == wrong),
                        span(
                            className="my-1.5 w-0.5 flex-1 rounded-full transition-colors duration-200 "
                            + ("bg-accent" if i < current else "bg-zinc-950/10 dark:bg-white/15"),
                        )
                        if vertical and i < last
                        else None,
                        className="flex flex-col items-center self-stretch" if vertical else "contents",
                    ),
                    div(
                        div(
                            span("Problem: " if i == wrong else "Done: " if i < current else "", className="sr-only"),
                            button(
                                name,
                                type="button",
                                on_click=lambda: on_step(i),
                                className="cursor-pointer rounded-sm text-left underline-offset-4 hover:underline " + ACCENT_RING,
                            )
                            if on_step and i < current and not vertical
                            else span(name),
                            className="text-sm font-medium "
                            + ("" if vertical else "whitespace-nowrap ")
                            + (
                                "text-red-700 dark:text-red-400"
                                if i == wrong
                                else "text-zinc-950 dark:text-zinc-50"
                                if i <= current
                                else "text-zinc-500 dark:text-zinc-400"
                            ),
                        ),
                        p(told.get(name, ""), className="text-[13px] text-zinc-500 dark:text-zinc-400") if vertical and told.get(name, "") else None,
                        className="min-w-0 flex-1 pt-1 " + ("pb-6" if i < last else "") if vertical else "",
                    ),
                    button(
                        "Change",
                        type="button",
                        aria_label=f"Change {name}",
                        on_click=lambda: on_step(i),
                        className="mt-1 cursor-pointer rounded-sm text-[13px] font-medium text-zinc-900 dark:text-zinc-100 underline decoration-zinc-400 "
                        "dark:decoration-zinc-500 underline-offset-3 hover:decoration-current " + ACCENT_RING,
                    )
                    if vertical and on_step and i < current
                    else None,
                    span(
                        className="h-0.5 min-w-4 flex-1 rounded-full transition-colors duration-200 "
                        + ("bg-accent" if i < current else "bg-zinc-950/10 dark:bg-white/15"),
                    )
                    if not vertical and i < last
                    else None,
                    key=i,
                    aria_current="step" if i == current else None,
                    className="flex items-start gap-3" if vertical else "flex items-center gap-2.5 " + ("flex-1" if i < last else ""),
                )
                for i, name in enumerate(steps)
            ],
            aria_label=label,
            className="flex flex-col" if vertical else "hidden items-center gap-2.5 @xl:flex",
        ),
        # Too narrow for the names: a bar, and the one it is now.
        div(
            div(
                [
                    span(
                        key=i,
                        className="h-1 flex-1 rounded-full transition-colors duration-200 "
                        + (
                            "bg-red-600 dark:bg-red-400"
                            if i == wrong
                            else "bg-accent"
                            if i <= current
                            else "bg-zinc-950/10 dark:bg-white/15"
                        ),
                    )
                    for i in range(len(steps))
                ],
                aria_hidden="true",
                className="flex gap-1.5",
            ),
            div(
                span(
                    Icon("check", size="sm"),
                    aria_hidden="true",
                    className="grid size-7 shrink-0 place-items-center rounded-full bg-emerald-600 dark:bg-emerald-400 text-white dark:text-zinc-950 forced-colors:border",
                )
                if finished
                else None,
                div(
                    p(
                        f"All {len(steps)} steps done" if finished else f"Step {current + 1} of {len(steps)}",
                        className="text-sm font-medium text-zinc-950 dark:text-zinc-50" if finished else "text-[13px] text-zinc-500 dark:text-zinc-400",
                    ),
                    p(steps[current], className="text-lg font-semibold tracking-tight text-zinc-950 dark:text-zinc-50") if not finished else None,
                    p(f"Problem: {steps[wrong]}", className="text-[13px] font-medium text-red-700 dark:text-red-400")
                    if wrong >= 0 and wrong != current
                    else p(f"Next: {steps[current + 1]}", className="text-[13px] text-zinc-500 dark:text-zinc-400")
                    if current < last
                    else None,
                    className="min-w-0 flex-1",
                ),
                className="flex items-center gap-3",
            ),
            role="group",
            aria_label=label,
            className="flex flex-col gap-3 @xl:hidden",
        )
        if not vertical
        else None,
        className=merge_classes("@container w-full min-w-0 text-left", className),
    )
