from __future__ import annotations

from typing import Callable, Optional

from spidder import (
    merge_classes,
    component,
    focus,
    state,
    unique_id,
    button,
    div,
    input,
    li,
    ol,
    option,
    p,
    path,
    section,
    select,
    source,
    span,
    svg,
    track,
    video,
)

# The player's own glyphs, drawn on a 24×24 grid: filled, or a 2px line.
_VIDEO_PLAY = "M8 5.5v13l10.5-6.5z"
_VIDEO_PAUSE = "M7 5h3v14H7zM14 5h3v14h-3z"
_VIDEO_BACK = "M3 12a9 9 0 1 0 2.6-6.4L3 8M3 3v5h5"
_VIDEO_FORWARD = "M21 12a9 9 0 1 1-2.6-6.4L21 8M21 3v5h-5"
_VIDEO_SPEAKER = "M4 9.5v5h3.5L12 18V6L7.5 9.5z"
_VIDEO_LOUD = "M15.5 9a4 4 0 0 1 0 6M18 6.5a7.5 7.5 0 0 1 0 11"
_VIDEO_SILENT = "M16 9.5l5 5M21 9.5l-5 5"
_VIDEO_LIST = "M4 6h16M4 12h16M4 18h10"
_VIDEO_CLOSE = "M6 6l12 12M18 6L6 18"

_VIDEO_SPEEDS = ["0.5", "0.75", "1", "1.25", "1.5", "2"]
_VIDEO_SKIP = 10.0


def _video_clock(seconds: float) -> str:
    """0:07, 1:05, 1:02:03: a time as players show it."""
    whole = int(seconds)
    hours = whole // 3600
    if hours > 0:
        return f"{hours}:{whole % 3600 // 60:02d}:{whole % 60:02d}"
    return f"{whole // 60}:{whole % 60:02d}"


def _chapter_at(marks: list, seconds: float) -> int:
    """The chapter `seconds` is in: the last one that has started."""
    current = 0
    for index, mark in enumerate(marks):
        if seconds >= mark["start"]:
            current = index
    return current


def _chapter_end(marks: list, index: int, length: float) -> float:
    """Where a chapter ends: where the next starts, or, for the last, the end of the video."""
    if index + 1 < len(marks):
        return marks[index + 1]["start"]
    return max(length, marks[index]["start"] + 1)


def _chapter_played(marks: list, index: int, at: float, length: float) -> float:
    """How much of a chapter has played, from 0 to 100."""
    start = marks[index]["start"]
    share = (at - start) / (_chapter_end(marks, index, length) - start)
    return min(max(share, 0.0), 1.0) * 100


@component
def _VideoGlyph(d: str, solid: bool = True, size: str = "size-5"):
    return svg(
        path(d=d, fill="currentColor")
        if solid
        else path(d=d, fill="none", stroke="currentColor", stroke_width="2", stroke_linecap="round", stroke_linejoin="round"),
        view_box="0 0 24 24",
        className="shrink-0 " + size,
        aria_hidden="true",
    )


