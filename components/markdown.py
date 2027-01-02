from __future__ import annotations

from re import IGNORECASE, finditer, fullmatch, match, search, sub

from spidder import (
    a,
    blockquote,
    br,
    code,
    component,
    div,
    em,
    h2,
    h3,
    h4,
    h5,
    hr,
    img,
    li,
    merge_classes,
    p,
    s,
    span,
    strong,
    table,
    tbody,
    td,
    th,
    thead,
    tr,
    ul,
)

from .code_block import CodeBlock
from .icon import Icon
from .styles import ACCENT_RING, BOX_OFF, BOX_ON

# What a `> [!NOTE]` may be called.
MARKDOWN_NOTES = {
    "NOTE": "Note",
    "INFO": "Note",
    "TIP": "Tip",
    "IMPORTANT": "Important",
    "WARNING": "Warning",
    "CAUTION": "Caution",
}
MARKDOWN_ENTITIES = {
    "&amp;": "&",
    "&lt;": "<",
    "&gt;": ">",
    "&quot;": '"',
    "&#39;": "'",
    "&nbsp;": "\u00a0",
}
MARKDOWN_ITEM = r"( *)([-*+•]|\d{1,9}[.)])(?: +(.*)|$)"
MARKDOWN_FENCE = r"( *)(`{3,}|~{3,}) *([^\s`]*)[^`]*$"
MARKDOWN_RULE = r" {0,3}([-*_])(?: *\1){2,} *"
# An escape, code, a picture, a link, an address, a line break, a character
# by name, and the marks for bold, italic and struck out.
MARKDOWN_WORDS = (
    r"(?P<escape>\\[!-/:-@\[-`{-~])"
    r"|(?P<ticks>`+)(?P<code>[^`]|[^`][\s\S]*?[^`])(?P=ticks)(?!`)"
    r"|(?P<picture>!?)\[(?P<label>(?:\\.|`[^`]*`|!\[[^\]]*\]\([^)]*\)|[^\[\]\\])*)\]"
    r"\(\s*<?(?P<href>(?:[^\s()<>]|\([^\s()]*\))*)>?(?:\s+(?:\"[^\"]*\"|'[^']*'))?\s*\)"
    r"|<(?P<auto>https?://[^\s<>]+)>"
    r"|(?P<bare>https?://(?:[^\s<>()*`]|\([^\s()]*\))*[^\s<>()*`.,;:!?'\"\]])"
    r"|(?P<line> {2,}\n|\\\n|<br ?/?>)"
    r"|(?P<entity>&(?:amp|lt|gt|quot|nbsp|#39);)"
    r"|(?P<mark>\*{1,3}|_{1,3}|~~)"
)


def markdown_href(href: str) -> str:
    """`href` if it is safe to open, or "": a page, an email or a phone number,
    and never `javascript:` or anything else that runs."""
    return href if match(r"(?:https?://|mailto:|tel:|#|/|\./|\.\./)", href, IGNORECASE) else ""


