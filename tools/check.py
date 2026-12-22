"""Check the repository the way CI does. Run it before you open a pull request.

    python tools/check.py

It needs spidder installed (`pip install spidder`) and checks that:

1. every component has a preview in previews/ and a place on the playground;
2. every file imports as plain Python;
3. the playground compiles, as files (`spidder dev`) and as a release build;
4. the bundle, the one file spidder ships as spidder.ui, builds and compiles.

Standard library only.
"""

from __future__ import annotations

import importlib.util
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build" / "check"

sys.path.insert(0, str(ROOT / "tools"))
import bundle  # noqa: E402

failures: list[str] = []


def step(title: str) -> None:
    print(f"\n{title}")


def ok(message: str) -> None:
    print(f"  ok    {message}")


def fail(message: str) -> None:
    print(f"  FAIL  {message}")
    failures.append(message)


def compile_file(spidder: str, entry: Path, out: Path, *flags: str) -> bool:
    result = subprocess.run(
        [spidder, str(entry), "--out-dir", str(out), *flags], cwd=entry.parent, capture_output=True, text=True
    )
    if result.returncode != 0:
        fail(f"{entry.relative_to(ROOT)} does not compile{' (' + ' '.join(flags) + ')' if flags else ''}:")
        print((result.stderr or result.stdout).rstrip())
        return False
    return True


def main() -> int:
    spidder = shutil.which("spidder")
    if spidder is None:
        print("error: spidder is not installed. Run: pip install spidder", file=sys.stderr)
        return 1
    version = subprocess.run([spidder, "--version"], capture_output=True, text=True).stdout.strip()
    print(f"Checking with {version}")

    step("1. Every component has a preview and a place on the playground")
    playground = (ROOT / "playground.py").read_text()
    listed = (ROOT / "components" / "__init__.py").read_text()
    for name in sorted(p.stem for p in (ROOT / "components").glob("*.py") if p.stem != "__init__"):
        source = (ROOT / "components" / f"{name}.py").read_text()
        # A component named with a leading _ is a part of another, not one
        # of the library's own: it needs no preview or listing.
        for component in re.findall(r"^@component\s*\ndef ([A-Za-z]\w*)", source, re.M):
            preview = ROOT / "previews" / f"{name}.py"
            if not preview.is_file():
                fail(f"{component} has no preview: add previews/{name}.py")
            elif f"from previews.{name} import" not in playground or f'"file": "{name}"' not in playground:
                fail(f"{component} is not on the playground: import its preview in playground.py and add it to PAGES")
            elif not re.search(rf"\b{component}\b", listed.split("Components:", 1)[-1].split("\n\n", 1)[0]):
                fail(f"{component} is not in the list of components in components/__init__.py")
            else:
                ok(component)

    step("2. Every file imports as plain Python")
    sys.path.insert(0, str(ROOT))
    before = len(failures)
    for folder in ("components", "previews"):
        for path in sorted((ROOT / folder).glob("*.py")):
            module = f"{folder}.{path.stem}" if path.stem != "__init__" else folder
            try:
                importlib.import_module(module)
            except Exception as err:  # noqa: BLE001 - any failure is the report
                fail(f"{folder}/{path.name}: {type(err).__name__}: {err}")
    if len(failures) == before:
        ok("components/ and previews/")

    step("3. The playground compiles")
    shutil.rmtree(BUILD, ignore_errors=True)
    if compile_file(spidder, ROOT / "playground.py", BUILD / "dev"):
        ok("as files, the way spidder dev serves it")
    if compile_file(spidder, ROOT / "playground.py", BUILD / "release", "--release"):
        ok("as a release build")

    step("4. The bundle builds and compiles as spidder.ui")
    try:
        text = bundle.bundle()
    except bundle.BundleError as err:
        fail(f"tools/bundle.py: {err}")
    else:
        folder = BUILD / "bundle"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "ui.py").write_text(text)
        names = re.findall(r"^@component\s*\ndef (\w+)", text, re.M)
        spec = importlib.util.spec_from_file_location("bundled_ui", folder / "ui.py")
        try:
            spec.loader.exec_module(importlib.util.module_from_spec(spec))
        except Exception as err:  # noqa: BLE001
            fail(f"the bundle does not import as Python: {type(err).__name__}: {err}")
        # Importing from a file compiles all of it, so one import checks every component.
        (folder / "app.py").write_text(
            "from spidder import component, div\n"
            f"from ui import {', '.join(names)}\n\n\n"
            "@component\n"
            "def App():\n"
            '    return div("Every component compiled.")\n'
        )
        if compile_file(spidder, folder / "app.py", folder / "out"):
            ok(f"{len(names)} components in one file")

    print()
    if failures:
        print(f"{len(failures)} problem(s) found.")
        return 1
    print("All checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
