from __future__ import annotations

from typing import Callable, Optional

from spidder import merge_classes, component, audio, button, div, input, p, span, state

from .icon import Icon
from .slider import _THUMB
from .styles import ACCENT_RING, SURFACE


def _media_clock(seconds: float) -> str:
    """0:07, 1:05: minutes and seconds, as players show a time."""
    whole = int(seconds)
    return f"{whole // 60}:{whole % 60:02d}"


@component
def AudioPlayer(
    src: str,
    title: str = "",
    subtitle: str = "",
    autoplay: bool = False,
    on_ended: Optional[Callable[[], None]] = None,
    className: str = "",
):
    """A compact player for one sound: a play button in the accent, the
    title and subtitle, a seek bar with the time, and mute.

    `autoplay` starts it as soon as it appears. Browsers usually allow that
    only once the person has clicked, tapped or pressed a key on the page,
    as for the next track of a playlist; otherwise it waits for Play.
    `on_ended` runs when it reaches the end.

    The player keeps its place when `src` changes. To start a new track
    fresh, give it a `key`, as a playlist does::

        AudioPlayer(track["src"], title=track["title"], key=track["id"], autoplay=True, on_ended=next_track)

    The seek bar is a range input, named by the title, so the arrow keys
    move through the sound and screen readers hear "0:12 of 1:05"."""
    playing, set_playing = state(autoplay)
    at, set_at = state(0.0)
    length, set_length = state(0.0)
    muted, set_muted = state(False)
    problem, set_problem = state("")

    def failed(why: str):
        # A start the browser refused before anyone clicked isn't a fault of the file: the player just waits
        # for Play.
        set_problem("" if why.startswith("The browser wouldn't start") else why)

    part = min(at / length, 1.0) * 100 if length > 0 else 0
    return div(
        className=merge_classes(SURFACE + " flex w-full max-w-md items-center gap-4 rounded-2xl p-4", className),
        children=[
            # Never seen: the controls beside it drive it.
            audio(
                src=src,
                preload="metadata",
                paused=not playing,
                current_time=at,
                muted=muted,
                on_play=lambda: set_playing(True),
                on_pause=lambda: set_playing(False),
                on_timeupdate=set_at,
                on_loadedmetadata=lambda seconds: set_length(seconds or 0.0),
                # At the end a browser also pauses it, which on_pause hears.
                on_ended=on_ended,
                on_error=failed,
            ),
            button(
                Icon("pause" if playing else "play", size="lg", className="fill-current"),
                type="button",
                aria_label=("Pause " if playing else "Play ") + (title if title else "audio"),
                on_click=lambda: set_playing(not playing),
                className="grid size-11 shrink-0 cursor-pointer place-items-center rounded-full bg-accent text-accent-contrast "
                "shadow-md shadow-accent/25 transition hover:brightness-110 active:scale-95 motion-reduce:transition-none "
                + ACCENT_RING,
            ),
            div(
                className="flex min-w-0 flex-1 flex-col gap-1.5",
                children=[
                    div(
                        className="flex min-w-0 items-baseline gap-2",
                        children=[
                            span(title, className="truncate text-sm font-medium text-zinc-900 dark:text-zinc-100") if title else None,
                            span(subtitle, className="truncate text-xs text-zinc-500 dark:text-zinc-400") if subtitle else None,
                        ],
                    )
                    if title or subtitle
                    else None,
                    div(
                        className="relative flex h-[18px] items-center",
                        children=[
                            div(
                                className="absolute inset-x-0 h-1.5 overflow-hidden rounded-full bg-zinc-950/[0.08] dark:bg-white/10 "
                                "forced-colors:border forced-colors:border-[color:CanvasText]",
                                children=[
                                    div(
                                        style=f"width: calc({part}% + {9 - part * 18 / 100}px)",
                                        className="h-full rounded-full bg-accent forced-colors:forced-color-adjust-none "
                                        "forced-colors:bg-[color:CanvasText]",
                                    )
                                ],
                            ),
                            input(
                                type="range",
                                min=0,
                                max=length,
                                step=0.1,
                                value=at,
                                disabled=length <= 0,
                                aria_label=title if title else "Position",
                                aria_valuetext=f"{_media_clock(at)} of {_media_clock(length)}",
                                on_input=lambda moved: set_at(float(moved)),
                                className="relative m-0 h-[18px] w-full cursor-pointer appearance-none bg-transparent "
                                "focus:outline-none disabled:cursor-default "
                                "[&::-webkit-slider-runnable-track]:h-full [&::-moz-range-track]:h-full "
                                "[&::-moz-range-track]:bg-transparent "
                                + _THUMB
                                # _THUMB ends with a space; this one starts with one too, so the compiler can see
                                # that no class name is split at the joint.
                                + " [&::-webkit-slider-thumb]:size-[14px] [&::-moz-range-thumb]:size-[14px] "
                                "[&::-moz-range-thumb]:border-0 "
                                "[&::-webkit-slider-thumb]:shadow-[0_0_0_1px_rgb(24_24_27/0.12),0_1px_3px_rgb(24_24_27/0.2)] "
                                "[&::-moz-range-thumb]:shadow-[0_0_0_1px_rgb(24_24_27/0.12),0_1px_3px_rgb(24_24_27/0.2)] "
                                "hover:[&::-webkit-slider-thumb]:scale-110 hover:[&::-moz-range-thumb]:scale-110",
                            ),
                        ],
                    ),
                    div(
                        aria_hidden="true",
                        className="flex justify-between font-mono text-[11px] tabular-nums text-zinc-500 dark:text-zinc-400",
                        children=[span(_media_clock(at)), span(_media_clock(length) if length > 0 else "–:––")],
                    ),
                    p(problem, role="alert", className="text-xs text-red-700 dark:text-red-300") if problem else None,
                ],
            ),
            button(
                Icon("volume-off" if muted else "volume"),
                type="button",
                aria_label="Mute",
                aria_pressed="true" if muted else "false",
                on_click=lambda: set_muted(not muted),
                className="grid size-9 shrink-0 cursor-pointer place-items-center rounded-full text-zinc-500 dark:text-zinc-400 transition "
                "hover:bg-zinc-950/[0.05] dark:hover:bg-white/[0.06] hover:text-zinc-900 dark:hover:text-zinc-100 " + ACCENT_RING,
            ),
        ],
    )