def markdown_parts(text: str, writing: bool = False) -> list:
    """A line of Markdown as a list of parts, each with its "kind": "text",
    "code", "link", "picture" or "break". While `writing`, a mark with no end
    yet counts as having one, and a link still being written shows its words."""
    if writing:
        text = sub(r"(?<!~)~$", "", text)
        # Ticks with no end yet: code, from there on.
        if len(sub(r"[^`]", "", text)) % 2 == 1:
            text = sub(r"`\s*$", "", text) if search(r"`\s*$", text) else text + "`"
        cut = search(r"(!?)\[([^\[\]]*)(?:\]?|\]\([^)]*)$", text)
        if cut:
            text = text[: cut.start()] + ("" if cut.group(1) else cut.group(2))
    parts = []
    bold = False
    italic = False
    struck = False
    at = 0

    for found in finditer(MARKDOWN_WORDS, text):
        mark = found["mark"] or ""
        before = text[found.start() - 1] if found.start() > 0 else " "
        after = text[found.end()] if found.end() < len(text) else " "
        rest = text[found.end() :]
        wordy = mark[:1] == "_"
        opens = after.strip() != "" and not (wordy and match(r"\w", before))
        closes = before.strip() != "" and not (wordy and match(r"\w", after))
        strong_mark = len(mark) >= 2 and mark != "~~"
        em_mark = len(mark) != 2 and mark != ""
        is_open = struck if mark == "~~" else (bold if strong_mark else True) and (italic if em_mark else True)
        # It needs an end further on, with a word right before it.
        ends = writing or (mark != "" and search(r"[^\s*]" + sub(r"\*", r"\\*", mark) + ("" if strong_mark else r"(?!\*)"), rest) is not None)
        if mark and not ((is_open and closes) or (not is_open and opens and ends)):
            if writing and found.end() == len(text.rstrip()):
                # The start of a mark whose word is still to come, or half its end.
                parts.append({"kind": "text", "text": text[at : found.start()], "href": "", "bold": bold, "italic": italic, "struck": struck})
                at = found.end()
            continue
        if found.start() > at:
            parts.append({"kind": "text", "text": text[at : found.start()], "href": "", "bold": bold, "italic": italic, "struck": struck})
        at = found.end()
        kind = "text"
        shown = ""
        href = ""
        if mark == "~~":
            struck = not struck
        elif mark:
            if strong_mark:
                bold = not bold
            if em_mark:
                italic = not italic
        elif found["escape"]:
            shown = found["escape"][1:]
        elif found["code"] is not None:
            kind = "code"
            shown = found["code"].strip() if found["code"].strip() else found["code"]
        elif found["href"] is not None:
            href = markdown_href(found["href"])
            shown = sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", found["label"])
            shown = sub(r"\\(.)|[*`]|~~", r"\1", shown)
            kind = ("picture" if found["picture"] else "link") if href else "text"
        elif found["auto"] or found["bare"]:
            kind = "link"
            href = found["auto"] or found["bare"]
            shown = sub(r"^https?://(?:www\.)?|/$", "", href)
        elif found["line"]:
            kind = "break"
        elif found["entity"]:
            shown = MARKDOWN_ENTITIES[found["entity"]]
        if shown or kind != "text":
            parts.append({"kind": kind, "text": shown, "href": href, "bold": bold, "italic": italic, "struck": struck})
    if at < len(text):
        parts.append({"kind": "text", "text": text[at:], "href": "", "bold": bold, "italic": italic, "struck": struck})
    return parts


def markdown_cells(line: str) -> list:
    """The cells of a table's row."""
    inside = sub(r"^\s*\||(?<!\\)\|\s*$", "", line)
    return [sub(r"\\\|", "|", cell).strip() for cell in sub(r"(?<!\\)\|", "\n", inside).split("\n")]


def markdown_ruled(line: str) -> bool:
    """Whether it is the line under a table's head: `|---|--:|`."""
    return "-" in line and "|" in line and fullmatch(r"\s*\|?(?:\s*:?-+:?\s*\|)*\s*(?::?-+:?)?\s*", line) is not None


def markdown_starts(line: str) -> bool:
    """Whether `line` starts something other than a paragraph."""
    return (
        line.strip() == ""
        or match(MARKDOWN_FENCE, line) is not None
        or match(r" {0,3}(?:#{1,6}(?: |$)|>)", line) is not None
        or match(r" *(?:[-*+•]|1[.)]) ", line) is not None
        or fullmatch(MARKDOWN_RULE, line) is not None
    )


