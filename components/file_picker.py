from __future__ import annotations

from typing import Callable, Optional

from spidder import merge_classes, component, state, preview, div, input, span, button, img, ul, li, svg, path

from .icon import ICONS, Icon
from .progress import Progress
from .styles import ACCENT_RING, SURFACE


# --- What a picked file is -------------------------------------------------
# A picked file is a dict of "name", "size" (bytes) and "type", as a file
# input's on_change and an element's on_drop give it.


def file_size_label(size):
    """`2_000_000` → "2 MB": the size a person reads, in B, KB, MB or GB.
    Counted in thousands, as macOS does, so a limit of 5_000_000 reads "5 MB"."""
    kb = size / 1000
    mb = kb / 1000
    return (
        f"{size} B" if size < 1000
        else f"{kb:.0f} KB" if kb < 999.5
        else (f"{mb:.0f} MB" if mb >= 10 or mb == int(mb) else f"{mb:.1f} MB") if mb < 999.5
        else f"{mb / 1000:.1f} GB"
    )


def file_extension(file):
    """`report.pdf` → "PDF", at most four letters, for a file with no picture."""
    parts = file["name"].split(".")
    return parts[-1].upper()[:4] if len(parts) > 1 and parts[-1] else "FILE"


def file_is_image(file):
    return file["type"].startswith("image/")


def file_problem(file, accept, max_size):
    """Why `file` can't be taken, or "" if it can. `accept` is as for an
    input: ".pdf,image/*". A dropped file skips the browser's own `accept`
    filter, so it is checked here."""
    name = file["name"].lower()
    kind = file["type"].lower()
    wanted = [entry.strip().lower() for entry in accept.split(",") if entry.strip()]
    matches = [
        entry
        for entry in wanted
        if (name.endswith(entry) if entry.startswith(".") else kind.startswith(entry[:-1]) if entry.endswith("/*") else kind == entry)
    ]
    return (
        "it isn't an accepted type" if wanted and not matches
        else f"it's larger than {file_size_label(max_size)}" if max_size and file["size"] > max_size
        else ""
    )


def file_turned_away(chosen, accept, max_size):
    """What to tell the person when the one file in `chosen` can't be
    taken, or "" when it can (or nothing was chosen)."""
    problem = file_problem(chosen[0], accept, max_size) if chosen else ""
    return f"{chosen[0]['name']} can't be used: {problem}." if problem else ""


def files_fresh(files, chosen, accept, max_size):
    """The files in `chosen` that can be taken: of an accepted type and size,
    and not in `files` already (the same name and size)."""
    return [
        f
        for f in chosen
        if not file_problem(f, accept, max_size)
        and not [g for g in files if g["name"] == f["name"] and g["size"] == f["size"]]
    ]


def files_added(files, chosen, accept, max_size, max_files):
    """`files` with the fresh ones in `chosen` added, up to `max_files`."""
    fresh = files_fresh(files, chosen, accept, max_size)
    room = max(max_files - len(files), 0) if max_files else len(fresh)
    # list() on both: `files` is a parameter, so the compiler can't tell
    # it's a list, and `+` on two values it can't tell apart is JavaScript's.
    return list(files) + list(fresh[:room])


def files_skipped(files, chosen, accept, max_size, max_files):
    """What to tell the person about files in `chosen` that weren't added,
    or "" if every one was (or was already there)."""
    wrong = [f for f in chosen if file_problem(f, accept, max_size)]
    taken = len(files_added(files, chosen, accept, max_size, max_files)) - len(files)
    fresh = files_fresh(files, chosen, accept, max_size)
    first = f"{wrong[0]['name']} wasn't added: {file_problem(wrong[0], accept, max_size)}." if wrong else ""
    many = f"{len(wrong)} files weren't added. {wrong[0]['name']}: {file_problem(wrong[0], accept, max_size)}." if wrong else ""
    full = f"You can add up to {max_files} files." if taken < len(fresh) else ""
    return (many if len(wrong) > 1 else first) + (" " if wrong and full else "") + full


