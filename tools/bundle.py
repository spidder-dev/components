"""Join components/ into one file: the spidder.ui module spidder ships.

    python tools/bundle.py                     writes build/ui.py
    python tools/bundle.py --out PATH          writes PATH

The compiler takes its library as one module, so this writes the files in
components/ as one: the docstring of components/__init__.py, one import of
each name the files take from `spidder`, `typing`, `datetime`, `json`, `re` and
`urllib.parse`, the constants,
then the components, in the order of ORDER below. Imports between the files
(`from .icon import Icon`) are dropped, since everything is in one file.

It stops with a message, and writes nothing, if a file is not in ORDER, if
two files define the same name, or if a file imports something it cannot
carry over. Standard library only.
"""

from __future__ import annotations

import argparse
import ast
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMPONENTS = ROOT / "components"

# The order of the files in the bundle. A new component goes here too.
ORDER = [
    "styles",
    "icon",
    "spinner",
    "skeleton",
    "progress",
    "button",
    "badge",
    "avatar",
    "image",
    "card",
    "stack",
    "page",
    "text_field",
    "textarea",
    "checkbox",
    "radio_group",
    "switch",
    "slider",
    "select",
    "combobox",
    "multi_select",
    "tabs",
    "alert",
    "toast",
    "tooltip",
    "theme_toggle",
    "async_view",
    "dialog",
    "date_picker",
    "date_range_picker",
    "drawer",
    "accordion",
    "menu",
    "pagination",
    "breadcrumbs",
    "stepper",
    "sidebar",
    "table",
    "chart_cell",
    "data_table",
    "virtual_list",
    "charts",
    "data_chart",
    "code_block",
    "markdown",
    "file_picker",
    "chat",
    "audio_player",
    "video_player",
]

# The modules a component may import from, besides the other files here.
ALLOWED = {"__future__", "typing", "spidder", "datetime", "json", "re", "urllib.parse"}


class BundleError(Exception):
    pass


def with_comments(lines: list[str], node: ast.stmt) -> str:
    """A statement's source, with the comment lines right above it."""
    first = (node.decorator_list[0] if getattr(node, "decorator_list", None) else node).lineno - 1
    while first > 0 and lines[first - 1].lstrip().startswith("#"):
        first -= 1
    return "\n".join(lines[first : node.end_lineno])


def is_docstring(node: ast.stmt) -> bool:
    return isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str)