def markdown_ready(text: str) -> str:
    """Text still being written, without a last line that is only the start
    of something: `#`, `-`, `1.`, two ticks, or a table with no rule yet."""
    lines = text.split("\n")
    last = lines[-1]
    if fullmatch(r"\s*(?:#{1,6}|[-*+_=]{1,2}|\d{1,3}[.)]?|>|> ?\[!?\w*\]?|`{1,2}|~{1,2}|[-*+] \[[ xX]?\]?)\s*", last):
        return "\n".join(lines[:-1])
    table_from = len(lines)
    while table_from > 0 and lines[table_from - 1].lstrip().startswith("|"):
        table_from -= 1
    if table_from == len(lines) and last == "" and len(lines) > 1 and lines[-2].lstrip().startswith("|"):
        table_from = len(lines) - 1
        while table_from > 0 and lines[table_from - 1].lstrip().startswith("|"):
            table_from -= 1
    rows = [line for line in lines[table_from:] if line.strip()]
    if not rows or not rows[0].lstrip().startswith("|"):
        return text
    ruled = len(rows) > 1 and markdown_ruled(rows[1]) and len(markdown_cells(rows[0])) == len(markdown_cells(rows[1]))
    if not ruled:
        return "\n".join(lines[:table_from])
    if last.strip() and len(rows) > 2 and not last.rstrip().endswith("|"):
        return "\n".join(lines[:-1])
    return text


def markdown_blocks(text: str, writing: bool = False) -> list:
    """Markdown as a list of blocks, each with its "kind": "heading", "text",
    "list", "table", "quote", "code" or "rule"."""
    source = sub(r"\r\n?", "\n", text)
    fences = len([line for line in source.split("\n") if match(MARKDOWN_FENCE, line)])
    lines = (markdown_ready(source) if writing and fences % 2 == 0 else source).split("\n")
    blocks = []
    i = 0
    while i < len(lines):
        line = lines[i]
        fence = match(MARKDOWN_FENCE, line)
        heading = match(r" {0,3}(#{1,6})(?: +(.*?))?(?: +#+)? *$", line)
        item = match(MARKDOWN_ITEM, line)
        if line.strip() == "":
            i += 1
        elif fence:
            body = []
            i += 1
            while i < len(lines) and not (
                lines[i].strip().startswith(fence.group(2)) and lines[i].strip().strip(fence.group(2)[0]) == ""
            ):
                body.append(sub("^ {0," + str(len(fence.group(1))) + "}", "", lines[i]))
                i += 1
            ended = i < len(lines)
            i += 1
            if not ended and writing and body and fullmatch(r"\s*[`~]{1,2}", body[-1]):
                body.pop()
            blocks.append(
                {
                    "kind": "code",
                    "language": fence.group(3),
                    "text": "\n".join(body),
                    "writing": writing and not ended,
                    "inset": len(fence.group(1)) > 1,
                }
            )
        elif heading:
            blocks.append({"kind": "heading", "level": len(heading.group(1)), "text": heading.group(2) or ""})
            i += 1
        elif fullmatch(MARKDOWN_RULE, line):
            blocks.append({"kind": "rule"})
            i += 1
        elif "|" in line and i + 1 < len(lines) and markdown_ruled(lines[i + 1]) and len(markdown_cells(line)) == len(markdown_cells(lines[i + 1])):
            head = markdown_cells(line)
            sides = ["right" if cell.endswith(":") and not cell.startswith(":") else "center" if cell.endswith(":") else "left" for cell in markdown_cells(lines[i + 1])]
            rows = []
            i += 2
            while i < len(lines) and "|" in lines[i]:
                row = markdown_cells(lines[i])
                rows.append((row + [""] * len(head))[: len(head)])
                i += 1
            blocks.append({"kind": "table", "head": head, "sides": sides, "rows": rows})
        elif match(r" {0,3}>", line):
            quoted = []
            while i < len(lines) and match(r" {0,3}>", lines[i]):
                quoted.append(sub(r"^ {0,3}> ?", "", lines[i]))
                i += 1
            note = match(r"\[!(\w+)\]\s*(.*)", quoted[0])
            called = MARKDOWN_NOTES.get(note.group(1).upper(), "") if note else ""
            if called:
                quoted = [note.group(2)] + quoted[1:]
            whole = "\n".join([sub(r"^ *[-*+] +", "• ", one) for one in quoted])
            whole = sub(r"\n(?=• |\d+[.)] )", "\n\n", whole)
            said = [one.strip() for one in whole.split("\n\n") if one.strip()]
            blocks.append({"kind": "quote", "note": called, "texts": said})
        elif item:
            items = []
            margins = []
            gap = False
            while i < len(lines):
                one = match(MARKDOWN_ITEM, lines[i])
                if lines[i].strip() == "":
                    gap = True
                elif match(MARKDOWN_FENCE, lines[i]) or fullmatch(MARKDOWN_RULE, lines[i]):
                    break
                elif one and gap and items[0]["number"] != "" and not one.group(1) and not one.group(2)[0].isdigit():
                    break
                elif one:
                    margin = len(one.group(1))
                    while margins and margin < margins[-1]:
                        margins.pop()
                    if not margins or margin > margins[-1] + 1:
                        margins.append(margin)
                    told = one.group(3) or ""
                    task = match(r"\[([ xX])\] +(.*)", told)
                    items.append(
                        {
                            "depth": len(margins) - 1,
                            "number": one.group(2) if one.group(2)[0].isdigit() else "",
                            "task": ("done" if task.group(1) != " " else "open") if task else "",
                            "text": task.group(2) if task else told,
                        }
                    )
                    gap = False
                elif lines[i].startswith("  ") or not (gap or markdown_starts(lines[i])):
                    last = items[-1]
                    items[-1] = {**last, "text": last["text"] + ("  \n" if gap else "\n") + lines[i].strip()}
                    gap = False
                else:
                    break
                i += 1
            blocks.append({"kind": "list", "items": items})
        else:
            said = [line.lstrip()]
            i += 1
            while i < len(lines) and not markdown_starts(lines[i]):
                said.append(lines[i].lstrip())
                i += 1
            blocks.append({"kind": "text", "text": "\n".join(said).rstrip()})
    return blocks