def files_total_label(files):
    count = len(files)
    total = sum([f["size"] for f in files])
    return f"{count} file{'' if count == 1 else 's'} · {file_size_label(total)}"


# --- Pieces both pickers share --------------------------------------------


@component
def FileThumbnail(file: dict, size: str = "md", className: str = ""):
    """A picked file's picture: the image itself, through `preview()`, or a
    page with its extension on it ("PDF"). `file` is a dict of "name",
    "size" and "type", as a file input or `on_drop` gives it. `size` is "md"
    (a 44px square, for a row) or "fill" (the whole of its box, for a tile).
    The pickers use it; it shows a picked file anywhere else too."""
    # Always one element, the box, so it can be a list row of its own.
    return div(
        className=merge_classes(
            ("size-full" if size == "fill" else "size-11 rounded-lg")
            + " relative flex shrink-0 items-center justify-center overflow-hidden "
            # A hairline drawn over the picture, so a white image keeps its edge.
            "after:pointer-events-none after:absolute after:inset-0 after:rounded-[inherit] after:ring-1 after:ring-inset "
            + (
                "bg-zinc-100 dark:bg-zinc-800 after:ring-zinc-950/5 dark:after:ring-white/10"
                if file_is_image(file)
                else "bg-accent-soft text-accent-ink after:ring-accent/10"
            ),
            className,
        ),
        children=[
            img(src=preview(file), alt="", className="size-full object-cover")
            if file_is_image(file)
            else _FileIcon("file", "size-7 stroke-[1.5]" if size == "fill" else "size-5 stroke-[1.5]"),
            None
            if file_is_image(file)
            else span(
                file_extension(file),
                className="absolute rounded-[4px] bg-accent px-1 font-semibold tracking-wide text-accent-contrast "
                "shadow-sm shadow-accent/30 "
                + ("bottom-[calc(50%-1.6rem)] text-[10px] leading-4" if size == "fill" else "bottom-1 text-[8px] leading-3"),
            ),
        ],
    )


@component
def _FileDropArea(
    action: str,
    rest: str,
    hint: str,
    over: bool,
    compact: bool,
    invalid: bool,
    disabled: bool,
    children=None,
    className: str = "",
):
    """The dashed area of a picker, drawn for the moment: idle, a drag over
    it (`over`), in error (`invalid`) or `disabled`. It reads `action`, in
    the accent, then `rest`. `children` is its file input. Used by
    FilePicker and MultiFilePicker."""
    return div(
        className=merge_classes(
            "relative flex flex-col items-center justify-center gap-3 rounded-2xl border border-dashed text-center "
            "transition duration-200 ease-out motion-reduce:transition-none "
            + ("px-5 py-5 sm:flex-row sm:gap-4 sm:text-left " if compact else "px-6 py-9 ")
            + (
                "cursor-not-allowed border-zinc-950/10 dark:border-white/[0.14] bg-zinc-50 dark:bg-zinc-800/50 opacity-60"
                if disabled
                else "border-accent bg-accent-soft shadow-[0_0_0_4px] shadow-accent/10"
                if over
                else "border-red-300 dark:border-red-500/50 bg-red-50/40 dark:bg-red-500/5 hover:border-red-400"
                if invalid
                else "border-zinc-950/15 dark:border-white/[0.21] bg-zinc-50/60 dark:bg-zinc-800/30 hover:border-accent/50 hover:bg-accent-soft/60"
            ),
            className,
        ),
        children=[
            span(
                className="pointer-events-none relative flex shrink-0 items-center justify-center rounded-full "
                "transition duration-300 ease-[cubic-bezier(.34,1.56,.64,1)] motion-reduce:transition-none "
                + ("size-10 " if compact else "size-12 ")
                + (
                    "-translate-y-1 scale-110 bg-accent text-accent-contrast shadow-lg shadow-accent/30"
                    if over
                    else "bg-white dark:bg-zinc-900 text-accent-ink shadow-[0_1px_2px_rgb(24_24_27/0.06)] ring-1 ring-zinc-950/[0.07] dark:ring-white/10 "
                    + ("" if disabled else "group-hover/drop:-translate-y-0.5")
                ),
                children=[Icon("upload", size="lg")],
            ),
            span(
                className="pointer-events-none flex flex-col gap-1",
                children=[
                    span(
                        className="text-sm text-zinc-600 dark:text-zinc-400",
                        children=[
                            span("Drop to add", className="font-semibold text-accent-ink") if over else span(
                                children=[
                                    span(action, className="font-semibold text-accent-ink") if action else None,
                                    (" " + rest) if action else rest,
                                ]
                            ),
                        ],
                    ),
                    span(hint, className="text-xs text-zinc-500 dark:text-zinc-400") if hint else None,
                ],
            ),
            children,
        ],
    )