@component
def VideoPlayer(
    src: str,
    poster: str = "",
    title: str = "",
    captions: str = "",
    captions_label: str = "English",
    captions_lang: str = "en",
    chapters: list = [],
    on_ended: Optional[Callable[[], None]] = None,
    className: str = "",
):
    """A video with controls of its own, laid over the picture as modern
    players lay them: play and pause, back and forward 10 seconds, mute and
    volume, the time, and speed. They fade while it plays, and come back
    when the pointer or the keyboard is on the player.

    `poster` is shown before it plays. `title` names the video for screen
    readers. `captions` is a WebVTT file, shown from the start and named
    `captions_label` in `captions_lang`.

    `chapters` is a list of `{"start": seconds, "title": "..."}`, in order,
    the first starting at 0. With them, the seek bar is split into one
    segment per chapter, the chapter playing is named beside the time, and
    a Chapters button opens a list over the video that jumps to one; Escape
    closes it. `on_ended` runs when the video reaches the end.

    With the video focused, Space or K plays and pauses, the arrow keys skip
    10 seconds and M mutes. The controls are white, as players' are, since
    the video under them is usually dark."""
    playing, set_playing = state(False)
    at, set_at = state(0.0)
    volume, set_volume = state(1.0)
    muted, set_muted = state(False)
    speed, set_speed = state("1")
    length, set_length = state(0.0)
    problem, set_problem = state("")
    listing, set_listing = state(False)

    ids = unique_id("video")
    # Without chapters, the whole video is one segment.
    marks = chapters if chapters else [{"start": 0.0, "title": ""}]
    now = _chapter_at(marks, at)
    name = title if title else "Video"

    def go_to(seconds: float):
        # Stay between the start and the end.
        set_at(min(max(0.0, seconds), length))

    def key(pressed: str):
        if pressed == " " or pressed == "k":
            set_playing(not playing)
        elif pressed == "ArrowLeft":
            go_to(at - _VIDEO_SKIP)
        elif pressed == "ArrowRight":
            go_to(at + _VIDEO_SKIP)
        elif pressed == "m":
            set_muted(not muted)

    def loudness(level: float):
        # Moving the volume unmutes, as players do.
        set_volume(level / 100)
        set_muted(False)

    def play_chapter(index: int):
        set_at(marks[index]["start"])
        set_playing(True)
        set_listing(False)

    def close_list():
        set_listing(False)
        focus(f"{ids}-chapters")

    def clicked():
        # A click on the video closes the chapters list if it is open; otherwise it plays or pauses.
        if listing:
            set_listing(False)
        else:
            set_playing(not playing)

    def failed(why: str):
        # A start the browser refused before anyone clicked isn't a fault of the file.
        set_problem("" if why.startswith("The browser wouldn't start") else why)

    # The controls size themselves by the player's width, not the screen's: a small player has smaller buttons,
    # and the skip buttons and speed give way first.
    button_look = (
        "size-8 shrink-0 cursor-pointer place-items-center rounded-full text-white/90 transition "
        "hover:bg-white/15 hover:text-white focus-visible:outline-2 focus-visible:outline-white @md:size-9"
    )
    control = "grid " + button_look
    skip = "hidden @xs:grid " + button_look
    return section(
        aria_label=name,
        # Escape closes the chapters list from anywhere in the player, the Chapters button included.
        on_keydown=lambda pressed: close_list() if pressed == "Escape" and listing else None,
        className=merge_classes(
            "@container group/player relative w-full overflow-hidden rounded-2xl bg-black text-white shadow-xl ring-1 ring-zinc-950/10 dark:ring-white/[0.14] "
            "forced-colors:border",
            className,
        ),
        children=[
            video(
                source(src=src),
                track(kind="captions", src=captions, srclang=captions_lang, label=captions_label, default=True)
                if captions
                else None,
                poster=poster if poster else None,
                crossorigin="anonymous" if captions else None,
                preload="metadata",
                playsinline=True,
                tabindex=0,
                aria_label=f"{name}. Space plays and pauses, the arrow keys skip 10 seconds, M mutes.",
                paused=not playing,
                current_time=at,
                volume=volume,
                muted=muted,
                playback_rate=float(speed),
                on_play=lambda: set_playing(True),
                on_pause=lambda: set_playing(False),
                on_timeupdate=set_at,
                on_loadedmetadata=lambda seconds: set_length(seconds or 0.0),
                on_ended=on_ended,
                on_error=failed,
                on_click=clicked,
                on_keydown=key,
                # Captions sit above the controls, in the browsers that let a page move them (not Firefox).
                className="block aspect-video w-full cursor-pointer focus-visible:outline-2 focus-visible:-outline-offset-2 "
                "focus-visible:outline-white [&::-webkit-media-text-track-container]:[transform:translateY(-4rem)] "
                "@md:[&::-webkit-media-text-track-container]:[transform:translateY(-4.5rem)]",
            ),
            # A big play sign while paused. A click on it reaches the video below. On a small player it centres in the
            # space above the controls, so it never covers them.
            div(
                aria_hidden="true",
                className="pointer-events-none absolute inset-x-0 top-0 bottom-14 grid place-items-center @md:bottom-0",
                children=[
                    span(
                        _VideoGlyph(_VIDEO_PLAY, size="size-5 translate-x-0.5 @3xs:size-6 @md:size-8"),
                        className="grid size-12 place-items-center rounded-full bg-white/15 shadow-xl ring-1 ring-white/30 "
                        "backdrop-blur-md transition group-hover/player:scale-105 group-hover/player:bg-white/25 "
                        "motion-reduce:transition-none @3xs:size-14 @md:size-18",
                    )
                ],
            )
            if not playing and not problem and not listing
            else None,
            p(
                problem,
                role="alert",
                className="absolute inset-x-6 top-1/2 -translate-y-1/2 rounded-xl bg-black/75 px-4 py-3 text-center text-sm "
                "backdrop-blur",
            )
            if problem
            else None,
            # The chapters, while Chapters is open: over the whole video on a small player, above the controls on a
            # wider one.
            div(
                id=f"{ids}-list",
                className="absolute inset-2 z-10 overflow-y-auto rounded-xl bg-zinc-900/95 p-1.5 shadow-2xl ring-1 "
                "ring-white/10 backdrop-blur-xl @md:inset-auto @md:right-3 @md:bottom-[4.75rem] "
                "@md:max-h-[calc(100%-5.5rem)] @md:w-64 @md:rounded-2xl @md:bg-zinc-900/90",
                children=[
                    div(
                        className="flex items-center justify-between",
                        children=[
                            p("Chapters", className="px-2.5 text-xs font-medium text-white/60"),
                            # A way out on a touch screen, where there is no Escape key.
                            button(
                                _VideoGlyph(_VIDEO_CLOSE, solid=False, size="size-4"),
                                type="button",
                                aria_label="Close chapters",
                                on_click=close_list,
                                className="grid size-8 cursor-pointer place-items-center rounded-full text-white/70 transition "
                                "hover:bg-white/10 hover:text-white focus-visible:outline-2 focus-visible:outline-white",
                            ),
                        ],
                    ),
                    ol(
                        children=[
                            li(
                                key=f"{index}",
                                children=[
                                    button(
                                        span(_video_clock(mark["start"]), className="w-12 shrink-0 font-mono text-[11px] tabular-nums text-white/60"),
                                        span(
                                            span(mark["title"], className="block truncate text-sm"),
                                            span(
                                                span(
                                                    style=f"width: {_chapter_played(marks, index, at, length)}%",
                                                    className="block h-full bg-white",
                                                ),
                                                className="mt-1.5 block h-0.5 overflow-hidden rounded-full bg-white/15",
                                            ),
                                            className="min-w-0 flex-1",
                                        ),
                                        type="button",
                                        aria_label=f"{mark['title']}, from {_video_clock(mark['start'])}",
                                        aria_current="true" if index == now else None,
                                        on_click=lambda: play_chapter(index),
                                        className="flex w-full cursor-pointer items-center gap-2 rounded-xl px-2.5 py-2 text-left "
                                        "transition focus-visible:outline-2 focus-visible:-outline-offset-2 focus-visible:outline-white "
                                        + ("bg-white/15 text-white" if index == now else "text-white/85 hover:bg-white/10"),
                                    )
                                ],
                            )
                            for index, mark in enumerate(marks)
                        ],
                    ),
                ],
            )
            if listing and chapters
            else None,
            # The controls, over a dark fade. While it plays they fade away, and come back for the pointer or keyboard;
            # on a touch screen, which has no pointer to hover, they stay.
            div(
                className="pointer-events-none absolute inset-x-0 bottom-0 bg-linear-to-t from-black/85 via-black/40 "
                "to-transparent px-2 pt-10 pb-1.5 transition-opacity duration-300 motion-reduce:transition-none "
                "@md:px-4 @md:pt-16 @md:pb-2.5 "
                + (
                    "opacity-0 group-hover/player:opacity-100 group-focus-within/player:opacity-100 pointer-coarse:opacity-100"
                    if playing and not listing
                    else "opacity-100"
                ),
                children=[
                    # The seek bar: a segment per chapter, filled as far as it has played, under an invisible range
                    # input that does the seeking and speaks to screen readers.
                    div(
                        className="group/bar pointer-events-auto relative mx-1 flex h-5 items-center rounded "
                        "has-[input:focus-visible]:outline-2 has-[input:focus-visible]:outline-white",
                        children=[
                            div(
                                aria_hidden="true",
                                className="flex w-full gap-[3px]",
                                children=[
                                    div(
                                        key=f"{index}",
                                        style=f"flex: {_chapter_end(marks, index, length) - mark['start']} 1 0%",
                                        className="h-1 overflow-hidden rounded-full bg-white/25 transition-[height] "
                                        "group-hover/bar:h-1.5 motion-reduce:transition-none",
                                        children=[
                                            div(
                                                style=f"width: {_chapter_played(marks, index, at, length)}%",
                                                className="h-full bg-white",
                                            )
                                        ],
                                    )
                                    for index, mark in enumerate(marks)
                                ],
                            ),
                            span(
                                aria_hidden="true",
                                style=f"left: {at / length * 100 if length > 0 else 0}%",
                                className="absolute size-3.5 -translate-x-1/2 scale-0 rounded-full bg-white shadow transition "
                                "group-hover/bar:scale-100 motion-reduce:transition-none",
                            ),
                            input(
                                type="range",
                                min=0,
                                max=length,
                                step=0.1,
                                value=at,
                                aria_label="Position",
                                aria_valuetext=f"{_video_clock(at)} of {_video_clock(length)}"
                                + (f", {marks[now]['title']}" if chapters else ""),
                                on_input=lambda moved: set_at(float(moved)),
                                className="absolute inset-0 w-full cursor-pointer opacity-0",
                            ),
                        ],
                    ),
                    div(
                        className="pointer-events-auto mt-0.5 flex items-center @md:mt-1 @md:gap-0.5",
                        children=[
                            button(
                                _VideoGlyph(_VIDEO_PAUSE if playing else _VIDEO_PLAY),
                                type="button",
                                aria_label="Pause" if playing else "Play",
                                on_click=lambda: set_playing(not playing),
                                className=control,
                            ),
                            button(
                                _VideoGlyph(_VIDEO_BACK, solid=False),
                                type="button",
                                aria_label="Back 10 seconds",
                                on_click=lambda: go_to(at - _VIDEO_SKIP),
                                className=skip,
                            ),
                            button(
                                _VideoGlyph(_VIDEO_FORWARD, solid=False),
                                type="button",
                                aria_label="Forward 10 seconds",
                                on_click=lambda: go_to(at + _VIDEO_SKIP),
                                className=skip,
                            ),
                            button(
                                svg(
                                    path(d=_VIDEO_SPEAKER, fill="currentColor"),
                                    path(
                                        d=_VIDEO_SILENT if muted else _VIDEO_LOUD,
                                        fill="none",
                                        stroke="currentColor",
                                        stroke_width="2",
                                        stroke_linecap="round",
                                    ),
                                    view_box="0 0 24 24",
                                    className="size-5",
                                    aria_hidden="true",
                                ),
                                type="button",
                                aria_label="Mute",
                                aria_pressed="true" if muted else "false",
                                on_click=lambda: set_muted(not muted),
                                className=control,
                            ),
                            input(
                                type="range",
                                min=0,
                                max=100,
                                step=5,
                                value=0 if muted else volume * 100,
                                aria_label="Volume",
                                aria_valuetext="Muted" if muted else f"{volume * 100:.0f}%",
                                on_input=lambda level: loudness(float(level)),
                                className="hidden w-20 cursor-pointer accent-white @md:block",
                            ),
                            p(
                                className="ml-1 flex min-w-0 flex-1 items-baseline gap-2 text-sm @md:ml-2",
                                children=[
                                    span(
                                        f"{_video_clock(at)} / {_video_clock(length)}",
                                        className="shrink-0 font-mono text-xs tabular-nums text-white/90",
                                    ),
                                    span(marks[now]["title"], className="hidden truncate text-white/70 @lg:inline")
                                    if chapters
                                    else None,
                                ],
                            ),
                            button(
                                _VideoGlyph(_VIDEO_LIST, solid=False, size="size-4"),
                                span("Chapters", className="hidden @md:inline"),
                                type="button",
                                id=f"{ids}-chapters",
                                aria_label="Chapters",
                                aria_expanded="true" if listing else "false",
                                aria_controls=f"{ids}-list" if listing else None,
                                on_click=lambda: set_listing(not listing),
                                className="flex shrink-0 cursor-pointer items-center gap-1.5 rounded-full px-2 py-1.5 text-xs font-medium "
                                "transition focus-visible:outline-2 focus-visible:outline-white @md:px-3 "
                                + ("bg-white/25" if listing else "bg-white/10 hover:bg-white/20"),
                            )
                            if chapters
                            else None,
                            select(
                                [option(f"{s}×", value=s, className="bg-zinc-900") for s in _VIDEO_SPEEDS],
                                value=speed,
                                aria_label="Speed",
                                on_change=set_speed,
                                className="ml-1 hidden shrink-0 cursor-pointer appearance-none rounded-full bg-white/10 px-2.5 py-1.5 "
                                "text-xs font-medium tabular-nums text-white transition [text-align-last:center] hover:bg-white/20 "
                                "focus-visible:outline-2 focus-visible:outline-white @3xs:block @md:ml-1.5 @md:px-3",
                            ),
                        ],
                    ),
                ],
            ),
        ],
    )