@component
def MarkdownText(text: str, writing: bool = False, cut: bool = False, images: bool = False):
    """A line of Markdown, for `Markdown`: bold, italic, code and links."""
    return span(
        [
            span(
                code(
                    part["text"],
                    className="rounded-md bg-zinc-950/[0.06] dark:bg-white/10 px-1.5 py-0.5 font-mono text-[0.86em] text-zinc-900 dark:text-zinc-100 "
                    "[overflow-wrap:anywhere] forced-colors:border",
                )
                if part["kind"] == "code"
                else a(
                    part["text"] or part["href"],
                    href=part["href"],
                    target="_blank" if part["href"][:4].lower() == "http" else None,
                    rel="noopener noreferrer" if part["href"][:4].lower() == "http" else None,
                    className="rounded-sm font-medium text-zinc-900 dark:text-zinc-100 underline decoration-zinc-400 dark:decoration-zinc-500 underline-offset-3 "
                    "transition-colors hover:decoration-current [overflow-wrap:anywhere] " + ACCENT_RING,
                )
                if part["kind"] == "link" or (part["kind"] == "picture" and not images)
                else img(src=part["href"], alt=part["text"], loading="lazy", className="my-1 max-h-96 max-w-full rounded-xl")
                if part["kind"] == "picture"
                else br()
                if part["kind"] == "break"
                else strong(part["text"], className="font-semibold text-zinc-950 dark:text-zinc-50" + (" italic" if part["italic"] else ""))
                if part["bold"]
                else em(part["text"])
                if part["italic"]
                else s(part["text"])
                if part["struck"]
                else part["text"],
                key=i,
            )
            for i, part in enumerate(markdown_parts(text, writing or cut))
        ],
        span(
            aria_hidden="true",
            className="ml-0.5 inline-block h-[1.05em] w-2 translate-y-[0.18em] animate-pulse rounded-[2px] bg-accent motion-reduce:animate-none",
        )
        if writing
        else None,
    )