@component
def _FileIcon(name: str, classes: str):
    """An `Icon` drawn with classes of the pickers' own, which replace its
    size. Given as plain classes, not a className, so an app with a picker
    doesn't ship class merging for them."""
    return svg(
        view_box="0 0 24 24",
        fill="none",
        stroke="currentColor",
        stroke_width="2",
        stroke_linecap="round",
        stroke_linejoin="round",
        aria_hidden="true",
        className="shrink-0 " + classes,
        children=[path(d=ICONS.get(name, ""))],
    )


@component
def _FileMessage(text: str, className: str = ""):
    """The line under a picker that says what went wrong."""
    return span(
        role="alert",
        className=merge_classes("flex items-start gap-1.5 text-xs font-medium text-red-600 dark:text-red-400", className),
        children=[_FileIcon("error", "size-3.5 mt-px"), span(text)],
    )


# --- One file --------------------------------------------------------------


@component
def FilePicker(
    file: Optional[dict],
    on_change: Callable[[Optional[dict]], None],
    label: str = "",
    accept: str = "",
    hint: str = "",
    max_size: int = 0,
    uploading: bool = False,
    progress: float = 0,
    error: str = "",
    disabled: bool = False,
    className: str = "",
):
    """Pick one file, by clicking or by dropping it on the picker. Once
    picked, the file shows as a card with its picture (an image's own, or
    its extension), name and size, and buttons to replace or remove it.

    `file` is the picked file, or None: a dict of "name", "size" and "type",
    as spidder gives it. `on_change` receives the new one, or None when it
    is removed. Send it with `post`: `upload({"photo": file})`.

    `accept` limits the types, as for an input (".pdf", "image/*",
    ".png,.jpg"), and `max_size` the size in bytes (5_000_000 is 5 MB; 0,
    no limit). A file
    that breaks either is turned away with a message, dropped or picked.
    `hint` is the line under the prompt ("PNG or JPG, up to 5 MB").

    `uploading` and `progress` (0 to 100) show an upload under the card and
    lock it while it runs: pass `post`'s second and fifth names. `error`
    shows the picker in red with the message under it. `disabled` locks it."""
    over, set_over = state(False)
    turned_away, set_turned_away = state("")
    locked = disabled or uploading
    message = error or turned_away
    # A new file input for each pick, so picking the file just removed fires
    # again: a browser fires nothing when the same file is chosen twice.
    picks, set_picks = state(0)

    return div(
        className=merge_classes("flex w-full min-w-0 flex-col gap-2", className),
        children=[
            span(label, className="text-sm font-medium text-zinc-800 dark:text-zinc-200") if label else None,
            label(
                className="group/drop block rounded-2xl has-[:focus-visible]:outline-3 has-[:focus-visible]:outline-offset-2 "
                "has-[:focus-visible]:outline-accent/50 " + ("" if locked else "cursor-pointer"),
                on_dragenter=lambda: set_over(not locked),
                on_dragleave=lambda: set_over(False),
                on_drop=lambda dropped: (
                    set_over(False),
                    set_turned_away(file_turned_away(dropped, accept, max_size)),
                    on_change(dropped[0])
                    if dropped and not locked and not file_problem(dropped[0], accept, max_size)
                    else None,
                ),
                children=[
                    _FileDropArea(
                        "Choose a file",
                        "or drag it here",
                        hint,
                        over=over,
                        compact=False,
                        invalid=bool(message),
                        disabled=locked,
                        children=[
                            input(
                                type="file",
                                key=str(n),
                                accept=accept,
                                disabled=locked,
                                aria_label=label if label else "Choose a file",
                                aria_invalid="true" if message else None,
                                className="sr-only",
                                on_change=lambda chosen: (
                                    set_picks(picks + 1),
                                    set_turned_away(file_turned_away(chosen, accept, max_size)),
                                    on_change(chosen[0])
                                    if chosen and not file_problem(chosen[0], accept, max_size)
                                    else None,
                                ),
                            )
                            for n in [picks]
                        ],
                    ),
                ],
            )
            if not file
            else div(
                className=SURFACE
                + " group/card flex items-center gap-3 rounded-2xl p-2.5 pr-3 transition duration-300 ease-out "
                "starting:translate-y-1 starting:opacity-0 motion-reduce:transition-none "
                + ("ring-accent! shadow-[0_0_0_4px] shadow-accent/10!" if over else ""),
                on_dragenter=lambda: set_over(not locked),
                on_dragleave=lambda: set_over(False),
                on_drop=lambda dropped: (
                    set_over(False),
                    set_turned_away(file_turned_away(dropped, accept, max_size)),
                    on_change(dropped[0])
                    if dropped and not locked and not file_problem(dropped[0], accept, max_size)
                    else None,
                ),
                children=[
                    FileThumbnail(file),
                    div(
                        className="flex min-w-0 flex-1 flex-col gap-0.5 contain-inline-size",
                        children=[
                            span(file["name"], title=file["name"], className="truncate text-sm font-medium text-zinc-900 dark:text-zinc-100"),
                            span(
                                className="flex flex-col gap-1.5 pt-0.5",
                                children=[
                                    span(f"Uploading… {round(min(max(progress, 0), 100))}%", className="text-xs tabular-nums text-zinc-500 dark:text-zinc-400"),
                                    # The thin bar is set from a wrapper: a className on Progress
                                    # would ship class merging to every app with a picker.
                                    span(className="block [&_[role=progressbar]]:h-1", children=[Progress(progress)]),
                                ],
                            )
                            if uploading
                            else span(
                                className="flex items-center gap-1.5 text-xs text-zinc-500 dark:text-zinc-400",
                                children=[
                                    span(file_size_label(file["size"]), className="tabular-nums"),
                                    span("·", aria_hidden="true"),
                                    span(file_extension(file) if file_extension(file) != "FILE" else "File"),
                                ],
                            ),
                        ],
                    ),
                    label(
                        className="relative inline-flex h-8 shrink-0 items-center rounded-lg px-2.5 text-xs font-medium "
                        "text-zinc-700 dark:text-zinc-300 ring-1 ring-zinc-950/10 dark:ring-white/[0.14] transition duration-150 has-[:focus-visible]:outline-3 "
                        "has-[:focus-visible]:outline-offset-2 has-[:focus-visible]:outline-accent/50 "
                        + ("pointer-events-none opacity-40" if locked else "cursor-pointer hover:bg-zinc-50 dark:hover:bg-zinc-800/50 hover:text-zinc-950 dark:hover:text-zinc-50"),
                        children=[
                            "Replace",
                            input(
                                type="file",
                                accept=accept,
                                disabled=locked,
                                aria_label=f"Replace {file['name']}",
                                className="sr-only",
                                on_change=lambda chosen: (
                                    set_turned_away(file_turned_away(chosen, accept, max_size)),
                                    on_change(chosen[0])
                                    if chosen and not file_problem(chosen[0], accept, max_size)
                                    else None,
                                ),
                            ),
                        ],
                    ),
                    button(
                        type="button",
                        aria_label=f"Remove {file['name']}",
                        disabled=locked,
                        on_click=lambda: (set_turned_away(""), on_change(None)),
                        className="flex size-8 shrink-0 items-center justify-center rounded-lg text-zinc-500 dark:text-zinc-400 transition "
                        "duration-150 hover:bg-red-50 dark:hover:bg-red-500/10 hover:text-red-600 dark:hover:text-red-400 disabled:pointer-events-none disabled:opacity-40 "
                        + ACCENT_RING,
                        children=[Icon("x")],
                    ),
                ],
            ),
            _FileMessage(message) if message else None,
        ],
    )