def bundle(otherwise: str = "an unknown commit") -> str:
    """The bundle's text. `otherwise` names it in its header outside a git checkout."""
    found = sorted(path.stem for path in COMPONENTS.glob("*.py") if path.stem != "__init__")
    missing = [name for name in found if name not in ORDER]
    if missing:
        raise BundleError(
            f"components/{missing[0]}.py is not in ORDER in tools/bundle.py: add it there, "
            "after the files it imports from"
        )
    gone = [name for name in ORDER if name not in found]
    if gone:
        raise BundleError(f"ORDER in tools/bundle.py lists {gone[0]}, but there is no components/{gone[0]}.py")

    init = (COMPONENTS / "__init__.py").read_text()
    init_tree = ast.parse(init)
    if not init_tree.body or not is_docstring(init_tree.body[0]):
        raise BundleError("components/__init__.py must start with the library's docstring")
    docstring = ast.get_source_segment(init, init_tree.body[0])

    spidder: list[str] = []
    typing: list[str] = []
    datetime: list[str] = []
    json: list[str] = []
    re: list[str] = []
    urllib: list[str] = []
    constants: list[str] = []
    definitions: list[str] = []
    defined: dict[str, str] = {}

    for name in ORDER:
        path = COMPONENTS / f"{name}.py"
        shown = f"components/{name}.py"
        source = path.read_text()
        lines = source.split("\n")
        try:
            tree = ast.parse(source, shown)
        except SyntaxError as err:
            raise BundleError(f"{shown}:{err.lineno}: {err.msg}") from None

        def define(node: ast.stmt, names: list[str]) -> None:
            for defined_name in names:
                if defined_name in defined:
                    raise BundleError(
                        f"{shown}:{node.lineno}: {defined_name} is already defined in {defined[defined_name]}; "
                        "in spidder.ui every name is shared, so pick another"
                    )
                defined[defined_name] = shown

        for index, node in enumerate(tree.body):
            if index == 0 and is_docstring(node):
                continue
            if isinstance(node, ast.ImportFrom):
                if node.level > 0:
                    target = (node.module or "").split(".")[0]
                    if node.level > 1 or target not in ORDER:
                        raise BundleError(f"{shown}:{node.lineno}: import from another file in components/, as from .icon import Icon")
                    if ORDER.index(target) > ORDER.index(name):
                        raise BundleError(f"{shown}:{node.lineno}: {target} comes after {name} in ORDER; move {name} below it")
                    continue
                if node.module not in ALLOWED:
                    raise BundleError(
                        f"{shown}:{node.lineno}: components can import from spidder, typing, datetime, json, re, urllib.parse and each other, "
                        f"not from {node.module}"
                    )
                into = {"spidder": spidder, "typing": typing, "datetime": datetime, "json": json, "re": re, "urllib.parse": urllib}.get(node.module)
                for alias in node.names:
                    if alias.asname:
                        raise BundleError(f"{shown}:{node.lineno}: import {alias.name} without `as`")
                    if into is not None and alias.name not in into:
                        into.append(alias.name)
                continue
            if isinstance(node, ast.Import):
                raise BundleError(f"{shown}:{node.lineno}: use `from ... import ...`")
            if isinstance(node, (ast.Assign, ast.AnnAssign)):
                targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                define(node, [target.id for target in targets if isinstance(target, ast.Name)])
                constants.append(with_comments(lines, node))
            elif isinstance(node, ast.FunctionDef):
                define(node, [node.name])
                definitions.append(with_comments(lines, node))
            else:
                raise BundleError(f"{shown}:{node.lineno}: only constants, components and helpers go in a component file")

    # `after` and `merge_classes` first, then the rest in alphabetical order.
    first = [n for n in ("after", "merge_classes") if n in spidder]
    spidder_sorted = first + sorted(n for n in spidder if n not in first)

    out = [comment_header(otherwise), docstring, "", "from __future__ import annotations", ""]
    if datetime:
        out += [f"from datetime import {', '.join(sorted(datetime))}", ""]
    if typing:
        out += [f"from typing import {', '.join(sorted(typing))}", ""]
    if json:
        out += [f"from json import {', '.join(sorted(json))}", ""]
    if re:
        out += [f"from re import {', '.join(sorted(re))}", ""]
    if urllib:
        out += [f"from urllib.parse import {', '.join(sorted(urllib))}", ""]
    out += ["from spidder import ("] + [f"    {n}," for n in spidder_sorted] + [")", ""]
    for constant in constants:
        out += [constant, ""]
    for definition in definitions:
        out += ["", definition, ""]
    return "\n".join(out).rstrip() + "\n"


def comment_header(otherwise: str) -> str:
    """The commit it was made from (spidder's tools read it), or `otherwise`
    outside a git checkout, as when a wheel is built from the sdist."""
    def git(*args: str) -> str:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()

    try:
        made_from = git("rev-parse", "--short", "HEAD")
        if git("status", "--porcelain", "--", "components"):
            made_from += "-dirty"
    except (OSError, subprocess.CalledProcessError):
        made_from = otherwise
    return (
        f"# Generated from https://github.com/spidder-dev/components ({made_from})\n"
        "# by its tools/bundle.py. Change the components there, not here: this\n"
        "# file is made from them."
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--out", type=Path, default=ROOT / "build" / "ui.py", help="where to write it (build/ui.py)")
    args = parser.parse_args()
    try:
        text = bundle()
    except BundleError as err:
        print(f"error: {err}", file=sys.stderr)
        return 1
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(text)
    print(f"Wrote {args.out} ({len(ORDER)} files, {text.count('@component')} components)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
