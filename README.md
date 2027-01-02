<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/spidder-dev/components/main/.github/assets/logo-dark.svg">
    <img alt="spidder" src="https://raw.githubusercontent.com/spidder-dev/components/main/.github/assets/logo-light.svg" width="400">
  </picture>
</p>

<h3 align="center">spidder-ui: the components of spidder, written in Python</h3>

<p align="center">
  Forty-two components, from <code>Button</code> to <code>Table</code> and <code>DatePicker</code>, for apps built with
  <a href="https://pypi.org/project/spidder/">spidder</a>, the Python frontend framework that compiles Python into web UIs.
</p>

<p align="center">
  <a href="https://pypi.org/project/spidder-ui/"><img alt="PyPI" src="https://img.shields.io/pypi/v/spidder-ui?color=E40C1C&label=spidder-ui"></a>
  <a href="https://github.com/spidder-dev/components/actions/workflows/check.yml"><img alt="Checks" src="https://github.com/spidder-dev/components/actions/workflows/check.yml/badge.svg"></a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-0B0B0D">
  <a href="https://github.com/spidder-dev/components/blob/main/LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-0B0B0D"></a>
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="#the-components">Components</a> ·
  <a href="#make-them-yours">Make them yours</a> ·
  <a href="#contributing">Contributing</a> ·
  <a href="https://github.com/spidder-dev/components/blob/main/CHANGELOG.md">Changelog</a>
</p>

<p align="center">
  <img alt="A form, a team table with avatars and status badges, tabs, an alert and a progress bar, all spidder-ui components" src="https://raw.githubusercontent.com/spidder-dev/components/main/.github/assets/showcase.png" width="820">
</p>

<p align="center"><sub>Real components, compiled by spidder: <a href="https://github.com/spidder-dev/components/blob/main/.github/assets/showcase.py">the code behind this picture</a>.</sub></p>

## Why spidder-ui

- **Python all the way down.** The components are written in the same Python your app is written in. Reading one, or changing it, needs no JavaScript, no Node and no build tools.
- **Built for keyboards and screen readers.** Interactive components are real buttons and inputs, with focus rings and ARIA labels. Menus and dialogs work with the arrow keys and Escape.
- **Still when asked.** Components that slide, spin or shimmer stop when someone's system asks for reduced motion.
- **Yours to restyle.** One accent colour restyles the whole library, and every component takes `className=` for the rest.
- **Small in production.** A release build ships only the components your app uses, and only the parts of spidder's runtime they need.

## Quick start

`pip install spidder` installs the components too:

```sh
pip install spidder
```

Then import them from `spidder.ui`:

```python
from spidder import component, state
from spidder.ui import Button, Card, Stack, Switch, TextField


@component
def Signup():
    email, set_email = state("")
    updates, set_updates = state(True)

    return Card(
        "Join the beta",
        Stack(
            TextField(email, on_input=set_email, label="Email", icon="mail"),
            Switch(updates, on_change=set_updates, label="Send me updates"),
            Button("Sign up", disabled=email == ""),
        ),
        icon="mail",
    )
```

A component's content goes by position, after its own arguments, as an element's children do: `Card("Join the beta", Stack(...))`. `children=[...]` works too.

```sh
spidder dev app.py      # serves it at http://127.0.0.1:8000, and reloads as you save
```

## The components