# --- Several files ---------------------------------------------------------


@component
def MultiFilePicker(
    files: list,
    on_change: Callable[[list], None],
    label: str = "",
    accept: str = "",
    hint: str = "",
    max_size: int = 0,
    max_files: int = 0,
    view: str = "list",
    uploading: bool = False,
    progress: float = 0,
    error: str = "",
    disabled: bool = False,
    className: str = "",
):
    """Pick several files, by clicking or by dropping them on the picker, a
    few at a time. Each shows with its picture (an image's own, or its
    extension), name and size, and a button to remove it; a header counts
    them and clears them all.

    `files` is the list picked so far, each a dict of "name", "size" and
    "type", and `on_change` receives the new list. A file already in the
    list (the same name and size) isn't added twice. Send them with `post`:
    `upload({"photos": files})`.

    `accept` limits the types, as for an input (".pdf", "image/*"),
    `max_size` each file's size in bytes (5_000_000 is 5 MB), and
    `max_files` how many there can be (0, no limit). Files that break a limit are left out, and a
    message says which and why. `hint` is the line under the prompt.

    `view` is "list" (rows) or "grid" (tiles, for photos). `uploading` and
    `progress` (0 to 100) show an upload under the files and lock them while
    it runs: pass `post`'s second and fifth names. `error` shows the picker
    in red with the message under it. `disabled` locks it."""
    over, set_over = state(False)
    turned_away, set_turned_away = state("")
    picks, set_picks = state(0)
    locked = disabled or uploading
    full = bool(max_files) and len(files) >= max_files
    message = error or turned_away

    return div(
        className=merge_classes("flex w-full min-w-0 flex-col gap-3", className),
        children=[
            div(
                className="flex min-h-5 items-end justify-between gap-3",
                children=[
                    span(label, className="text-sm font-medium text-zinc-800 dark:text-zinc-200"),
                    span(
                        className="flex items-center gap-3 text-xs text-zinc-500 dark:text-zinc-400",
                        children=[
                            span(
                                files_total_label(files) + (f" of {max_files}" if max_files else ""),
                                className="tabular-nums",
                            ),
                            button(
                                "Clear all",
                                type="button",
                                disabled=locked,
                                on_click=lambda: (set_turned_away(""), on_change([])),
                                className="rounded font-medium text-zinc-600 dark:text-zinc-400 underline-offset-2 transition "
                                "hover:text-red-600 dark:hover:text-red-400 hover:underline disabled:pointer-events-none disabled:opacity-40 "
                                + ACCENT_RING,
                            ),
                        ],
                    )
                    if files
                    else None,
                ],
            )
            if label or files
            else None,
            label(
                className="group/drop block rounded-2xl has-[:focus-visible]:outline-3 has-[:focus-visible]:outline-offset-2 "
                "has-[:focus-visible]:outline-accent/50 " + ("" if locked or full else "cursor-pointer"),
                on_dragenter=lambda: set_over(not locked and not full),
                on_dragleave=lambda: set_over(False),
                on_drop=lambda dropped: (
                    set_over(False),
                    (
                        set_turned_away(files_skipped(files, dropped, accept, max_size, max_files)),
                        on_change(files_added(files, dropped, accept, max_size, max_files)),
                    )
                    if not locked
                    else None,
                ),
                children=[
                    _FileDropArea(
                        "" if full else "Choose files",
                        f"All {max_files} files added" if full else "or drag them here",
                        "Remove one to add another." if full else hint,
                        over=over,
                        compact=bool(files),
                        invalid=bool(message),
                        disabled=locked or full,
                        children=[
                            input(
                                type="file",
                                key=str(n),
                                multiple=True,
                                accept=accept,
                                disabled=locked or full,
                                aria_label=label if label else "Choose files",
                                aria_invalid="true" if message else None,
                                className="sr-only",
                                on_change=lambda chosen: (
                                    set_picks(picks + 1),
                                    set_turned_away(files_skipped(files, chosen, accept, max_size, max_files)),
                                    on_change(files_added(files, chosen, accept, max_size, max_files)),
                                ),
                            )
                            for n in [picks]
                        ],
                    ),
                ],
            ),
            _FileMessage(message) if message else None,
            ul(
                aria_label="Files picked",
                className="grid grid-cols-3 gap-2 sm:grid-cols-4" if view == "grid" else "flex flex-col gap-2",
                children=[
                    li(
                        key=f"{f['name']}:{f['size']}",
                        className=(
                            "group/tile relative aspect-square overflow-hidden rounded-xl ring-1 ring-zinc-950/[0.07] dark:ring-white/10 "
                            "transition duration-300 ease-out starting:scale-95 starting:opacity-0 motion-reduce:transition-none"
                            if view == "grid"
                            else SURFACE
                            + " flex items-center gap-3 rounded-xl p-2 pr-2.5 transition duration-300 ease-out "
                            "starting:-translate-y-1 starting:opacity-0 motion-reduce:transition-none"
                        ),
                        children=[
                            FileThumbnail(f, size="fill") if view == "grid" else FileThumbnail(f),
                            span(
                                className="pointer-events-none absolute inset-x-0 bottom-0 bg-linear-to-t from-zinc-950/70 "
                                "to-transparent px-2 pt-6 pb-1.5 text-left",
                                children=[
                                    span(f["name"], className="block truncate text-[11px] font-medium text-white"),
                                    span(file_size_label(f["size"]), className="block text-[10px] tabular-nums text-white/70"),
                                ],
                            )
                            if view == "grid"
                            else span(
                                className="flex min-w-0 flex-1 flex-col gap-0.5 contain-inline-size",
                                children=[
                                    span(f["name"], title=f["name"], className="truncate text-sm font-medium text-zinc-900 dark:text-zinc-100"),
                                    span(
                                        f"{file_size_label(f['size'])} · {file_extension(f) if file_extension(f) != 'FILE' else 'File'}",
                                        className="text-xs tabular-nums text-zinc-500 dark:text-zinc-400",
                                    ),
                                ],
                            ),
                            button(
                                type="button",
                                aria_label=f"Remove {f['name']}",
                                disabled=locked,
                                on_click=lambda: (
                                    set_turned_away(""),
                                    on_change([g for g in files if not (g["name"] == f["name"] and g["size"] == f["size"])]),
                                ),
                                className=(
                                    "absolute top-1.5 right-1.5 flex size-7 items-center justify-center rounded-full "
                                    "bg-zinc-950/55 dark:bg-black/75 text-white backdrop-blur-sm transition duration-150 hover:bg-red-600 "
                                    "sm:opacity-0 sm:group-hover/tile:opacity-100 focus-visible:opacity-100 disabled:invisible "
                                    if view == "grid"
                                    else "flex size-8 shrink-0 items-center justify-center rounded-lg text-zinc-500 dark:text-zinc-400 "
                                    "transition duration-150 hover:bg-red-50 dark:hover:bg-red-500/10 hover:text-red-600 dark:hover:text-red-400 disabled:pointer-events-none "
                                    "disabled:opacity-40 "
                                )
                                + ACCENT_RING,
                                children=[Icon("x", size="sm")],
                            ),
                        ],
                    )
                    for f in files
                ],
            )
            if files
            else None,
            Progress(progress, label=f"Uploading {len(files)} file{'' if len(files) == 1 else 's'}")
            if uploading
            else None,
        ],
    )
