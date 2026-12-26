# Changelog

What changed in each release of spidder-ui on
[PyPI](https://pypi.org/project/spidder-ui/). `pip install -U spidder-ui`
gets the newest.

## 0.15.5

Charts and a `DataTable` that work together: people press a bar to see the
rows behind it. No app needs to change. Needs spidder 0.23.4 or newer, and
`DataChart` needs 0.23.8 on your server.

### Added

- **`DataChart`: charts that go with a `DataTable`.** Pressing a bar shows its
  rows in the table, and the bars follow the table's search and filters. Give
  both the same address, and the table `link=True`:

      DataChart("/api/orders", x="status", y="total", label="Sales by status")
      DataChart("/api/orders", x="date", by="month", y="total", label="Sales by month")
      DataTable("/api/orders", link=True, columns=[
          {"key": "status", "filter": ["Open", "Paid", "Late"]},
          {"key": "date", "filter": True},
      ])

  The server adds up the bars, however many rows there are, so the browser
  gets only the sums. What is picked is a filter in the page's link: Back, a
  refresh and a copied link keep it. It needs spidder 0.23.8 on your server,
  where nothing else changes.
- **A `DataTable` filter that only a chart sets:** `"filter": "chart"`, for a
  text column with too many values to list, such as a customer.
- `DataTable` calls `on_act` with the rows one of its `actions` was for, once
  it has worked, to load again whatever else on the page shows them.
- **Bars that people can press.** `BarChart` takes `on_pick`, which is given
  the list of what is picked, and `picked`, that list, to show the rows
  behind a bar, say:

      cities, set_cities = state([])

      BarChart(rows, x="city", y="sales", picked=cities, on_pick=set_cities)

  The other bars fade. Pressing the picked bar again, or the Clear button,
  gives an empty list. The bars are then buttons, for the keyboard and for
  screen readers on a phone too.
- `BarChart` takes a `title`, shown above the bars in line with the buttons.

### Fixed

- The buttons above a `DataTable` stay on one line when there is room for
  them: the search box now gives way.

## 0.15.4

People can hide the columns of a `DataTable` that they don't need. No app
needs to change. Needs spidder 0.23.4 or newer, and leaving hidden columns
out of a search and a file needs 0.23.7 on your server.

### Added

- **Hide columns in a `DataTable`.** `hide_columns=True` puts a Columns
  button above the rows, for people to show only the columns they need, and
  a column's `"hidden"` starts it hidden:

      DataTable("/api/sales", hide_columns=True, columns=[
          {"key": "email", "hidden": True},
      ])

  Showing or hiding one asks the server for nothing. With `link=True` the
  page's link keeps the choice, as `?hide=email,phone`. The last column can't
  be hidden, and a filter on a hidden one goes on. Without `hide_columns`, a
  column with `"hidden": True` never shows, and `cell` still has its value.

  With spidder 0.23.7 on your server, the search skips hidden columns and the
  downloaded file leaves them out; an older one searches and sends them all.
  Hiding is not a lock: for what someone must not see, leave the column out
  of `table_route`.

### Changed

- In a `DataTable`'s link, the filter of a column called `hide` is now
  `filter.hide`, as `hide` is a word of the table's own.

## 0.15.3

People can pick rows in a `DataTable` and act on all of them with one button.
No app needs to change. Needs spidder 0.23.4 or newer, and picking rows needs
0.23.6 on your server.

### Added

- **Pick rows in a `DataTable` and act on them all at once.** `pick` puts a
  box to tick in each row, and `actions` the buttons for the picked rows:

      DataTable("/api/orders", pick="order", actions={
          "Mark as paid": "/api/orders/paid",
          "Delete": {"url": "/api/orders/delete", "confirm": "Delete these orders?"},
      })

  `pick` is the column that tells the rows apart, and a button sends its
  values to your route as a list: `def paid(picked: list[str])`. Then the
  rows load again, and the table says what was done. If your route refuses,
  its reason shows and the rows stay picked. `confirm` asks first. Rows stay
  picked on the other pages and through a search or a filter, and "Pick all
  312" picks every row that matches. `on_pick` gives your app the list. On
  your server it needs spidder 0.23.6, whose `table_route` checks that no two
  rows have the same value in that column.

### Changed

- An app with a `Table` is a little smaller, and no longer carries what only
  `DataTable` uses.

## 0.15.2

A `DataTable` can keep what it is showing in the page's link, and charts are
fixed on phones, with the keyboard and in dark mode. No app needs to change.
Needs spidder 0.23.4 or newer.

### Added

- **`DataTable(link=True)` keeps what is showing in the page's link**: the
  sorting, the search, the filters and the page.

      DataTable("/api/orders", search=True, link=True)
      # /orders?status=Open,Late&total=500..&sort=total&dir=desc&page=2

  A refresh keeps it, the Back button undoes one change at a time, and
  someone who opens a copied link sees the same rows. Anything else in the
  link stays. For two tables on one page, give one a name: `link="orders"`
  writes `orders.sort=total`. What makes no sense in a link is left out, and
  if the server refuses the rest, the table says why, with a button to start
  over. It is off unless you ask for it.

### Fixed

- **Charts keep a tapped value on a phone** (#154): it disappeared a few
  milliseconds after the tap. Now it stays until a tap elsewhere, in every
  chart with a tooltip: `BarChart`, `LineChart`, `AreaChart`, `Histogram`,
  `Waterfall`, `FunnelChart`, `GoalBars`, `ScatterChart` and `Heatmap`.
- **Charts show a ring when they have keyboard focus** (#156): its classes
  were there, but another one stopped it from being drawn. A click or a tap
  shows no ring, as before.
- **`Heatmap` and `ScatterChart` mark the active cell or dot in dark mode**
  (#158): its outline was dark on dark. `ScatterChart`'s dots also lose the
  white ring they had on a dark page.
- **Dots on `LineChart`, `AreaChart` and `Sparkline` lose their white ring in
  dark mode** (#160): it is the page's colour now, as in light mode. `Stat`'s
  trend has the same dot.

## 0.15.1

Small charts in a table's cells: a line, bars or progress in each row, beside
the numbers it explains. No app needs to change. Needs spidder 0.23.0 or
newer; a column of lists needs the server's spidder to be 0.23.3 or newer.

### Added

- **Small charts in a table's cells** (#151): give a `DataTable`'s column a
  `"chart"`, and each row draws its own, beside the numbers it explains:

      DataTable("/api/customers", columns=[
          {"key": "sales", "chart": "line", "label": "Last 12 months"},
          {"key": "profit", "chart": "bars"},
          {"key": "stock", "chart": "progress"},
      ])

  `"line"` and `"bars"` draw a list of numbers the row holds, from zero, with
  bars below zero in red. `"progress"` draws one number out of 100, or out of
  the column's `"max"`. Hovering or tapping shows each value, named by the
  column's `"points"` and written by its `"format"`. A column of lists needs
  the server's spidder to be 0.23.3 or newer.
- **`ChartCell`** (#151) draws the same charts in a `Table`, through `cell`:
  `cell=lambda row, key: ChartCell(SALES, row) if key == "sales" else None`.

  An app with a `DataTable` is 3.0 KB larger, gzipped. One with a `Table`
  doesn't change unless it uses `ChartCell`, which adds 3.5 KB.

## 0.15.0

Filters and totals for `DataTable`. People can narrow a table's rows by
column, and see what the rows that match add up to. No app needs to change.
Needs spidder 0.23.0 or newer; the totals need the server's spidder to be
0.23.2 or newer.

### Added

- **Filters for `DataTable`** (#144): give a column a `"filter"`, and a
  Filters button above the rows opens a panel to narrow them by it. A list is
  the choices to turn on and off, with `None` for a missing value. `True`
  gives "from" and "to" for numbers and dates, and Yes and No for a
  true-or-false column:

      DataTable("/api/sales", columns=[
          {"key": "status", "filter": ["Open", "Paid", None]},
          {"key": "total", "filter": True},
          {"key": "date", "filter": True},
      ])

  The server does the filtering, over every row, and `table_route` already
  answers it. The Download button saves what the filters show. An app with a
  `DataTable` is 3.3 KB larger, gzipped; an app without one doesn't change.
- **A totals row in `DataTable`** (#146): when the server's route has
  `totals=["total"]`, new in spidder 0.23.2, the sums show under the rows,
  each in its column's `format`. They are over every row that matches the
  search and the filters, not only the page. There is nothing to turn on in
  the app.

## 0.14.0

Tables of data that stays on your server. `DataTable` shows a pandas
DataFrame of any size, a page at a time, with sorting, a search box and a
Download button. A `Table` column can say how its values look.
Needs spidder 0.23.0 or newer, whose `spidder.server` answers the table.

### Added

- **A `Table` column's `format`** (#135): a function that gives the text to
  show for a value, yours or a lambda, so the same columns look the same in
  every table:

      COLUMNS = [{"key": "share", "label": "Share", "format": lambda value: f"{value:.0%}"}]

- **`DataTable`** (#137): a table of rows that stay on your server. It
  asks for one page at a time, and again when someone sorts or turns the
  page, so a million rows open as fast as fifty. The server is one line with
  spidder's `table_route`, from a pandas DataFrame or a list of dicts:

      # On your server
      table_route(app, "/api/sales", df, columns=["order", "date", "total"])

      # In your app
      DataTable("/api/sales", label="Sales")

  Labels, types and dates come from the server, and `columns=` changes how
  some look, with `Table`'s column dicts. The rows stay while the next ones
  load, an error offers to try again, and a visitor who isn't signed in, or
  isn't allowed, is told so.
- **A search box for `DataTable`** (#139): `search=True` puts one above
  the rows. It looks in the text columns, and asks the server a quarter of a
  second after the last key, rather than at every one.
- **A Download button for `DataTable`** (#141): `download=True` saves
  every row that matches, in the order showing, as a CSV that opens in
  Excel. It sends the table's `headers`, so it works with a sign-in token.
  When there are more rows than the server gives, the button says so:
  "Download first 100,000 rows".

### Changed

- **A missing value in a `Table` shows as "–"**, where it said "None", and
  sorts last either way, where sorting raised a `TypeError` (#135).
- **Needs spidder 0.23.0 or newer** (was 0.22.1), the first that can call a
  column's `format` (#135).
- **A little larger.** Gzipped, an app with a `Table` grows by about 0.4 KB
  of JavaScript. An app without one doesn't change.

## 0.13.0

Dark mode. Every component has a dark look, shown when the page is dark,
and `ThemeToggle` lets a visitor choose. Light looks exactly as before.
Needs spidder 0.22.1 or newer, which makes a page dark with `theme` under
`[tool.spidder]` or `set_theme()`.

### Added

- **A dark look for every component** (#133). Surfaces turn zinc-900 with
  a faint white edge, text light grey, and status colours lighter shades of
  the same hue. The highlighted `Card` and the `beam` `Button` draw their
  beam on dark, `Skeleton` and `Image` shimmer in dark grey, and an
  `Avatar`'s ring takes the page's colour. The components look their best
  on a zinc-950 page: `div["min-h-screen bg-white dark:bg-zinc-950"]`.
  Light is pixel for pixel the same in every playground section.
- **Charts in dark** (#133): each colour has a dark step of the same hue,
  checked on zinc-900 for colour-blind separation and 3:1 contrast. The
  `Heatmap` runs the other way in dark, so low values fade into the page.
- **`ThemeToggle(className="")`** (#133): a button that turns the page
  dark and light again, a moon on a light page and a sun on a dark one.
  Screen readers hear "Dark theme, toggle button", pressed or not. The
  choice is kept for the visitor's next visit. With it, `sun` and `moon`
  icons, 48 in all.

### Changed

- **Needs spidder 0.22.1 or newer** (was 0.20.4): 0.22.0 brought
  `theme()` and `set_theme()`, and 0.22.1 lets `className=` replace a
  component's dark background too, so `Card(className="bg-amber-50")`
  stays amber on a dark page.
- **A little larger.** Gzipped, an app with a `Card`, a `Button` and a
  `Table` grows by about 1.2 KB: 0.3 KB of JavaScript and 0.9 KB of CSS.
  The playground, every component with its preview, grows by about
  4.8 KB.

## 0.12.0

Charts, written in Python: no JavaScript library, a few KB each, and drawn
in the pre-rendered page, so they show at first paint. Thirteen
components, from `BarChart` and `LineChart` to `Heatmap` and
`ScatterChart`. Each has a table of its numbers, tooltips on hover and
focus, and arrow keys that read it point by point. Needs spidder 0.20.4 or
newer, as 0.11.1 does.

### Added

- `BarChart(rows, x, y, prefix="", suffix="", decimals=None, label="",
  height=240, empty="No data yet")` and `LineChart(rows, x, y, names=None,
  zero=False, ...)` (#110): the first charts, drawn by Python in the page's
  HTML, with no JavaScript library. Gzipped, on spidder 0.21.0, the first
  adds about 20 KB to an app with no other components, or about 9 KB to one
  that already has a `Button` and a `Table`, and the second about 3.5 KB.
  Rows are a list of dicts, as `Table` takes them, and `x` and `y` name the
  keys; a line chart's `y` can be a list of up to
  four. Bars are in the accent and grow from zero, the highest labelled.
  Lines are in the accent, then grey behind it, then orange and aqua, with
  a legend for two or more. `prefix="$"` reads $128,500 in the tooltip and
  $150k on the axis. Hovering or tapping shows a point's values. The plot
  takes the focus, and the arrow keys, Home and End read each point to
  screen readers. A Table button shows the same numbers as a table. The
  width follows the container, and text and lines stay crisp at any width.
- `AreaChart(rows, x, y, prefix="", suffix="", decimals=None, label="",
  height=240, empty="No data yet")` (#112): one series, its line in the
  accent and the area under it filled down to zero, with the latest value
  labelled at the line's end. The axis starts at zero, since the area's
  size is what it shows. Hover, the keys, screen readers and the Table
  button work as in `LineChart`, which draws it.
- `Stat(label, value, change=None, since="", trend=None, good="up")` and
  `Sparkline(values, label="", height=40)` (#114): a dashboard's numbers.
  A stat is a card with the label, the value large, and the change as
  ▲ 3.4% in green or ▼ 2% in red, then `since` ("vs the week before");
  `good="down"` makes a fall the good news, for costs or errors. Screen
  readers hear "Up 3.4% vs the week before". `trend` draws a sparkline
  under it: a line in the accent, with no axes and a dot at the latest
  value, as wide as its container. A sparkline is an image named by
  `label`, or by its first and last values.
- `SegmentedBar(rows, name, value, prefix="", suffix="", decimals=None,
  label="", empty="No data yet")` and `Donut(rows, name, value, center="",
  caption="", ...)` (#118): how a whole splits. The bar is the default:
  each part as wide as its share, in one line. The donut is for two to
  four parts at a glance, with the total in the middle. Parts are blue,
  orange, aqua and yellow (then magenta and green on a bar), a
  colour-blind-safe order, with a gap between them. Past six on a bar, or
  four on a donut, the rest fold into "Other". Both have a legend of every
  part's name, share and amount, which screen readers read as a list.
- `BarChart` draws bars across, stacks and groups (#120). `y` can be a
  list of keys: up to four side by side, in the accent, then grey, orange
  and aqua, or `stacked=True` for up to six as parts of each bar, in the
  parts' colours, with its total in the tooltip. `names` are the series'
  names, for a legend. `horizontal=True` draws a row per item, its name on
  the left and its value at the right, for ranking long names, and
  `sort=True` puts the largest first. The up and down arrows move between
  bars as well.
- `Histogram(rows, value, step, start=None, items="")` and `Waterfall(rows,
  name, value, start, start_label="Start", end_label="End")` (#122). A
  histogram counts the rows into bars `step` wide, side by side, with the
  edges named under them and the tallest bar labelled ("7 days"). A
  waterfall goes from `start`, through each row's change, to the end: the
  totals from zero in the accent, each change floating in blue when it adds
  and red when it takes away, labelled with its sign, a hairline carrying
  the running total between bars. Both read each bar to screen readers
  ("Online: +$198,400, total $1,133,500") and have a table.
- `FunnelChart(rows, name, value)` and `GoalBars(rows, name, value, goal)`
  (#124). A funnel draws a row per step, in order, each centred bar as wide
  as its share of the first, light to dark through one blue, with each
  step's count and share beside it; screen readers hear its share of the
  first step and of the one before. Goal bars draw each value as a bar in
  the accent over a light track, its goal as a line across it, and its
  share of the goal at the right ("110%").
- `ScatterChart(rows, x, y, name="", group="")` (#128): how two measures
  move together, a dot per row, ringed in white so overlapping dots stay
  apart. Both axes span the values rather than starting at zero. With
  `name`, the highest dot is labelled ("Nov 27 · $5,410") and each dot is
  said by it; with `group`, up to three groups get blue, orange and aqua
  and a legend, and later ones are grey. `x_prefix` and `x_suffix` go round
  the values across. The arrow keys read the dots left to right ("Nov 27:
  orders 160, revenue $5,410").
- `Heatmap(rows, value, date="", x="", y="")` (#126): values on a grid,
  each cell from light to dark in one blue. With `date`, a key of ISO
  dates, it's a calendar: a column per week, Monday to Sunday, each month
  named over the week that holds its first day. With `x` and `y`, any grid
  of two categories, such as orders by hour and weekday. A legend from
  "Less" to "More" gives the lowest and highest values; the arrow keys
  read each cell ("Mon, Nov 23: $3,790"), and the table lists them all.

## 0.11.1

`VirtualList` scrolls in a `spidder test`, and in an app built without
Tailwind. Needs spidder 0.20.4 or newer, as 0.11.0 does.

### Fixed

- **`VirtualList` scrolls without Tailwind** (#107): what makes it scroll
  and places its rows is in its style, as its height is, not in classes.
  In a `spidder test` page, which has no Tailwind, it now scrolls, so
  `scroll(box, 400)` builds the rows it reaches, as its docs say. It looks
  the same as before.

## 0.11.0

A whole page that looks finished with no classes: `Page`. And the
components that hold content take it by position, as an element takes
its children: `Card("Plan", p("Up to 5 people"), Button("Upgrade"))`.
Needs spidder 0.20.4 or newer: `pip install -U spidder spidder-ui`.

### Added

- `Page(title, *content, children=None, lang="en", embedded=False)`
  (#104): a whole page that looks finished with no classes. The title is
  its heading and names the browser tab, through `page_title()`, so a
  pre-rendered page carries it too. The content sits in a centred column
  at a readable width, evenly spaced, in the page's `main` landmark, with
  `lang` as its language. Plain text, paragraphs, `h2` headings and lists
  placed straight in it get a finished look: a list is a bordered, white
  card with a line between rows. An element's own classes win over these,
  and nothing inside a component changes. Inside a `Router`, each page
  returns its own `Page`, and the layout around the `Router` is a `div`,
  not a `main`: each `Page` is the page's `main`. `embedded=True` is the same look shown inside
  another page, as a preview is: a `section` with an `h2`, and the tab's
  title left alone.

### Changed

- **The components that hold content take it by position** (#103), as
  an element takes its children: `Card("Plan", p("Up to 5 people"),
  Button("Upgrade"))`, `Stack(Button("Cancel"), Button("Save"),
  horizontal=True)`, `Tooltip("Copy link", button(...))`. That's `Alert`,
  `AsyncView`, `Card`, `Dialog`, `Drawer`, `DrawerFooter`, `Stack`,
  `Tabs` and `Tooltip`: each now has a `*content` parameter, placed
  before `children`. `children=[...]` and a list in that place work as
  before. The content follows the arguments each one takes first, so
  `Dialog` and `Drawer` take `on_close` by position too:
  `Dialog("Delete?", close, p("..."))`.
- **Every setting after the content is now keyword-only**, in all nine,
  as Python makes the parameters after `*content`: `Stack`'s `gap`,
  `Card`'s `description`, `Alert`'s `tone`, `Tabs`'s `variant`,
  `AsyncView`'s `label` and the rest. **If you passed one by position
  after the children, pass it by name: it would now show as text,**
  with no error. `Stack([p("a")], "lg")` places "lg" after the
  paragraph, and `Alert("Careful", [p("y")], "error")` shows "error" and
  keeps the default `info` tone, so screen readers wait their turn
  instead of announcing it. No call in spidder-ui, its previews, the
  site's Cookbook or spidder's examples and tests passed one that way.
- **Needs spidder 0.20.4 or newer**, the first whose components take
  content by position: `pip install -U spidder spidder-ui`.

## 0.10.0

A long list that builds only the rows in view: `VirtualList`. Needs
spidder 0.20.2 or newer, the first whose `on_scroll` gives the scroll
position it reads: `pip install -U spidder spidder-ui`.

### Added

- `VirtualList(items, row=..., row_height=44, height=400, id_field="",
  label="", empty="Nothing here yet", overscan=4)`: a long list that
  builds only the rows in view, so 5,000 rows cost what a screenful
  does. Every row is `row_height` pixels tall, in a box `height` pixels
  tall that scrolls; `overscan` rows more are built above and below, so
  a quick scroll shows no gap. `row` gives the elements for an item
  (`None` shows it as text), and `id_field` names the field that tells
  items apart. Screen readers hear each row's place ("37 of 5,000"); the
  list takes the focus, so the arrow keys, Page Up, Page Down, Home and
  End scroll it. Find in page sees only the rows built, and a
  pre-rendered page holds the first screenful (#98, #99).

## 0.9.2

A fix for `Select`'s placeholder. Needs spidder 0.20.0 or newer, as 0.9.1
does.

### Fixed

- `Select(..., placeholder=...)` showed an empty box instead of its
  placeholder in 0.9.1. The placeholder option lost its `value=""`, so the
  select matched no option. It now shows the placeholder, muted, until
  something is picked (#95).

## 0.9.1

A placeholder for `Select`, a close button for `Alert`, and five more
icons, all contributed by flaviomartil. Needs spidder 0.20.0 or newer, as
0.9.0 does.

### Added

- `Select(..., placeholder="Pick a country")`: shown while `value` is
  `""`, in a muted colour. It's a disabled first option, so it can't be
  picked back, and `on_change` never gets `""` from it. A `Select` without
  one is unchanged (#7).
- `Alert(..., on_close=dismiss)`: a close button in the top-right corner,
  named "Dismiss", that calls `on_close`. The app decides whether to hide
  the alert, so it keeps no state of its own. An `Alert` without
  `on_close` is unchanged (#10).
- `Icon` gains `external-link`, `eye`, `eye-off`, `menu` and `bell`, 46
  icons in all (#12).

## 0.9.0

Images, audio and video: `Image`, `AudioPlayer` and `VideoPlayer`, and four
media icons. Needs spidder 0.20.0 or newer, the first that plays a video or
an audio from state: `pip install -U spidder spidder-ui`.

### Added

- `Image(src, alt, ...)`: an image with a shimmering placeholder while it
  loads, a fade in, and a quiet fallback with an icon if it can't be
  loaded. `ratio=` ("square", "video", "photo", "portrait") or
  `width=`/`height=` give the box its shape before the image arrives, so
  the page doesn't jump. `fit=`, `srcset=`, `sizes=`, `lazy=`, `caption=`
  (a figure with the caption below) and `fallback=` are optional (#82).
- `AudioPlayer(src, title=..., subtitle=...)`: a compact player for one
  sound, with a play button in the accent, a seek bar with the time, and
  mute. `autoplay=` and `on_ended=` make a playlist: give each track a
  `key` so it starts fresh (#83).
- `VideoPlayer(src, poster=..., title=..., captions=..., chapters=...)`: a
  video with controls of its own laid over the picture: play and pause,
  skip 10 seconds, mute and volume, the time, and speed. `chapters=` splits
  the seek bar into segments and adds a list of chapters to jump to.
  Space, K, the arrow keys and M work with the video focused. The controls
  follow the player's own width, so it fits a phone, and on a touch screen
  they stay visible while it plays (#84).
- `Icon` gains `play`, `pause`, `volume` and `volume-off`, 41 icons in
  all (#83).

### Changed

- **Needs spidder 0.20.0 or newer.** 0.8.0 needed 0.18.0. `Image` needs
  0.19.0's `figure` and `srcset`, and the players need 0.20.0's playback
  from state and media event values.

## 0.8.0

`Button` can be named, so focus can move to it. Needs spidder 0.18.0 or
newer, as 0.7.0 does.

### Added

- `Button(..., id="save")`: an `id` for the button, so `focus("save")`
  can move focus to it, or a test can find it. A button without one is
  unchanged (#79).

## 0.7.0

Icons for app shells: sidebars, dashboards and menus. Needs spidder 0.18.0
or newer, as 0.6.0 does.

### Added

- Icons: `users`, `home`, `folder`, `chart`, `help`, `log-out`,
  `panel-left` (a sidebar toggle), `trending-up`, `trending-down` and
  `clock`, drawn on the same 24-unit grid and 2-unit stroke as the rest
  (#76).

### Changed

- An app that uses `Icon`, or a component that does, is about 0.3 KB
  larger, gzipped: the set ships whole with it.

## 0.6.0

`TextField` can take part in a form that checks its fields well. Needs
spidder 0.18.0 or newer, as 0.5.3 does.

### Added

- **`TextField(..., id="signup-email")`** sets the box's id, so a form
  can move the keyboard to its first field with an error with
  `focus("signup-email")`. The hint's and error's ids follow it, so
  screen readers still read them. Without one, the id is generated as
  before (#73).
- **`TextField(..., autocomplete="email")`** tells the browser what the
  box holds, so autofill and password managers offer the right things:
  `"name"`, `"email"`, `"tel"`, `"username"`, `"current-password"`,
  `"new-password"`, `"one-time-code"`, or `"off"` (#73).
- **`TextField(..., on_blur=...)`** runs when the person leaves the box,
  for checking a field once it's filled in rather than at every
  keystroke (#73).

A field that uses none of them is unchanged.

## 0.5.3

High Contrast mode and a link to spidder.in. Needs spidder 0.18.0 or
newer, as 0.5.2 does.

### Fixed

- In Windows High Contrast mode, which drops shadows and rings, `Card`,
  `Table`, `Alert`, `TextField`, `Select`, the filled `Button` variants,
  `Dialog`, `Menu` and `Toast` lost their edges. They now have a border
  there, in the mode's own text colour. Outside High Contrast nothing
  changes (#68).
- The PyPI page links to [spidder.in](https://spidder.in) and the
  component docs (#70).

A `Menu` picked with Enter no longer opens again at once. That fix is in
spidder 0.18.3, not here: it works with any spidder-ui.

## 0.5.2

A fix for the size of apps with a file picker. Needs spidder 0.18.0 or
newer, as 0.5.1 does.

### Fixed

- An app with a `FilePicker`, `MultiFilePicker` or `FileThumbnail` is
  about 1.8 to 2.0 KB smaller, gzipped, than with 0.5.1. They gave `Icon`
  and `Progress` a `className`, which made every app with one ship
  spidder's class merging. They look the same (#65).

## 0.5.1

A fix for the size of apps with a `Table`. Needs spidder 0.18.0 or newer,
as 0.5.0 does.

### Fixed

- An app with a `Table` is about 1.9 KB smaller, gzipped, than with
  0.5.0. `Table` gave its `Pagination` a `className`, which made every app
  with a Table ship spidder's class merging, even without `page_size`. It
  looks the same (#62).

## 0.5.0

Ten new components, each in two looks you pick with `variant=`, and an
accessibility pass over the rest. **Needs spidder 0.18.0 or newer**, the
first with `unique_id()` and `focus()`: `pip install -U spidder spidder-ui`.

### Added

- **`Textarea`**: several lines of text, with a `label`, `hint` and
  `error`, a character counter with `max_length` (amber near the limit),
  and `autogrow` to grow with its text. Looks: `"outline"`, `"filled"`.
- **`RadioGroup`**: pick one of a few options, each a string or a dict
  with a `description`, and disabled ones. Looks: `"list"`, `"cards"`
  (with `columns`).
- **`Slider`**: a number from a range, with `min`, `max`, `step` and a
  `suffix` for the value it shows, such as "%". Looks: `"default"`,
  `"thick"`.
- **`Tooltip`**: a short label beside a control, on hover after a moment
  or at once on keyboard focus, with an optional `shortcut`. It stays while
  the pointer moves onto it, and Escape hides it. Looks: `"dark"`,
  `"light"`; `side` is top, bottom, left or right.
- **`Accordion`**: sections that open by their titles, one at a time or
  `multiple`. Each title is a button in a heading. Looks: `"lines"`,
  `"cards"`.
- **`Pagination`**: move between pages, with the pages near the current
  one and the ends shown, and "Page 2 of 9" on phones. Looks:
  `"numbers"`, `"simple"`.
- **`Combobox`**: pick one of many options by typing part of it, driven
  by the arrow keys. Looks: `"field"` (a text box) and `"button"` (a
  button that opens a search box).
- **`Drawer`** and **`DrawerFooter`**: a panel that slides in from the
  right, the left or the bottom, keeping focus inside like `Dialog`. A
  `DrawerFooter` holds its actions at the bottom while the rest scrolls.
  Looks: `"attached"`, `"floating"`.
- **`DatePicker`**: pick a day from a calendar, with `min`, `max` and
  `monday_first`. Days are ISO strings such as `"2026-12-20"`. The arrow
  keys move a day or a week, Page Up and Page Down a month. Looks:
  `"popover"`, `"inline"`. It uses Python's `datetime`, so an app that uses
  it is about 10 KB larger, gzipped; apps that don't are unchanged.
- `Table(page_size=10)` shows that many rows at a time, with a
  `Pagination` under them. `Table(label="Team")` names the table for
  screen readers.
- `Tabs(children=[...])` shows the selected tab's content in a panel tied
  to its tab. Without it, Tabs is the row alone, as before.
- `Button(expanded=, popup=)` tell screen readers that the button shows
  or hides something, and what it opens.

### Changed

- **Toast** stays open while the pointer is over it or focus is inside
  it, closes on Escape when focus is in it, and lasts 5 seconds by
  default instead of 3.
- **Tabs**: one Tab stop for the row; the arrow keys, Home and End move
  between tabs. Each tab is now a `div` with `role="tab"`, not a `button`,
  so Home and End don't scroll the page.
- **Alert**: `info` and `success` are read out politely, waiting their
  turn (`role="status"`); `warning` and `error` still interrupt.
- **Contrast**, to WCAG AA: Avatar's coloured tones, unselected tabs,
  the `danger` Button, TextField's placeholder and the icon-only close
  buttons are darker.
- In Windows High Contrast, Checkbox, Switch, Progress and Tabs keep
  their shapes, in the system's own colours.

### Fixed

- Screen readers read a TextField's hint or error, a Checkbox's or
  Switch's description, and a Dialog's title and description with the
  control.
- A TextField, Select or Switch with no `label` no longer gets an empty
  name, which left screen readers with none at all. A TextField without
  one is named by its `placeholder`.
- Menu tells screen readers which item the arrow keys reach, and that its
  button opens a menu.
- Table no longer makes a narrow page scroll sideways when a column has
  no label.

## 0.4.0

`Switch` can be disabled. Needs spidder 0.8.0 or newer, as 0.3.0 does.

### Added

- `Switch(..., disabled=True)` locks a switch as it is: it is dimmed, and
  neither a click, the keyboard nor a click on its label toggles it
  (#26, by DYYKARE).

## 0.3.1

A fix for `FileThumbnail`. Needs spidder 0.8.0 or newer, as 0.3.0 does.

### Fixed

- `FileThumbnail` can be a list row of its own,
  `[FileThumbnail(f, key=f["name"]) for f in files]`: it always returns one
  element now (#20).

## 0.3.0

File pickers: `FilePicker` for one file and `MultiFilePicker` for several,
picked with a click or dropped. Needs spidder 0.8.0 or newer, the first
with file uploads: `pip install -U spidder spidder-ui`.

### Added

- **`FilePicker`**: one file, chosen with a click or dropped on it. The
  dashed area lifts its icon and fills with the accent while a file is
  dragged over it. Once picked, the file shows as a card with its picture
  (an image's own, or its extension on a page), name and size, and buttons
  to replace or remove it; dropping another file on the card replaces it.
  `FilePicker(file, set_file, accept="image/*", max_size=2_000_000)`.
- **`MultiFilePicker`**: several files, added a few at a time, as a `list`
  of rows or a `grid` of tiles (`view="grid"`, for photos). A header counts
  them, adds up their size and clears them all; a file already in the list
  isn't added twice.
- Both check `accept` and `max_size` for dropped files too, which skip the
  browser's own filter, and `MultiFilePicker` takes `max_files`. A file
  that breaks a limit is turned away with a message naming it and saying
  why ("huge.png can't be used: it's larger than 2 MB.").
- Both take `uploading` and `progress`, `post`'s second and fifth names,
  to show an upload's progress and lock the files while it runs.
- `FileThumbnail(file)`: a picked file's picture, for lists of your own.
- Icons: `upload`, `file` and `image`.

### Changed

- Needs spidder 0.8.0 or newer (was 0.7.0).

## 0.2.0

Your own elements in a Table's cells, and a Checkbox that can be locked.
Needs spidder 0.7.0 or newer: `pip install -U spidder spidder-ui`.

### Added

- **Your own elements in a Table's cells.** `Table(..., cell=lambda row, key:
  ...)` builds a cell from the row and the column's key: a button, a link, any
  component. `None` from the lambda keeps the table's own cell. The lambda can
  use your component's state, so a Remove button can change your list, and
  what it builds updates in place when the row does. Needs spidder 0.7.0,
  which compiles props that build elements.
- `TableCell(column, row)`: the table's own cell, as text, an `Avatar` or a
  `Badge`, for a `cell` lambda to show beside elements of its own.
- `Checkbox(..., disabled=True)`: dimmed, and neither mouse nor keyboard can
  toggle it (#13).

## 0.1.0

The first release as a package of its own. The twenty components are those of
spidder 0.4.0's `spidder.ui`, unchanged: Button, Badge, Avatar, Icon, Card,
Stack, TextField, Checkbox, Switch, Select, Tabs, Alert, Toast, Spinner,
Skeleton, Progress, AsyncView, Dialog, Menu and Table.

Needs spidder 0.5.0 or newer, the first compiler that finds this package once
it is installed. `pip install spidder` installs it too.
