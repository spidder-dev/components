from __future__ import annotations

from typing import Callable, Optional

from spidder import a, aside, button, component, dialog, div, focus, header, li, merge_classes, nav, saved_state, span, state, ul, unique_id

from .avatar import Avatar
from .icon import Icon
from .styles import ACCENT_RING
from .tooltip import Tooltip


def sidebar_here(href: str, path: str) -> bool:
    """Whether the page at `path` is the one at `href`, or is inside it."""
    return href != "" and (path == href or (href != "/" and path.startswith(href.rstrip("/") + "/")))


@component
def SidebarLink(
    item: dict,
    path: str,
    folded: bool = False,
    large: bool = False,
    on_go: Optional[Callable[[], None]] = None,
    on_unfold: Optional[Callable[[], None]] = None,
):
    """One page in a `Sidebar`, with the pages inside it, if any, or a
    section's heading."""
    name = item.get("label", "")
    section = item.get("section", "")
    within = item.get("items", [])
    href = item.get("href", "")
    count = item.get("count", "")
    here = len([one for one in within if sidebar_here(one["href"], path)]) > 0
    # Open while one of its pages is showing, until someone says otherwise.
    chosen, set_chosen = state("")
    open = chosen == "open" or (chosen == "" and here)
    on = here if folded and within else sidebar_here(href, path) and not here
    look = (
        "relative flex cursor-pointer items-center gap-2.5 rounded-lg text-left font-medium transition-colors duration-100 "
        + ACCENT_RING
        + (" size-9 justify-center" if folded else " h-11 w-full px-3 text-[15px]" if large else " h-9 w-full px-2.5 text-sm")
        + (
            " bg-zinc-950/[0.07] dark:bg-white/[0.12] text-zinc-950 dark:text-zinc-50"
            if on
            else " text-zinc-700 dark:text-zinc-300 hover:bg-zinc-950/[0.04] dark:hover:bg-white/[0.06] hover:text-zinc-950 dark:hover:text-zinc-50"
        )
    )
    return li(
        div(className="mx-1.5 my-2 h-px bg-zinc-950/10 dark:bg-white/15") if section and folded else None,
        span(section, className="sr-only" if folded else "block px-2.5 pt-4 pb-1.5 text-xs font-medium text-zinc-600 dark:text-zinc-400") if section else None,
        Tooltip(
            name,
            button(
                SidebarIcon(item, on=on),
                type="button",
                aria_label=name,
                on_click=lambda: (set_chosen("open"), on_unfold()),
                className=look,
            )
            if within
            else a(
                SidebarIcon(item, on=on),
                span(className="absolute top-1.5 right-1.5 size-1.5 rounded-full bg-accent") if count else None,
                href=href,
                aria_label=f"{name}, {count}" if count else name,
                aria_current="page" if on else None,
                className=look,
            ),
            side="right",
        )
        if folded and not section
        else button(
            SidebarIcon(item, on=on),
            span(name, className="min-w-0 flex-1 truncate"),
            Icon(
                "chevron-down",
                size="sm",
                className="shrink-0 text-zinc-500 dark:text-zinc-400 transition-transform duration-200 motion-reduce:transition-none "
                + ("" if open else "-rotate-90"),
            ),
            type="button",
            aria_expanded="true" if open else "false",
            on_click=lambda: set_chosen("shut" if open else "open"),
            className=look,
        )
        if within
        else a(
            SidebarIcon(item, on=on),
            span(name, className="min-w-0 flex-1 truncate"),
            span(str(count), className="shrink-0 text-xs text-zinc-600 dark:text-zinc-400 tabular-nums") if count else None,
            href=href,
            aria_current="page" if on else None,
            on_click=on_go,
            className=look,
        )
        if not section
        else None,
        ul(
            [
                li(
                    a(
                        span(one["label"], className="truncate"),
                        href=one["href"],
                        aria_current="page" if sidebar_here(one["href"], path) else None,
                        on_click=on_go,
                        className="flex items-center rounded-lg px-2.5 transition-colors duration-100 "
                        + ACCENT_RING
                        + (" h-10 text-[15px]" if large else " h-8 text-sm")
                        + (
                            " bg-zinc-950/[0.07] dark:bg-white/[0.12] font-medium text-zinc-950 dark:text-zinc-50"
                            if sidebar_here(one["href"], path)
                            else " text-zinc-600 dark:text-zinc-400 hover:bg-zinc-950/[0.04] dark:hover:bg-white/[0.06] hover:text-zinc-950 dark:hover:text-zinc-50"
                        ),
                    ),
                    key=one["href"],
                )
                for one in within
            ],
            className="mt-0.5 ml-[1.15rem] flex flex-col gap-0.5 border-l border-zinc-950/10 dark:border-white/15 pl-2",
        )
        if within and open and not folded
        else None,
    )


