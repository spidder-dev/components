from __future__ import annotations

from spidder import merge_classes, component, span


# Avatar colours, picked from the name so a person keeps theirs. White
# letters stay at 4.5:1 or more (WCAG AA) on both ends of each gradient.
AVATAR_TONES = [
    "bg-linear-to-br from-zinc-600 to-zinc-900",
    "bg-linear-to-br from-emerald-700 to-teal-800",
    "bg-linear-to-br from-amber-700 to-orange-800",
    "bg-linear-to-br from-sky-700 to-blue-800",
    "bg-linear-to-br from-rose-700 to-pink-800",
    "bg-linear-to-br from-lime-700 to-green-800",
]


@component
def Avatar(name: str, size: str = "md", className: str = ""):
    """A person's initials in a coloured circle. The colour comes from the
    name, so the same person always gets the same one. `size` is "sm", "md"
    or "lg"."""
    initials = "".join([part[0] for part in name.split()][:2]).upper()
    # Spread over the colours by the initials and the length, so two names
    # of the same length rarely share one.
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    tone = (letters.find(initials[:1]) + letters.find(initials[-1:]) + len(name)) % 6
    return span(
        initials,
        role="img",
        aria_label=name,
        title=name,
        className=merge_classes(
            "inline-flex shrink-0 items-center justify-center rounded-full font-semibold text-white "
        "ring-2 ring-white dark:ring-zinc-950 shadow-[0_1px_2px_rgb(24_24_27/0.15)] "
        + ("size-7 text-[11px] " if size == "sm" else "size-12 text-base " if size == "lg" else "size-9 text-sm ")
        + AVATAR_TONES[tone], className
        ),
    )