| | |
|---|---|
| **Actions** | `Button` (six variants, icons, three sizes and a loading state) · `Menu` (a button that opens a list of actions, driven by the keyboard) · `Tooltip` · `ThemeToggle` (a button that turns the page dark, and light again) |
| **Forms** | `TextField` · `Textarea` · `Select` · `Combobox` (type to find an option) · `MultiSelect` (pick several, as chips or pills, with search, select all and a limit) · `Checkbox` · `RadioGroup` · `Switch` · `Slider` · `DatePicker` (a calendar, driven by the keyboard) · `DateRangePicker` (a first and a last day, with named ranges such as "Last 30 days") |
| **Layout** | `Sidebar` (an app's pages down the side: sections, counts, pages inside pages and who is signed in; it folds to icons, and slides over on a phone) · `Page` (a whole page that looks finished with no classes: the title, a readable column, even spacing, and plain text and lists given a finished look) · `Card` · `Stack` · `Tabs` · `Breadcrumbs` (where a page is and the way back up, folding to fit) · `Stepper` (where someone is in a task with several steps, across or down the page) · `Accordion` · `Dialog` (a modal window that keeps focus inside it) · `Drawer` (a panel from the edge of the screen) · `DrawerFooter` |
| **Code** | `CodeBlock` (code in colour, with line numbers, marked and changed lines, and a button that copies it) · `Markdown` (an AI's answer or a note, with tables, lists, links and code, safe with text you did not write, and steady while it is still arriving) · `Chat` (questions and answers written as you watch, with stop, try again, copy, ratings, files and suggestions) |
| **Files** | `FilePicker` (one file, chosen or dropped, shown with its picture) · `MultiFilePicker` (several, as a list or a photo grid, with type, size and count limits and upload progress) · `FileThumbnail` |
| **Data** | `Table` (sortable columns, avatars, badges and your own formats in cells, or your own elements with `cell=`) · `TableCell` · `DataTable` (rows that stay on your server, a page at a time, however many there are, with sorting, search, filters, totals, small charts in cells, a CSV download, rows to pick and buttons for what to do with them, a button to hide columns, and what is showing kept in the page's link) · `DataChart` (a bar chart of the same rows, added up on your server: pressing a bar shows its rows in the table, and the bars follow the search and the filters) · `ChartCell` (a line, bars or progress in a table's cell) · `VirtualList` (a long list that builds only the rows in view, so 5,000 rows cost what a screenful does) · `BarChart` (upright or across, stacked or side by side, with bars people can press to see what is behind them), `LineChart` and `AreaChart` (drawn by Python with no chart library, with tooltips, arrow keys and a table of their numbers) · `Stat` (a number, its change and its trend) · `Sparkline` · `SegmentedBar` and `Donut` (how a whole splits, with every part's share and amount) · `Histogram` · `Waterfall` · `FunnelChart` · `GoalBars` · `ScatterChart` · `Heatmap` (a calendar, or any grid) · `Pagination` · `Badge` · `Avatar` · `Icon` (57 icons) |
| **Media** | `Image` (a placeholder while it loads, a fade in, and a fallback if it can't be loaded) · `AudioPlayer` (play, seek and mute, for one sound or a playlist) · `VideoPlayer` (its own controls over the video, chapters, captions and keyboard control) |
| **Feedback** | `Alert` · `Toast` · `Progress` · `Spinner` · `Skeleton` · `AsyncView` (loading, error and retry, for data you fetch) |

Every component's docstring says what each prop does, so your editor shows it as you type. The [`previews/`](https://github.com/spidder-dev/components/tree/main/previews) folder has a small app for each component, showing what it can do.

## Make them yours

Set the accent colour once, in your app's `pyproject.toml`, and every component uses it:

```toml
[tool.spidder]
accent = "blue-600"      # a Tailwind colour, or any CSS colour: "#16a34a"
```

For anything else, pass `className=`. Where your class sets what the component sets, yours wins, and the rest are added:

```python
Button("Save", className="bg-emerald-600 rounded-full")    # a green pill
```

### Dark mode

Every component has a dark look. Pages start light; `theme` under `[tool.spidder]` changes that:

```toml
[tool.spidder]
theme = "auto"      # "light" (the default), "dark", or "auto" to follow the visitor's system
```

To let visitors choose, put a `ThemeToggle()` in your header. It remembers their choice for their next visit. Give your own elements a dark look with Tailwind's `dark:` classes, `div["bg-white dark:bg-zinc-950"]`; the components look their best on a `zinc-950` page. In dark, the accent you set stays the same colour, and the default near-black accent turns near-white. Dark mode needs spidder 0.22.1 or newer.

## Versions

`spidder --version` names the spidder-ui version your app compiles against. To get newer components without waiting for a new spidder:

```sh
pip install -U spidder-ui
```

Apps import the components as `spidder.ui` or `spidder_ui`; both are the same module. spidder-ui 0.15.5 needs spidder 0.23.4 or newer; to upgrade both, `pip install -U spidder spidder-ui`. What changed in each release is in the [changelog](https://github.com/spidder-dev/components/blob/main/CHANGELOG.md).

## Contributing

Fixes, new variants and new components are welcome. **The rule that matters most: start from an issue, and start work only once a maintainer has assigned it to you.** A pull request without an assigned issue is closed without review. The [contributing guide](https://github.com/spidder-dev/components/blob/main/CONTRIBUTING.md) has all the rules, then explains how a component is put together.

Working on a component needs nothing but Python and spidder:

```sh
git clone https://github.com/spidder-dev/components
cd components
python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install spidder
spidder dev                                         # every component, at http://127.0.0.1:8000
```

| Path | What it is |
|---|---|
| `components/` | One file per component: `button.py`, `dialog.py` and so on. `styles.py` holds the classes several of them share. |
| `previews/` | One preview app per component, showing what it can do. |
| `playground.py` | The page `spidder dev` serves: every preview, with a menu. |
| `tools/check.py` | The checks CI runs. Run it before you open a pull request. |
| `tools/bundle.py` | Joins `components/` into one module, the `spidder_ui/__init__.py` the package ships. |

### How a change reaches people

1. A pull request is checked by CI and reviewed by a maintainer.
2. The maintainers release a new spidder-ui to PyPI. `pip install -U spidder-ui` gets it, and so does `pip install spidder` for new installs.
3. spidder's next release also refreshes the copy built into the compiler, which it uses only when the package isn't installed.

## Community

- **Chat with us:** [Discord](https://discord.gg/Gth6aVUfzR), for questions, help and what you're building.
- **Questions and ideas:** [Discussions](https://github.com/spidder-dev/components/discussions).
- **Bugs and proposals:** [issues](https://github.com/spidder-dev/components/issues/new/choose), through the forms there.
- **Security problems:** report them privately, as [SECURITY.md](https://github.com/spidder-dev/components/blob/main/SECURITY.md) explains.
- Everyone taking part follows the [Code of Conduct](https://github.com/spidder-dev/components/blob/main/CODE_OF_CONDUCT.md).

## License

[MIT](https://github.com/spidder-dev/components/blob/main/LICENSE).