@component
def SidebarIcon(item: dict, on: bool = False):
    """A page's icon in a `Sidebar`, or its first letter without one."""
    return span(
        Icon(item.get("icon", "")) if item.get("icon", "") else item["label"][:1].upper(),
        aria_hidden="true",
        className="grid size-5 shrink-0 place-items-center text-[13px] font-semibold "
        + ("" if on else "text-zinc-500 dark:text-zinc-400"),
    )


@component
def SidebarPages(
    items: list,
    path: str,
    label: str,
    folded: bool = False,
    large: bool = False,
    on_go: Optional[Callable[[], None]] = None,
    on_unfold: Optional[Callable[[], None]] = None,
):
    """The list of pages in a `Sidebar`."""
    return nav(
        ul(
            [
                SidebarLink(item, path, folded=folded, large=large, on_go=on_go, on_unfold=on_unfold, key=i)
                for i, item in enumerate(items)
            ],
            className="flex flex-col gap-0.5",
        ),
        aria_label=label,
        # Folded, the names beside the icons need to show outside it; on a
        # screen too low for that, being able to scroll matters more.
        className="min-h-0 flex-1 px-2.5 pb-3 "
        + ("overflow-y-auto [@media(min-height:32rem)]:overflow-visible" if folded else "overflow-y-auto overscroll-contain"),
    )


@component
def SidebarUser(
    name: str,
    note: str = "",
    menu: Optional[list] = None,
    on_menu: Optional[Callable[[str], None]] = None,
    folded: bool = False,
):
    """Who is signed in, at the foot of a `Sidebar`, with a menu."""
    who = unique_id("user")
    open, set_open = state(False)
    face = (
        "flex w-full items-center gap-2.5 rounded-lg p-1.5 text-left "
        + ("justify-center " if folded else "")
        + ("cursor-pointer transition-colors hover:bg-zinc-950/[0.04] dark:hover:bg-white/[0.06] " + ACCENT_RING if menu else "")
    )

    def close(key):
        if key == "Escape" and open:
            set_open(False)
            focus(f"{who}-button")

    return div(
        button(
            SidebarPerson(name, note=note, folded=folded),
            span("Account menu", className="sr-only"),
            Icon("chevrons-up-down", size="sm", className="shrink-0 text-zinc-500 dark:text-zinc-400") if not folded else None,
            id=f"{who}-button",
            type="button",
            aria_expanded="true" if open else "false",
            on_click=lambda: set_open(not open),
            className=face,
        )
        if menu
        else div(SidebarPerson(name, note=note, folded=folded), className=face),
        div(on_click=lambda: set_open(False), className="fixed inset-0 z-40") if open else None,
        ul(
            [
                li(
                    button(
                        one,
                        type="button",
                        on_click=lambda: (set_open(False), on_menu(one)),
                        className="flex h-9 w-full cursor-pointer items-center rounded-lg px-2.5 text-left text-sm text-zinc-800 dark:text-zinc-200 transition-colors "
                        "hover:bg-zinc-100 dark:hover:bg-zinc-800 " + ACCENT_RING,
                    ),
                    key=one,
                )
                for one in menu or []
            ],
            className="absolute bottom-full left-2.5 z-50 mb-1 flex min-w-48 origin-bottom-left flex-col gap-px rounded-xl bg-white dark:bg-zinc-900 p-1.5 "
            "ring-1 ring-zinc-950/[0.08] dark:ring-white/[0.11] shadow-[0_2px_6px_rgb(24_24_27/0.05),0_16px_40px_-12px_rgb(24_24_27/0.25)] "
            "transition duration-150 starting:translate-y-1 starting:opacity-0 motion-reduce:transition-none forced-colors:border",
        )
        if open
        else None,
        on_keydown=close,
        className="relative shrink-0 border-t border-zinc-950/[0.07] dark:border-white/10 px-2.5 py-2",
    )


