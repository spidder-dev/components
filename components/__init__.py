"""spidder.ui — components that look good with no styling of your own.

    from spidder.ui import Button, Card, Dialog, Menu, Table

These are ordinary spidder components, written in the same Python you write.
The compiler ships them and compiles them with your app, so each call is
checked like any other (a wrong prop is a compile error at your line), and a
release build includes only the ones you use.

They are developed at https://github.com/spidder-dev/components, one file
each, and contributions are welcome there.

Components: Button, Badge, Avatar, Image, Card, Stack, Page, Icon, TextField, Textarea, Checkbox, RadioGroup,
Switch, Slider, Select, Combobox, MultiSelect and MultiSelectBox, Tabs, Alert, Spinner, Skeleton, Progress, Toast, Tooltip, ThemeToggle, AsyncView,
Dialog, DatePicker, DateRangePicker and DateRangeMonth, Drawer and DrawerFooter, Accordion, Menu, Table and TableCell, DataTable, DataChart, ChartCell, VirtualList, BarChart, LineChart, AreaChart, Stat and Sparkline, SegmentedBar and Donut, Histogram and Waterfall, FunnelChart and GoalBars, ScatterChart, Heatmap, Pagination, Breadcrumbs, Stepper with its StepperDot, Sidebar with its SidebarPages, SidebarLink, SidebarIcon, SidebarUser, SidebarPerson and SidebarMark,
CodeBlock and CodeCopy, Markdown with its MarkdownBlock and MarkdownText, Chat with its ChatAnswer and ChatBox, FilePicker, MultiFilePicker, FileThumbnail, AudioPlayer and VideoPlayer.

The look: zinc greys with one accent colour (near-black unless you set
`accent` under `[tool.spidder]`), surfaces lifted by a
hairline edge and two soft shadows, tinted icon tiles, and dark glass toasts.
Motion is short and has a purpose: a sweep of light across a primary button,
a switch that springs, a dialog that settles into place. It all stops for
people who ask their system to reduce motion.

Every component has a dark look too, shown when the page is dark: set
`theme` under `[tool.spidder]` ("light", the default, "dark" or "auto"),
or let visitors choose with `ThemeToggle`.

Every control has a visible focus ring for keyboard users, the ARIA roles
screen readers need, and keyboard support (Escape closes a dialog or menu,
arrow keys move through a menu).

Every component takes `className=`, Tailwind classes of your own. One that
sets what the component already sets replaces it, whatever order Tailwind
writes its CSS in; the rest are added::

    Button("Save", className="bg-emerald-600 rounded-full px-6")   # a green pill
    Card("Plan", className="p-8 ring-2 ring-amber-400")

It goes on the element you would want to restyle: the outer element of most
components, the text box of a TextField or Select, the panel of a Dialog,
and the button of a Menu. To change the accent everywhere at once, set
`accent` under `[tool.spidder]` in `pyproject.toml`.

They are styled with Tailwind classes, written out in full so a production
build finds every one."""
