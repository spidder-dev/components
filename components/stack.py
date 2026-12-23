from __future__ import annotations

from spidder import merge_classes, component, div


@component
def Stack(*content, children=None, gap: str = "md", horizontal: bool = False, justify: str = "start", className: str = ""):
    """Lays its children out in a column, or a row with `horizontal=True`:
    `Stack(p("..."), Button("Save"))`, or `children=[...]`. `gap` is "sm",
    "md" or "lg"; `justify` is "start", "center", "end" or "between", e.g.
    `Stack(Button("Cancel"), Button("Delete"), horizontal=True, justify="end")`
    for a row of buttons at the bottom of a dialog."""
    return div(
        content,
        children,
        className=merge_classes(
            "flex "
        + ("flex-row flex-wrap items-center " if horizontal else "flex-col ")
        + ("gap-2 " if gap == "sm" else "gap-6 " if gap == "lg" else "gap-4 ")
        + (
            "justify-end"
            if justify == "end"
            else "justify-center"
            if justify == "center"
            else "justify-between"
            if justify == "between"
            else "justify-start"
        ), className
        ),
    )
