from __future__ import annotations

from spidder import merge_classes, circle, component, div, path, span, svg


@component
def Spinner(label: str = "Loading", size: str = "md", variant: str = "ring", className: str = ""):
    """A loading indicator with a label, for while something loads. Screen
    readers announce the label; `label=""` shows the indicator alone.
    `variant` is "ring" (a spinning arc) or "dots" (three dots bouncing in a
    wave). With reduced motion the dots pulse gently instead."""
    return div(
        role="status",
        aria_label=label if label else "Loading",
        className=merge_classes(
            "inline-flex items-center gap-2.5 text-sm text-zinc-500 dark:text-zinc-400", className
        ),
        children=[
            span(
                aria_hidden="true",
                className="inline-flex items-center "
                + ("h-3.5 gap-0.5" if size == "sm" else "h-6 gap-1.5" if size == "lg" else "h-4 gap-1"),
                children=[
                    span(
                        key=delay,
                        className="rounded-full bg-accent animate-spidder-dots "
                        "motion-reduce:animate-pulse "
                        + delay
                        + (" size-1" if size == "sm" else " size-2.5" if size == "lg" else " size-1.5"),
                    )
                    for delay in ["[animation-delay:-0.32s]", "[animation-delay:-0.16s]", "[animation-delay:0s]"]
                ],
            )
            if variant == "dots"
            else svg(
                view_box="0 0 24 24",
                fill="none",
                aria_hidden="true",
                className="animate-spin text-accent motion-reduce:animate-[spin_3s_linear_infinite] "
                + ("size-3.5" if size == "sm" else "size-6" if size == "lg" else "size-4"),
                children=[
                    circle(cx="12", cy="12", r="9", stroke="currentColor", stroke_width="3", className="opacity-15"),
                    path(d="M21 12a9 9 0 0 0-9-9", stroke="currentColor", stroke_width="3", stroke_linecap="round"),
                ],
            ),
            span(label) if label else None,
        ],
    )
