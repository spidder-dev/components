"""The classes several components share, so they look like one family."""

# The focus ring every control shares: a soft halo in the accent, only for keyboard
# focus (a mouse click does not show it).
ACCENT_RING = "focus-visible:outline-3 focus-visible:outline-offset-2 focus-visible:outline-accent/50"

# The raised surface cards, tables and menus share: a hairline edge and two
# soft shadows, one close and one wide. High Contrast mode drops rings and
# shadows, so there it has a border instead, in the mode's own text colour.
SURFACE = (
    "bg-white dark:bg-zinc-900 ring-1 ring-zinc-950/[0.07] dark:ring-white/10 "
    "shadow-[0_1px_2px_rgb(24_24_27/0.04),0_8px_24px_-8px_rgb(24_24_27/0.08)] forced-colors:border"
)

# A tick box, ticked and not: Checkbox's, and the ones in DataTable's rows.
BOX_ON = (
    "bg-accent bg-linear-to-b from-white/15 to-transparent text-accent-contrast ring-1 ring-accent-strong "
    "inset-shadow-[0_1px_0_rgb(255_255_255/0.18)] shadow-sm shadow-accent/30 "
    "forced-colors:forced-color-adjust-none forced-colors:border-[color:CanvasText] "
    "forced-colors:bg-[color:CanvasText] forced-colors:text-[color:Canvas]"
)
BOX_OFF = (
    "bg-white dark:bg-zinc-900 text-transparent ring-1 ring-zinc-950/15 dark:ring-white/[0.21] shadow-[0_1px_2px_rgb(24_24_27/0.05)] "
)
