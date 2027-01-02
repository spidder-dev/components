from __future__ import annotations

from re import finditer
from typing import Optional

from spidder import button, clipboard, component, div, merge_classes, pre, span

from .icon import Icon
from .styles import ACCENT_RING

# The names a language goes by, and the one shown. Those with a pattern below
# are in colour; the rest are plain, as is any other, under the name given.
CODE_LANGUAGES = {
    "python": "Python",
    "py": "Python",
    "javascript": "JavaScript",
    "js": "JavaScript",
    "jsx": "JavaScript",
    "typescript": "TypeScript",
    "ts": "TypeScript",
    "tsx": "TypeScript",
    "json": "JSON",
    "html": "HTML",
    "xml": "XML",
    "svg": "SVG",
    "css": "CSS",
    "sql": "SQL",
    "shell": "Shell",
    "bash": "Shell",
    "sh": "Shell",
    "zsh": "Shell",
    "console": "Shell",
    "c": "C",
    "cpp": "C++",
    "csharp": "C#",
    "diff": "Diff",
    "go": "Go",
    "java": "Java",
    "markdown": "Markdown",
    "md": "Markdown",
    "php": "PHP",
    "ruby": "Ruby",
    "rust": "Rust",
    "text": "Text",
    "toml": "TOML",
    "yaml": "YAML",
}

# What to colour in each language: a pattern whose groups are a comment (c),
# text (s), a keyword (k), a name that is called or set (f) and a number (n).
# The first that fits wins, so a `#` inside quotes is no comment. Text with no
# end yet, as while an answer is still being written, runs to the last line.
CODE_SCRIPT = (
    r"(?P<c>//[^\n]*|/\*[\s\S]*?(?:\*/|\Z))"
    r"|(?P<s>`(?:\\[\s\S]|[^`\\])*(?:`|\Z)|\"(?:\\.|[^\"\\\n])*\"?|'(?:\\.|[^'\\\n])*'?)"
    r"|(?P<k>\b(?:abstract|as|async|await|break|case|catch|class|const|continue|debugger|declare|default|delete|do|else"
    r"|enum|export|extends|false|finally|for|from|function|if|implements|import|in|instanceof|interface|let|new|null|of"
    r"|private|protected|public|readonly|return|static|super|switch|this|throw|true|try|type|typeof|undefined|var|void"
    r"|while|yield)\b)"
    r"|(?P<f>[A-Za-z_$][\w$]*(?=\())"
    r"|(?P<n>\b\d[\w.]*)"
)
CODE_MARKUP = (
    r"(?P<c><!--[\s\S]*?(?:-->|\Z))"
    r"|(?P<s>(?<==)(?:\"[^\"]*(?:\"|\Z)|'[^']*(?:'|\Z)))"
    r"|(?P<k></?[A-Za-z!][\w:.-]*|/?>)"
    r"|(?P<f>(?<=\s)[\w:@.-]+(?==[\"']))"
    r"|(?P<n>&#?\w+;)"
)
CODE_PATTERNS = {
    "Python": (
        r"(?P<c>#[^\n]*)"
        r"|(?P<s>\b[rbfuRBFU]{1,2}(?=[\"'])|\"\"\"[\s\S]*?(?:\"\"\"|\Z)|'''[\s\S]*?(?:'''|\Z)"
        r"|\"(?:\\.|[^\"\\\n])*\"?|'(?:\\.|[^'\\\n])*'?)"
        r"|(?P<k>\b(?:False|None|True|and|as|assert|async|await|break|class|continue|def|del|elif|else|except|finally|for"
        r"|from|global|if|import|in|is|lambda|nonlocal|not|or|pass|raise|return|try|while|with|yield)\b)"
        r"|(?P<f>@[\w.]+|[A-Za-z_]\w*(?=\())"
        r"|(?P<n>\b\d[\w.]*)"
    ),
    "JavaScript": CODE_SCRIPT,
    "TypeScript": CODE_SCRIPT,
    "JSON": (
        r"(?P<f>\"(?:\\.|[^\"\\\n])*\"(?=\s*:))|(?P<s>\"(?:\\.|[^\"\\\n])*\"?)"
        r"|(?P<k>\b(?:true|false|null)\b)|(?P<n>-?\b\d[\w.+-]*)|(?P<c>//[^\n]*)"
    ),
    "HTML": CODE_MARKUP,
    "XML": CODE_MARKUP,
    "SVG": CODE_MARKUP,
    "CSS": (
        r"(?P<c>/\*[\s\S]*?(?:\*/|\Z))|(?P<s>\"[^\"\n]*\"?|'[^'\n]*'?)|(?P<k>@[\w-]+|!important)"
        r"|(?P<f>[\w-]+(?=\s*:\s)|[\w-]+(?=\())|(?P<n>#[0-9a-fA-F]{3,8}\b|-?\b\d[\w.%]*)"
    ),
    "SQL": (
        r"(?i)(?P<c>--[^\n]*|/\*[\s\S]*?(?:\*/|\Z))|(?P<s>'(?:''|[^'])*(?:'|\Z))"
        r"|(?P<k>\b(?:add|all|alter|and|as|asc|begin|between|by|case|commit|create|cross|default|delete|desc|distinct|drop"
        r"|else|end|exists|from|full|group|having|if|in|index|inner|insert|into|is|join|key|left|like|limit|not|null|offset"
        r"|on|or|order|outer|primary|references|returning|right|rollback|select|set|table|then|union|unique|update|using"
        r"|values|view|when|where|with)\b)"
        r"|(?P<f>[A-Za-z_]\w*(?=\())|(?P<n>\b\d[\w.]*)"
    ),
    "Shell": (
        r"(?P<c>(?<!\S)#[^\n]*)|(?P<s>\"(?:\\[\s\S]|[^\"\\])*(?:\"|\Z)|'[^']*(?:'|\Z))"
        r"|(?P<k>(?<!\S)(?:case|do|done|elif|else|esac|export|fi|for|function|if|in|then|while)(?!\S))"
        r"|(?P<n>\$\w+|\$\{[^}]*\})|(?P<f>(?<!\S)--?[A-Za-z][\w-]*)"
    ),
}


