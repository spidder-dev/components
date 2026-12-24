from __future__ import annotations

from spidder import merge_classes, component, kbd, span, state

# Where the tip sits, and where its arrow points, for each side.
_PLACE = {
    "top": "bottom-full left-1/2 mb-2 -translate-x-1/2 origin-bottom",
    "bottom": "top-full left-1/2 mt-2 -translate-x-1/2 origin-top",
    "left": "right-full top-1/2 mr-2 -translate-y-1/2 origin-right",
    "right": "left-full top-1/2 ml-2 -translate-y-1/2 origin-left",
}
_ARROW = {
    "top": "-bottom-1 left-1/2 -ml-1 border-r border-b",
    "bottom": "-top-1 left-1/2 -ml-1 border-l border-t",
    "left": "-right-1 top-1/2 -mt-1 border-t border-r",
    "right": "-left-1 top-1/2 -mt-1 border-b border-l",
}
# The few pixels it slides in from, towards the thing it points at, and the
# move back once shown: along one axis only, as the other centres it.
_FROM = {
    "top": "translate-y-1 starting:translate-y-1! group-hover/tip:translate-y-0 group-has-[:focus-visible]/tip:translate-y-0",
    "bottom": "-translate-y-1 starting:-translate-y-1! group-hover/tip:translate-y-0 group-has-[:focus-visible]/tip:translate-y-0",
    "left": "translate-x-1 starting:translate-x-1! group-hover/tip:translate-x-0 group-has-[:focus-visible]/tip:translate-x-0",
    "right": "-translate-x-1 starting:-translate-x-1! group-hover/tip:translate-x-0 group-has-[:focus-visible]/tip:translate-x-0",
}


@component
def Tooltip(
    text: str,
    *content,
    children=None,
    side: str = "top",
    shortcut: str = "",
    variant: str = "dark",
    className: str = "",
):
    """A short label that appears beside its content while the pointer is
    over it or the keyboard focus is on it, after a moment's pause:
    `Tooltip("Copy link", button(Icon("copy"), aria_label="Copy link"))`, or
    `children=[...]`.
    `side` is "top", "bottom", "left" or "right"; `shortcut` shows a key
    after the text, such as "⌘C". `variant` is "dark" or "light".

    It stays while the pointer moves onto it, and Escape hides it.

    Screen readers do not read it: it is for people who see the screen.
    Give the control its own name with the same words, as in
    `button(aria_label="Copy", ...)`, so everyone gets it."""
    dismissed, set_dismissed = state(False)
    dark = variant == "dark"
    return span(
        className="group/tip relative inline-flex",
        on_keydown=lambda key: set_dismissed(True) if key == "Escape" else None,
        on_mouseenter=lambda: set_dismissed(False),
        on_focusin=lambda: set_dismissed(False),
        children=[
            content,
            children,
            span(
                role="tooltip",
                className=merge_classes(
                    # Hidden, it is display: none, so a tip near the edge of the
                    # screen never makes the page scroll sideways. The fade still
                    # runs: display waits out the transition, and the starting:
                    # values are where it fades in from (important, or the hover
                    # rules, which are more specific, would win). Invisible
                    # until the pause is over, so it cannot catch the pointer.
                    "pointer-events-none absolute z-50 hidden invisible w-max max-w-64 items-center gap-2 rounded-lg "
                    "px-2.5 py-1.5 text-xs/5 font-medium opacity-0 transition-[opacity,translate,scale,visibility,display] "
                    "transition-discrete duration-150 ease-out scale-95 starting:invisible! starting:opacity-0! "
                    "starting:scale-95! motion-reduce:transition-none forced-colors:border "
                    # A margin of hover round it, so the pointer can cross the gap.
                    "before:absolute before:-inset-2 before:content-[''] "
                    + _PLACE[side]
                    + " "
                    + _FROM[side]
                    + (
                        " "
                        if dismissed
                        else " group-hover/tip:pointer-events-auto group-hover/tip:flex group-hover/tip:visible group-hover/tip:opacity-100 "
                        "group-hover/tip:scale-100 group-hover/tip:delay-300 group-has-[:focus-visible]/tip:flex "
                        "group-has-[:focus-visible]/tip:visible "
                        "group-has-[:focus-visible]/tip:opacity-100 group-has-[:focus-visible]/tip:scale-100 "
                    )
                    + (
                        "bg-zinc-900 dark:bg-zinc-800 text-white shadow-lg shadow-zinc-950/20 dark:shadow-black/40"
                        if dark
                        else "bg-white dark:bg-zinc-900 text-zinc-700 dark:text-zinc-300 ring-1 ring-zinc-950/10 dark:ring-white/[0.14] shadow-lg shadow-zinc-950/10 dark:shadow-black/20"
                    ),
                    className,
                ),
                children=[
                    span(text),
                    kbd(
                        shortcut,
                        aria_hidden="true",
                        className="rounded-md px-1.5 font-sans text-[11px] tracking-wide "
                        + ("bg-white/10 text-zinc-300" if dark else "bg-zinc-100 dark:bg-zinc-800 text-zinc-600 dark:text-zinc-400"),
                    )
                    if shortcut
                    else None,
                    span(
                        className="absolute size-2 rotate-45 "
                        + _ARROW[side]
                        + (" border-transparent bg-zinc-900 dark:bg-zinc-800" if dark else " border-zinc-950/10 dark:border-white/[0.14] bg-white dark:bg-zinc-900")
                    ),
                ],
            ),
        ],
    )