@component
def SidebarPerson(name: str, note: str = "", folded: bool = False):
    """The picture, name and note of the person at the foot of a `Sidebar`."""
    return div(
        Avatar(name, size="sm"),
        span(
            span(name, className="truncate text-[13px] font-medium text-zinc-950 dark:text-zinc-50"),
            span(note, className="truncate text-xs text-zinc-600 dark:text-zinc-400") if note else None,
            className="flex min-w-0 flex-1 flex-col leading-tight",
        )
        if not folded
        else None,
        className="flex min-w-0 items-center gap-2.5" + ("" if folded else " flex-1"),
    )


@component
def SidebarMark(title: str):
    """The square with the app's first letter at the head of a `Sidebar`."""
    return span(
        title[:1].upper(),
        aria_hidden="true",
        className="grid size-7 shrink-0 place-items-center rounded-lg bg-accent text-sm font-bold text-accent-contrast forced-colors:border",
    )


@component
def Sidebar(
    items: list,
    current: str,
    *content,
    children=None,
    title: str = "",
    user: str = "",
    user_note: str = "",
    menu: Optional[list] = None,
    on_menu: Optional[Callable[[str], None]] = None,
    label: str = "Main menu",
    className: str = "",
):
    """An app's pages down the left side, with the page beside them::

        PAGES = [
            {"label": "Home", "href": "/", "icon": "home"},
            {"label": "Orders", "href": "/orders", "icon": "folder", "count": 12},
            {"label": "Products", "icon": "package", "items": [
                {"label": "All products", "href": "/products"},
                {"label": "Stock", "href": "/stock"},
            ]},
            {"section": "Money"},
            {"label": "Payments", "href": "/payments", "icon": "credit-card"},
        ]

        path, _ = location()
        Sidebar(PAGES, path, Router({...}), title="Acme", user="Maya Rao", user_note="Owner")

    `items` is a list of dicts: a page has a "label", an "href" and an
    "icon" (an `Icon` name), and may have a "count"; `"items"` puts pages
    inside one, in place of its "href"; and `{"section": "Money"}` is a
    heading. `current` is the address of the page that is showing, as
    `location()` gives it in an app with a `Router`. That page is marked, or
    the one it is inside: `/orders/7` marks Orders.

    The button at the top folds it to icons, with their names beside them on
    hover or focus. The browser remembers that, for this app. On a phone it
    becomes a bar with a button that slides the pages over.

    `title` is the app's name. `user` is who is signed in, with a
    `user_note` under it, and `menu`, a list such as `["Settings", "Sign
    out"]`, opens from it: `on_menu` receives the one picked.

    It fills the window, and the page beside it scrolls."""
    folded, set_folded = saved_state("spidder-sidebar-folded", False)
    sliding, set_sliding = state(False)
    shown = [one.get("label", "") for one in items if sidebar_here(one.get("href", ""), current)]
    return div(
        aside(
            div(
                div(
                    SidebarMark(title) if title else None,
                    span(title, className="min-w-0 flex-1 truncate text-[15px] font-semibold text-zinc-950 dark:text-zinc-50") if not folded else None,
                    button(
                        Icon("panel-left"),
                        type="button",
                        aria_label="Show the names" if folded else "Fold to icons",
                        aria_expanded="false" if folded else "true",
                        title="Show the names" if folded else "Fold to icons",
                        on_click=lambda: set_folded(not folded),
                        className="grid size-9 shrink-0 cursor-pointer place-items-center rounded-lg text-zinc-500 dark:text-zinc-400 transition-colors "
                        "hover:bg-zinc-950/5 dark:hover:bg-white/10 hover:text-zinc-900 dark:hover:text-zinc-100 " + ACCENT_RING,
                    ),
                    className="flex shrink-0 items-center " + ("flex-col gap-2 pt-3.5 pb-1" if folded else "h-14 gap-2.5 pr-2.5 pl-4"),
                ),
                SidebarPages(items, current, label, folded=folded, on_unfold=lambda: set_folded(False)),
                SidebarUser(user, note=user_note, menu=menu, on_menu=on_menu, folded=folded) if user else None,
                className="sticky top-0 flex h-full max-h-dvh flex-col",
            ),
            className="relative z-20 hidden shrink-0 rounded-l-[inherit] border-r border-zinc-950/[0.07] dark:border-white/10 bg-zinc-50 dark:bg-zinc-950/40 md:block "
            + ("w-14" if folded else "w-60"),
        ),
        div(
            header(
                button(
                    Icon("menu"),
                    type="button",
                    aria_label=f"Open {label.lower()}",
                    aria_expanded="true" if sliding else "false",
                    on_click=lambda: set_sliding(True),
                    className="grid size-10 cursor-pointer place-items-center rounded-lg text-zinc-700 dark:text-zinc-300 hover:bg-zinc-950/5 dark:hover:bg-white/10 "
                    + ACCENT_RING,
                ),
                span(shown[-1] if shown else title, className="truncate font-semibold text-zinc-950 dark:text-zinc-50"),
                className="sticky top-0 z-20 flex h-14 items-center gap-1.5 border-b border-zinc-950/[0.07] dark:border-white/10 bg-white/90 dark:bg-zinc-900/90 px-2 "
                "backdrop-blur-md md:hidden",
            ),
            content,
            children,
            className="min-w-0 flex-1",
        ),
        dialog(
            div(
                on_click=lambda: set_sliding(False),
                className="fixed inset-0 bg-zinc-950/40 dark:bg-black/60 transition-opacity duration-300 starting:opacity-0 motion-reduce:transition-none",
            ),
            div(
                div(
                    SidebarMark(title) if title else None,
                    span(title, className="min-w-0 flex-1 truncate text-base font-semibold text-zinc-950 dark:text-zinc-50"),
                    button(
                        Icon("x"),
                        type="button",
                        aria_label="Close",
                        on_click=lambda: set_sliding(False),
                        className="grid size-10 shrink-0 cursor-pointer place-items-center rounded-lg text-zinc-500 dark:text-zinc-400 hover:bg-zinc-950/5 dark:hover:bg-white/10 "
                        + ACCENT_RING,
                    ),
                    className="flex h-16 shrink-0 items-center gap-2.5 pr-2.5 pl-4",
                ),
                SidebarPages(items, current, label, large=True, on_go=lambda: set_sliding(False)),
                SidebarUser(user, note=user_note, menu=menu, on_menu=on_menu) if user else None,
                tabindex="-1",
                autofocus=True,
                className="fixed inset-y-0 left-0 flex h-dvh w-[calc(100%-3.5rem)] max-w-xs flex-col bg-white dark:bg-zinc-900 shadow-2xl outline-none "
                "transition-transform duration-400 ease-[cubic-bezier(.32,.72,0,1)] starting:-translate-x-full motion-reduce:transition-none forced-colors:border",
            ),
            modal=True,
            aria_label=label,
            on_close=lambda: set_sliding(False),
            className="fixed inset-0 m-0 h-dvh max-h-none w-full max-w-none overflow-hidden bg-transparent p-0 backdrop:bg-transparent md:hidden",
        )
        if sliding
        else None,
        className=merge_classes("flex min-h-dvh w-full min-w-0 bg-white dark:bg-zinc-900 text-left", className),
    )