def code_lines(code: str, language: str) -> list:
    """The lines of `code`, each a list of [kind, text]: the kind is a group
    of the language's pattern, or "" for the rest."""
    pattern = CODE_PATTERNS.get(language, "")
    pieces = []
    at = 0
    for found in finditer(pattern, code) if pattern else []:
        pieces.append(["", code[at : found.start()]])
        pieces.append([[kind for kind, text in found.groupdict().items() if text is not None][0], found.group()])
        at = found.end()
    pieces.append(["", code[at:]])

    lines = []
    line = []
    for kind, text in pieces:
        for i, part in enumerate(text.split("\n")):
            if i > 0:
                lines.append(line)
                line = []
            if part:
                line.append([kind, part])
    lines.append(line)
    return lines


@component
def CodeCopy(text: str, label: str = "Copy code"):
    """A button that copies `text`, and says so: a CodeBlock's, or one of
    your own with its `label`."""
    copy, copied, problem = clipboard()
    return div(
        button(
            Icon("check" if copied else "copy", size="sm"),
            span("Copied" if copied else "Couldn't copy", className="text-xs font-medium") if copied or problem else None,
            type="button",
            aria_label="Copied" if copied else "Couldn't copy, try again" if problem else label,
            title=problem or "Copy",
            on_click=lambda: copy(text),
            className="flex h-8 min-w-8 cursor-pointer items-center justify-center gap-1.5 rounded-lg px-2 transition-colors "
            + ACCENT_RING
            + (
                " bg-emerald-50 dark:bg-emerald-500/10 text-emerald-700 dark:text-emerald-300"
                if copied
                else " bg-red-50 dark:bg-red-500/10 text-red-700 dark:text-red-300"
                if problem
                else " text-zinc-500 dark:text-zinc-400 hover:bg-zinc-950/5 dark:hover:bg-white/10 "
                "hover:text-zinc-900 dark:hover:text-zinc-100"
            ),
        ),
        span("Copied" if copied else problem or "", role="status", className="sr-only"),
        className="relative shrink-0",
    )


