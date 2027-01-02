# Contributing to spidder-ui

Thanks for wanting to help. This guide has two parts: **the rules**, which say how work is picked up and reviewed, and **the technical guide**, which explains how a component is put together. Read the rules first: a pull request that doesn't follow them is closed without review, however good the code is.

Everyone taking part follows the [Code of Conduct](CODE_OF_CONDUCT.md).

## The rules

These exist so that no one spends a weekend on work that can't be merged, and so two people never build the same thing.

1. **Every change starts with an issue.** Search the [open and closed issues](https://github.com/spidder-dev/components/issues?q=is%3Aissue) first. If there's none, open one with the right form: a bug, a change to a component, or a new component.
2. **Wait to be assigned.** Comment on the issue that you'd like to work on it, and say in a few lines how you'd go about it. Start once a maintainer has assigned the issue to you, not before. An issue may be declined, need a different approach, or already be someone else's.
3. **Pull requests need an assigned issue.** A pull request must close an issue assigned to its author, with `Closes #123` in its description. One without that is closed without review. An automatic check, `assigned`, enforces this. The only exception is a typo or a broken link in the docs.
4. **One issue at a time.** Hold one assigned issue at a time. Ask for the next once your pull request is merged or closed.
5. **Show progress within 7 days.** Within a week of being assigned, open a draft pull request or post an update on the issue. Otherwise a maintainer may unassign you and offer the issue to someone else. Need longer? Say so on the issue; that's fine.
6. **One issue per pull request, and nothing else in it.** No unrelated fixes, renames or reformatting. They make a change hard to review and are asked to be removed.
7. **Ready means ready.** Before you ask for review, `python tools/check.py` passes and the pull request's checklist is done. Until then, keep the pull request a draft.
8. **Design is decided on the issue.** New props, renamed props and new components are agreed on the issue before any code. The maintainers have the final say on what goes into the library.
9. **Be patient with reviews.** Maintainers review as soon as they can. If a week passes with no reply, one polite reminder on the pull request is fine.

The maintainers are listed in [CODEOWNERS](.github/CODEOWNERS). Questions that aren't bugs or proposals go to [Discussions](https://github.com/spidder-dev/components/discussions) or the [Discord server](https://discord.gg/Gth6aVUfzR), and security problems are reported privately, as [SECURITY.md](SECURITY.md) explains.

### Good issues to start with

Issues labelled [`good first issue`](https://github.com/spidder-dev/components/labels/good%20first%20issue) are small and well described, and [`help wanted`](https://github.com/spidder-dev/components/labels/help%20wanted) marks issues the maintainers would like someone to take. New issues start as `needs triage` until a maintainer has looked at them. Don't ask to be assigned to one before then.

# The technical guide

If something here is unclear, open an issue and ask: that's a bug in this guide.

## Set up

You need Python 3.10 or newer and spidder:

```sh
git clone https://github.com/spidder-dev/components
cd components
python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install spidder
spidder dev                                         # the playground, at http://127.0.0.1:8000
```

Keep `spidder dev` running while you work. Each save recompiles and reloads the page. If something doesn't compile, the page shows the compiler's error, with the file and line.

## How a component is put together

A component is a Python function marked `@component`. It takes props as parameters and returns elements built with spidder's element functions (`div`, `button`, `span` …). `components/badge.py` is a short one to read first, and `components/button.py` a fuller one.

```python
from __future__ import annotations

from spidder import merge_classes, component, span


@component
def Badge(label: str, tone: str = "slate", dot: bool = False, className: str = ""):
    """A small label. ..."""
    return span(..., className=merge_classes("inline-flex items-center ...", className))
```

A component file may import from three places:

- `spidder`: elements and helpers such as `state`, `merge_classes` and `after`.
- `typing`: `Callable` and `Optional`, for props.
- Other files here, relative to this one: `from .icon import Icon`, `from .styles import ACCENT_RING`.

spidder compiles Python ahead of time, so it handles the subset of Python a UI needs, not all of it. Write things the way the existing components do. If the compiler refuses something, its error says why and usually what to write instead.

## Design rules for every component

These are what make the components feel like one library. Reviews check for them.

1. **`className` comes last, and defaults to `""`.** Put it on the element someone would want to restyle, through `merge_classes(ours, className)`. That makes a class the user passes replace ours where they clash, instead of fighting it.
2. **Write Tailwind classes out in full.** Tailwind finds classes by reading the compiled code, so `f"bg-{tone}-100"` never reaches the CSS. Write each case out, as `Badge` does: `"bg-emerald-50 text-emerald-700" if tone == "green" else ...`.
3. **Draw the main colour in the accent.** Use `bg-accent`, `text-accent-ink`, `ring-accent` and the rest, not a fixed colour like `bg-blue-600`. The user picks the accent with one line in `pyproject.toml`. Uncomment `accent` in this repository's `pyproject.toml` to check your change in another colour.
4. **Keyboard and screen readers work.** Interactive elements are real `button`s and `input`s, and take the shared focus ring, `ACCENT_RING` from `styles.py`. Add the ARIA roles and labels a screen reader needs (see `menu.py` and `dialog.py`). Escape closes what opens.
5. **Every colour has a dark partner.** Pages can be dark, so each light colour you set gets a `dark:` class beside it: `bg-white dark:bg-zinc-900`, `text-zinc-500 dark:text-zinc-400`, `ring-zinc-950/10 dark:ring-white/10`. Copy the pairs the other components use, and try your change with the playground's theme button in the header.
6. **Movement stops when asked.** Anything that slides, spins, scales or sweeps has a `motion-reduce:` class that turns it off for people who ask their system to reduce motion. A short colour fade on hover is fine as it is.
7. **Props are a promise.** Apps use these names. Add new props with a default, so existing calls keep working. Never rename or remove one in an ordinary change; open an issue first.
8. **Write a docstring.** It goes at the top of the component, says what each prop does, and lists the accepted values for string props like `variant` or `tone`.

## Changing a component

Once the issue is assigned to you:

1. Make a branch, named after the issue: `git switch -c 42-badge-sizes`.
2. Edit the component's file in `components/`.
3. Show the change in its preview in `previews/`, if it adds something: a new variant gets a button in the preview.
4. Run the checks: `python tools/check.py`.
5. Open a pull request, with `Closes #42` in its description. Say what changed and why, and add a screenshot if it looks different: before and after, if it changes something already there.

Keep commit messages short and in the imperative, as the history does: "Add sizes to Badge", not "added sizes".

## Adding a component

Once its issue is assigned to you, take `Badge` as the pattern. Say the new component is called `Kbd`:

1. **`components/kbd.py`** holds the component, following the rules above.
2. **`previews/kbd.py`** holds a `KbdDemo` component that shows its variants. It imports with `from components.kbd import Kbd`.
3. **`tools/bundle.py`**: add `"kbd"` to `ORDER`, after every file it imports from.
4. **`playground.py`**: import `KbdDemo`, add `{"title": "Kbd", "file": "kbd"}` to `PAGES`, and add a `Preview("Kbd", "kbd", children=[KbdDemo()])` line.
5. **`components/__init__.py`**: add `Kbd` to the list of components in its docstring. That docstring is what people see for `spidder.ui` in their editor.
6. **`python tools/check.py`**: it tells you if any of the above is missing.

Every name across `components/` ends up in one module, `spidder_ui` (which apps also import as `spidder.ui`). So a new component, constant or helper needs a name no other file uses; the bundler stops if two clash.

A new component starts, like any change, with an issue (use the new component form) assigned to you. Its props are agreed there before you build it.

## The checks

`python tools/check.py` runs what CI runs:

1. every component has a preview and a place on the playground;
2. every file imports as plain Python;
3. the playground compiles, both as `spidder dev` serves it and as a release build;
4. `tools/bundle.py` joins `components/` into one file, and that file compiles. That file is what spidder ships.

CI runs them twice: with the newest spidder on PyPI, and with the oldest versions `pyproject.toml` promises, spidder 0.24.12 on Python 3.10. A change that works only on newer ones fails the second run. If your change needs something only spidder's unreleased main line has, say so in the pull request.

CI also runs `ruff check`, for undefined names, unused imports and syntax errors (`pipx run ruff check` runs it locally), and checks that the built wheel holds every component.

And it checks accessibility, over the playground in Chrome, once light and once dark: axe-core finds nothing against WCAG 2.2 A and AA and its best practices, every id is used once and every `aria-labelledby`, `aria-describedby`, `aria-controls`, `aria-activedescendant` and label `for` finds its element, every stop of the Tab key shows its focus, and the page fits 320 px without scrolling sideways. To run it locally (it needs Node and Chrome; set `CHROME_PATH` if Chrome isn't at `/usr/bin/google-chrome`):

```sh
spidder build --out-dir build/a11y
npm ci --prefix tools/a11y
node tools/a11y/check.mjs build/a11y
node tools/a11y/check.mjs build/a11y dark
```

It can't hear what a screen reader says, or try each component's arrow keys, so a new component still needs a try with the keyboard alone.

## What happens after merging

A merged change reaches people with the next release of spidder-ui on PyPI, which the maintainers make (see [Releasing](#releasing)). The docs page for each component, on spidder's website, is updated by the maintainers. You don't need to write it, but a pull request that adds a prop should say what the prop does. A change worth a line in [CHANGELOG.md](CHANGELOG.md) can add it under `Unreleased`.

## Releasing

For maintainers:

1. Set the new version in `pyproject.toml`, and turn `Unreleased` in `CHANGELOG.md` into that version.
2. If the components now need a newer spidder, raise `spidder>=` in `pyproject.toml` to match.
3. Merge to `main`. That publishes it.

Once `check` passes on `main`, `.github/workflows/release.yml` sees a version with no `vX.Y.Z` tag. It runs the checks, builds the package, checks the wheel, and publishes it to PyPI with trusted publishing (no token is stored). Then it creates the tag and the GitHub release, with the version's CHANGELOG section as the notes. A merge that leaves the version alone publishes nothing, and a release without its CHANGELOG section fails before publishing. spidder's next release then refreshes the copy built into the compiler.

## License

By contributing, you agree that your work is released under this repository's [MIT license](LICENSE).
