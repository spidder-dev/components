from __future__ import annotations

from spidder import component, div, h1, h2, main, merge_classes, page_title, section

# A centred column at a readable width.
_COLUMN = "mx-auto w-full max-w-2xl px-6 py-12 sm:py-16"
_HEADING = "text-3xl font-semibold tracking-tight text-balance text-zinc-950 dark:text-zinc-50"

# The content, evenly spaced. Text, paragraphs, headings and lists placed
# straight in it look finished with no classes. These rules add no
# specificity (`:where`), so an element's own classes win, and they reach
# only the Page's direct children: nothing inside a component changes.
_CONTENT = (
    "mt-6 flex flex-col gap-4 text-sm leading-relaxed text-zinc-600 dark:text-zinc-400 "
    "[:where(&>h2)]:pt-4 [:where(&>h2)]:text-lg [:where(&>h2)]:font-semibold [:where(&>h2)]:text-zinc-950 dark:[:where(&>h2)]:text-zinc-50 "
    "[:where(&>ul,&>ol)]:overflow-hidden [:where(&>ul,&>ol)]:rounded-xl [:where(&>ul,&>ol)]:border "
    "[:where(&>ul,&>ol)]:border-zinc-950/10 dark:[:where(&>ul,&>ol)]:border-white/[0.14] [:where(&>ul,&>ol)]:bg-white dark:[:where(&>ul,&>ol)]:bg-zinc-900 [:where(&>ul,&>ol)]:shadow-sm "
    "[:where(&>ol)]:list-inside [:where(&>ol)]:list-decimal "
    "[:where(&>ul>li,&>ol>li)]:px-4 [:where(&>ul>li,&>ol>li)]:py-2.5 [:where(&>ul>li,&>ol>li)]:text-zinc-700 dark:[:where(&>ul>li,&>ol>li)]:text-zinc-300 "
    "[:where(&>ul>li+li,&>ol>li+li)]:border-t [:where(&>ul>li+li,&>ol>li+li)]:border-zinc-950/5 dark:[:where(&>ul>li+li,&>ol>li+li)]:border-white/10 "
    "[:where(&>ul>li>strong,&>ol>li>strong)]:font-medium [:where(&>ul>li>strong,&>ol>li>strong)]:text-zinc-950 dark:[:where(&>ul>li>strong,&>ol>li>strong)]:text-zinc-50"
)


@component
def Page(
    title: str,
    *content,
    children=None,
    lang: str = "en",
    embedded: bool = False,
    className: str = "",
):
    """A whole page that looks finished with no classes: the title as its
    heading, the content in a centred column at a readable width, evenly
    spaced. Plain text, paragraphs, `h2` headings and lists placed straight
    in it get a finished look too::

        @component
        def App():
            query, set_query = state("")
            found = [x for x in PEOPLE if query.lower() in x["name"].lower()]
            return Page(
                "Team directory",
                TextField(query, set_query, label="Search"),
                f"{len(found)} people",
                ul([li(strong(x["name"]), " · ", x["role"], key=x["name"]) for x in found]),
            )

    It names the browser tab after `title`, through `page_title()`, so a
    pre-rendered page carries it too. The content is the page's `main`
    landmark, with `title` as its `h1`, so screen readers can jump to both,
    and `lang` is its language, for them to read it in.

    Inside a `Router`, each page returns its own `Page(...)`: the tab shows
    the page on screen's title, and the layout around the `Router` stays
    outside the column. Around the `Router`, use a `div`, not `main`: each
    `Page` is the page's `main`, and a page has only one.

    `embedded=True` is the same look shown inside another page, as in a
    preview or a docs page: a `section` with an `h2`, and the tab's title
    left alone. An app's own page never needs it."""
    return (
        _EmbeddedPage(title, content, children=children, lang=lang, className=className)
        if embedded
        else _FullPage(title, content, children=children, lang=lang, className=className)
    )


@component
def _FullPage(title: str, *content, children=None, lang: str = "en", className: str = ""):
    page_title(title)
    return main(
        h1(title, className=_HEADING),
        div(content, children, className=_CONTENT),
        lang=lang,
        className=merge_classes(_COLUMN, className),
    )


@component
def _EmbeddedPage(title: str, *content, children=None, lang: str = "en", className: str = ""):
    return section(
        h2(title, className=_HEADING),
        div(content, children, className=_CONTENT),
        lang=lang,
        className=merge_classes(_COLUMN, className),
    )
