from __future__ import annotations

from spidder import merge_classes, component, div, figcaption, figure, img, span, state

from .icon import Icon


@component
def _ImageBox(
    src: str,
    alt: str,
    width: int,
    height: int,
    srcset: str,
    sizes: str,
    ratio: str,
    fit: str,
    lazy: bool,
    fallback: str,
    className: str,
):
    # The box and the image in it, with what it knows about loading: Image's
    # own element when it has no caption, the figure's first child when it has.
    loaded, set_loaded = state(False)
    failed, set_failed = state(False)
    waiting = not loaded and not failed
    # The shape, written out in full so Tailwind finds each class.
    shape = (
        "aspect-square"
        if ratio == "square"
        else "aspect-video"
        if ratio == "video"
        else "aspect-[3/2]"
        if ratio == "photo"
        else "aspect-[3/4]"
        if ratio == "portrait"
        else ""
    )
    measured = shape == "" and width > 0 and height > 0
    sized = shape != "" or measured
    return div(
        style=f"aspect-ratio: {width} / {height}" if measured else None,
        className=merge_classes("relative overflow-hidden rounded-xl bg-zinc-100 dark:bg-zinc-800 forced-colors:border " + shape, className),
        children=[
            span(
                aria_hidden="true",
                className="absolute inset-0 bg-[linear-gradient(90deg,var(--color-zinc-100)_0%,var(--color-zinc-200)_50%,"
                "var(--color-zinc-100)_100%)] dark:bg-[linear-gradient(90deg,var(--color-zinc-800)_0%,var(--color-zinc-700)_50%,"
                "var(--color-zinc-800)_100%)] bg-size-[200%_100%] animate-spidder-shimmer motion-reduce:animate-none",
            )
            if waiting
            else None,
            span(
                aria_hidden="true",
                className="absolute inset-0 flex flex-col items-center justify-center gap-2 p-3 text-center text-sm text-zinc-600 dark:text-zinc-400",
                children=[Icon("image", className="text-zinc-400 dark:text-zinc-500"), span(fallback)],
            )
            if failed
            else None,
            img(
                src=src,
                alt=alt,
                width=width if width > 0 else None,
                height=height if height > 0 else None,
                srcset=srcset if srcset else None,
                sizes=sizes if sizes else None,
                loading="lazy" if lazy else None,
                decoding="async" if lazy else None,
                on_load=lambda: set_loaded(True),
                on_error=lambda: set_failed(True),
                className="relative block transition-opacity duration-300 motion-reduce:transition-none "
                + ("size-full " if sized else "h-auto max-w-full ")
                + ("object-contain " if fit == "contain" else "object-cover ")
                + ("opacity-100" if loaded else "opacity-0")
                # Until it loads, an unsized image has no height: the placeholder and the fallback need some.
                + (" min-h-24 w-full" if not loaded and not sized else ""),
            ),
        ],
    )


@component
def Image(
    src: str,
    alt: str,
    width: int = 0,
    height: int = 0,
    srcset: str = "",
    sizes: str = "",
    ratio: str = "",
    fit: str = "cover",
    lazy: bool = True,
    caption: str = "",
    fallback: str = "Image unavailable",
    className: str = "",
):
    """An image with a shimmering placeholder while it loads, a fade in once
    it has, and a quiet fallback if it can't be loaded.

    `alt` describes the image for people who can't see it; pass "" for an
    image that is only decoration. `ratio` gives the box its shape before the
    image arrives: "square", "video" (16:9), "photo" (3:2) or "portrait"
    (3:4). Without it, `width` and `height` give the shape, and without them
    the box takes the image's own size once loaded.

    `fit` is "cover" (fill the box, cropping the edges) or "contain" (show it
    all). `srcset` and `sizes` let the browser pick a file for the space, and
    `lazy` waits until the image is about to scroll into view. `caption`
    wraps it in a figure with the caption below. `fallback` is shown, with an
    image icon, when the file can't be loaded; screen readers still read
    `alt`. `className` goes on the box, or on the figure with a caption.

    The placeholder starts again only for a new Image: give it a `key` that
    changes with `src` to show it for each new picture."""
    return (
        figure(
            className=merge_classes("flex flex-col gap-2", className),
            children=[
                _ImageBox(src, alt, width, height, srcset, sizes, ratio, fit, lazy, fallback, ""),
                figcaption(caption, className="text-sm text-zinc-500 dark:text-zinc-400"),
            ],
        )
        if caption
        else _ImageBox(src, alt, width, height, srcset, sizes, ratio, fit, lazy, fallback, className)
    )
