from __future__ import annotations

from spidder import merge_classes, button, component, div, p, span, state, unique_id

from .icon import Icon
from .styles import ACCENT_RING, SURFACE


@component
def Accordion(
    items: list,
    multiple: bool = False,
    default_open: list = [],
    level: int = 3,
    variant: str = "lines",
    className: str = "",
):
    """Questions and answers, or any sections, each opened by its title.
    `items` is a list of dicts with a `title` and `content` (text; a blank
    line starts a new paragraph). One opens at a time, closing the last,
    unless `multiple=True`. `default_open` lists the titles open at first.

    `variant` is "lines" (titles between thin rules) or "cards" (each
    section its own card).

    Each title is a button inside a heading (`level` 3 unless set), so
    screen readers list the titles among the page's headings, and say
    whether each section is expanded or collapsed. A closed section's
    content is out of reach of Tab."""
    accordion = unique_id("accordion")
    opened, set_opened = state(default_open)
    cards = variant == "cards"
    return div(
        className=merge_classes("flex w-full flex-col " + ("gap-3" if cards else ""), className),
        children=[
            div(
                className=(
                    "rounded-2xl " + SURFACE
                    if cards
                    else "border-b border-zinc-950/[0.08] dark:border-white/[0.11] last:border-b-0"
                ),
                children=[
                    div(
                        role="heading",
                        aria_level=str(level),
                        children=[
                            button(
                                id=f"{accordion}-{i}",
                                aria_expanded="true" if item["title"] in opened else "false",
                                aria_controls=f"{accordion}-{i}-panel",
                                on_click=lambda: set_opened(
                                    [title for title in opened if title != item["title"]]
                                    if item["title"] in opened
                                    else opened + [item["title"]]
                                    if multiple
                                    else [item["title"]]
                                ),
                                className="group flex w-full items-center justify-between gap-4 text-left text-sm "
                                "font-medium text-zinc-900 dark:text-zinc-100 transition-colors " + ACCENT_RING
                                + (" rounded-2xl px-5 py-4 hover:bg-zinc-950/[0.02] dark:hover:bg-white/[0.03]" if cards else " rounded-md py-4 hover:text-zinc-600 dark:hover:text-zinc-400"),
                                children=[
                                    span(item["title"]),
                                    span(
                                        className="grid size-6 shrink-0 place-items-center rounded-full text-zinc-500 dark:text-zinc-400 "
                                        "transition duration-300 ease-[cubic-bezier(.34,1.56,.64,1)] "
                                        "motion-reduce:transition-none "
                                        + (
                                            "bg-zinc-950/[0.04] dark:bg-white/5 group-hover:bg-zinc-950/[0.07] dark:group-hover:bg-white/[0.09] "
                                            + ("rotate-45 bg-accent-soft text-accent-ink" if item["title"] in opened else "")
                                            if cards
                                            else ("rotate-180" if item["title"] in opened else "")
                                        ),
                                        children=[Icon("plus" if cards else "chevron-down", size="sm")],
                                    ),
                                ],
                            )
                        ],
                    ),
                    div(
                        id=f"{accordion}-{i}-panel",
                        role="region",
                        aria_labelledby=f"{accordion}-{i}",
                        className="grid transition-[grid-template-rows,visibility] duration-300 ease-out "
                        "motion-reduce:transition-none "
                        + ("grid-rows-[1fr]" if item["title"] in opened else "invisible grid-rows-[0fr]"),
                        children=[
                            div(
                                className="overflow-hidden",
                                children=[
                                    p(
                                        item["content"],
                                        className="pb-4 text-sm/6 whitespace-pre-line text-zinc-600 dark:text-zinc-400 "
                                        + ("px-5 pb-5" if cards else "pr-10"),
                                    )
                                ],
                            )
                        ],
                    ),
                ],
            )
            for i, item in enumerate(items)
        ],
    )