@component
def CodeBlock(
    code: str,
    language: str = "",
    name: str = "",
    marked: Optional[list] = None,
    added: Optional[list] = None,
    removed: Optional[list] = None,
    line_numbers: bool = True,
    prompt: str = "",
    writing: bool = False,
    className: str = "",
):
    """Code, in colour, with a button that copies it::

        CodeBlock(source, language="python", name="app.py", marked=[3])
        CodeBlock("pip install spidder", prompt="$")

    `language` is "python", "javascript", "typescript", "json", "html",
    "css", "sql" or "shell", or a short name such as "py" or "ts". Any other
    shows plain, with its name. `name` is the file's.

    `marked`, `added` and `removed` are lists of line numbers, from 1: lines
    to point at, and a change. Copy leaves the removed ones out.
    `line_numbers=False` hides the numbers, which are never copied.

    `prompt="$"` shows commands to type: a slim box with no header, and the
    prompt before each line, which is not copied either.

    `writing=True` is for code still arriving: a caret follows it, and the
    Copy button waits for the end.

    Long lines scroll sideways. `className` goes on the box: give it a
    `max-h-96` and the code scrolls inside it."""
    shown = CODE_LANGUAGES.get(language.lower(), language)
    text = code.strip("\n")
    lines = code_lines(text, "Shell" if prompt else shown)
    gone = removed or []
    kept = "\n".join([line for i, line in enumerate(text.split("\n"), 1) if i not in gone])
    return div(
        div(
            Icon("file", size="sm", className="shrink-0 text-zinc-500 dark:text-zinc-400") if name else None,
            span(name, className="truncate font-medium text-zinc-900 dark:text-zinc-100") if name else None,
            span(shown or "Code", className="shrink-0 text-zinc-500 dark:text-zinc-400") if shown or not name else None,
            span(className="flex-1"),
            span(
                span(className="size-1.5 animate-pulse rounded-full bg-emerald-500 motion-reduce:animate-none"),
                "Writing…",
                className="flex items-center gap-2 pr-2.5 text-zinc-500 dark:text-zinc-400",
            )
            if writing
            else CodeCopy(kept),
            className="flex h-11 shrink-0 items-center gap-2 border-b border-zinc-950/10 dark:border-white/10 pl-4 pr-1.5 text-[13px]",
        )
        if not prompt
        else None,
        pre(
            # As wide as its longest line, so a marked line is coloured to the end.
            span(
                [
                    span(
                        span(
                            prompt or i,
                            aria_hidden="true",
                            className="shrink-0 select-none pr-4 text-right text-zinc-600 dark:text-zinc-400 "
                            + ("" if prompt else "min-w-10" if len(lines) < 100 else "min-w-13"),
                        )
                        if prompt or line_numbers
                        else None,
                        span(
                            "Added: " if i in (added or []) else "Removed: " if i in gone else "Marked: ",
                            className="sr-only select-none",
                        )
                        if i in (added or []) or i in gone or i in (marked or [])
                        else None,
                        span(
                            [
                                span(
                                    word,
                                    key=at,
                                    className="italic text-zinc-600 dark:text-zinc-400"
                                    if kind == "c"
                                    else "text-emerald-700 dark:text-emerald-300"
                                    if kind == "s"
                                    else "text-pink-700 dark:text-pink-300"
                                    if kind == "k"
                                    else "text-blue-700 dark:text-blue-300"
                                    if kind == "f"
                                    else "text-amber-800 dark:text-amber-300"
                                    if kind == "n"
                                    else "",
                                )
                                for at, (kind, word) in enumerate(line)
                            ]
                            if line
                            else "" if writing and i == len(lines) else "\n",
                            span(
                                aria_hidden="true",
                                className="ml-0.5 inline-block h-4 w-2 translate-y-[3px] animate-pulse rounded-[2px] bg-accent motion-reduce:animate-none",
                            )
                            if writing and i == len(lines)
                            else None,
                        ),
                        key=i,
                        className="flex border-l-2 pr-4 "
                        + ("pl-3.5 " if prompt or not line_numbers else "")
                        + (
                            "border-emerald-600 dark:border-emerald-400 bg-emerald-100/60 dark:bg-emerald-500/15"
                            if i in (added or [])
                            else "border-red-600 dark:border-red-400 bg-red-100/60 dark:bg-red-500/15"
                            if i in gone
                            else "border-accent bg-accent/5 dark:bg-accent/10"
                            if i in (marked or [])
                            else "border-transparent"
                        ),
                    )
                    for i, line in enumerate(lines, 1)
                ],
                className="block w-max min-w-full",
            ),
            tabindex="0",
            role="group",
            aria_label=name or (f"{shown} code" if shown else "Command" if prompt else "Code"),
            className="min-h-0 min-w-0 flex-1 overflow-auto font-mono text-[13px] leading-6 text-zinc-900 dark:text-zinc-100 "
            "focus-visible:outline-3 focus-visible:-outline-offset-3 focus-visible:outline-accent/50 "
            + ("py-2.5" if prompt else "py-3"),
        ),
        div(CodeCopy(kept), className="shrink-0 p-1.5") if prompt else None,
        className=merge_classes(
            "relative w-full min-w-0 overflow-hidden rounded-xl bg-zinc-50 dark:bg-zinc-900 text-left ring-1 ring-zinc-950/10 dark:ring-white/10 "
            "forced-colors:border "
            + ("flex items-start" if prompt else "flex flex-col"),
            className,
        ),
    )