@component
def MarkdownBlock(block: dict, writing: bool = False, cut: bool = False, images: bool = False):
    """One block of `Markdown`: a paragraph, a list, a table."""
    kind = block["kind"]
    text = block.get("text", "")
    level = block.get("level", 0)
    items = block.get("items", [])
    head = block.get("head", [])
    sides = block.get("sides", [])
    rows = block.get("rows", [])
    texts = block.get("texts", [])
    note = block.get("note", "")
    return div(
        p(MarkdownText(text, writing=writing, cut=cut, images=images)) if kind == "text" else None,
        h2(
            MarkdownText(text, writing=writing, cut=cut),
            className="pt-2 text-[1.45em] leading-tight font-semibold tracking-tight text-zinc-950 dark:text-zinc-50",
        )
        if kind == "heading" and level == 1
        else None,
        h3(
            MarkdownText(text, writing=writing, cut=cut),
            className="pt-2 text-[1.2em] leading-snug font-semibold tracking-tight text-zinc-950 dark:text-zinc-50",
        )
        if kind == "heading" and level == 2
        else None,
        h4(MarkdownText(text, writing=writing, cut=cut), className="pt-1 text-[1.06em] font-semibold text-zinc-950 dark:text-zinc-50")
        if kind == "heading" and level == 3
        else None,
        h5(MarkdownText(text, writing=writing, cut=cut), className="font-semibold text-zinc-950 dark:text-zinc-50")
        if kind == "heading" and level > 3
        else None,
        ul(
            [
                li(
                    span(
                        Icon("check", size="sm", className="size-3.5") if one["task"] == "done" else None,
                        role="img",
                        aria_label="Done:" if one["task"] == "done" else "To do:",
                        className="mt-[0.28em] grid size-[1.15em] shrink-0 place-items-center rounded-[5px] "
                        + (BOX_ON if one["task"] == "done" else BOX_OFF),
                    )
                    if one["task"]
                    else span(
                        one["number"] or ("•" if one["depth"] % 2 == 0 else "◦"),
                        aria_hidden=None if one["number"] else "true",
                        className="min-w-[1em] shrink-0 text-zinc-500 dark:text-zinc-400 tabular-nums",
                    ),
                    span(MarkdownText(one["text"], writing=writing and i == len(items) - 1, cut=cut and i == len(items) - 1, images=images), className="min-w-0 flex-1"),
                    key=i,
                    aria_level=one["depth"] + 1,
                    style={"margin-left": f"{one['depth'] * 1.6}em"},
                    className="flex gap-[0.7em]",
                )
                for i, one in enumerate(items)
            ],
            role="list",
            className="flex flex-col gap-[0.35em]",
        )
        if kind == "list"
        else None,
        div(
            table(
                thead(
                    tr(
                        [
                            th(
                                MarkdownText(cell),
                                key=i,
                                scope="col",
                                className="bg-zinc-50 dark:bg-zinc-800/50 px-3.5 py-2 text-[0.9em] font-medium text-zinc-600 dark:text-zinc-400 "
                                + ("text-right" if sides[i] == "right" else "text-center" if sides[i] == "center" else "text-left"),
                            )
                            for i, cell in enumerate(head)
                        ]
                    )
                ),
                tbody(
                    [
                        tr(
                            [
                                td(
                                    MarkdownText(cell, images=images),
                                    key=i,
                                    className="border-t border-zinc-950/[0.07] dark:border-white/10 px-3.5 py-2 align-top tabular-nums "
                                    + ("text-right" if sides[i] == "right" else "text-center" if sides[i] == "center" else "text-left"),
                                )
                                for i, cell in enumerate(row)
                            ],
                            key=at,
                        )
                        for at, row in enumerate(rows)
                    ]
                ),
                className="w-full border-separate border-spacing-0 text-[0.94em]",
            ),
            tabindex="0",
            role="group",
            aria_label="Table",
            className="overflow-x-auto rounded-xl ring-1 ring-zinc-950/10 dark:ring-white/10 forced-colors:border " + ACCENT_RING,
        )
        if kind == "table"
        else None,
        div(
            Icon(
                "warning" if note in ("Warning", "Caution") else "success" if note == "Tip" else "info",
                className="mt-[0.18em] shrink-0 "
                + (
                    "text-red-600 dark:text-red-400"
                    if note == "Caution"
                    else "text-amber-600 dark:text-amber-400"
                    if note == "Warning"
                    else "text-emerald-600 dark:text-emerald-400"
                    if note == "Tip"
                    else "text-blue-600 dark:text-blue-400"
                ),
            ),
            div(
                span(f"{note}: ", className="sr-only"),
                [
                    p(MarkdownText(one, writing=writing and i == len(texts) - 1, cut=cut and i == len(texts) - 1, images=images), key=i)
                    for i, one in enumerate(texts)
                ],
                className="flex min-w-0 flex-1 flex-col gap-[0.4em]",
            ),
            role="note",
            className="flex gap-2.5 rounded-xl px-3.5 py-2.5 forced-colors:border "
            + (
                "bg-red-50 dark:bg-red-500/10"
                if note == "Caution"
                else "bg-amber-50 dark:bg-amber-500/10"
                if note == "Warning"
                else "bg-emerald-50 dark:bg-emerald-500/10"
                if note == "Tip"
                else "bg-blue-50 dark:bg-blue-500/10"
            ),
        )
        if kind == "quote" and note
        else None,
        blockquote(
            [
                p(MarkdownText(one, writing=writing and i == len(texts) - 1, cut=cut and i == len(texts) - 1, images=images), key=i)
                for i, one in enumerate(texts)
            ],
            className="flex flex-col gap-[0.5em] border-l-2 border-zinc-300 dark:border-zinc-600 pl-4 text-zinc-600 dark:text-zinc-400",
        )
        if kind == "quote" and not note
        else None,
        CodeBlock(text, language=block.get("language", ""), line_numbers=False, writing=writing and block.get("writing", False))
        if kind == "code"
        else None,
        hr(className="my-1 border-zinc-950/10 dark:border-white/10") if kind == "rule" else None,
        className="min-w-0 " + ("ml-[1.7em]" if block.get("inset", False) else ""),
    )


