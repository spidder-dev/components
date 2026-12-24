from __future__ import annotations

from spidder import merge_classes, component, span


@component
def Skeleton(width: str = "100%", height: str = "1rem", round: bool = False, className: str = ""):
    """A shimmering placeholder in the shape of content that is still
    loading, e.g. `Skeleton("60%")` for a line of text or
    `Skeleton("2.5rem", "2.5rem", round=True)` for an avatar. Hidden from
    screen readers: announce the loading with a `Spinner` or the page."""
    return span(
        aria_hidden="true",
        style=f"width: {width}; height: {height}",
        className=merge_classes(
            "block bg-[linear-gradient(90deg,var(--color-zinc-100)_0%,var(--color-zinc-200)_50%,"
        "var(--color-zinc-100)_100%)] dark:bg-[linear-gradient(90deg,var(--color-zinc-800)_0%,var(--color-zinc-700)_50%,"
        "var(--color-zinc-800)_100%)] bg-size-[200%_100%] animate-spidder-shimmer motion-reduce:animate-none "
        + ("rounded-full" if round else "rounded-md"), className
        ),
    )