@component
def Markdown(text: str, writing: bool = False, cut: bool = False, images: bool = False, className: str = ""):
    """Text written in Markdown, such as an AI's answer or a note, with its
    headings, lists, tables, links and code::

        ask, asking, error, answer = post("/api/chat", stream="text")
        Markdown(answer, writing=asking)

    `writing=True` is for text still arriving: nothing half-finished shows (a
    `**` with no end yet is bold already, and a table waits for its first
    lines), a caret follows the last word, and code can be copied once it is
    whole. `cut=True` is for text that stopped part-way and stays so: as
    tidy, with no caret.

    It reads what GitHub's does: headings, bold, italic and struck-out text,
    lists inside lists, `- [x]` tasks, tables, quotes, `> [!NOTE]` and the
    other notes, rules, links, and code between ticks, in colour (see
    `CodeBlock`). `#` is an `h2`, as a page has its own `h1`.

    It is safe with text you did not write. HTML in it shows as text, and
    only web, email and phone links open, web ones in a new tab. A picture
    shows as a link to it, since an address can carry away what is on the
    page to whoever wrote the text: `images=True` shows them, for text you
    trust.

    The text takes its size from around it: `className="text-base"` makes it
    larger."""
    blocks = markdown_blocks(text, writing or cut)
    return div(
        [
            MarkdownBlock(block, writing=writing and i == len(blocks) - 1, cut=cut and i == len(blocks) - 1, images=images, key=i)
            for i, block in enumerate(blocks)
        ],
        className=merge_classes(
            "flex min-w-0 flex-col gap-[0.95em] text-sm leading-relaxed text-zinc-700 dark:text-zinc-300 [overflow-wrap:break-word]",
            className,
        ),
    )
