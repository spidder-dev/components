"""Every component on one page, each with its preview.

    spidder dev            serves this page and reloads it as you save

A component is a file in components/, and its preview a file in previews/.
Adding one? Add its preview below, and a line to PAGES for the side menu.
"""

from spidder import a, aside, code, component, div, h1, h2, header, main, nav, p, section

from previews.alert import AlertDemo
from previews.async_view import AsyncViewDemo
from previews.audio_player import AudioPlayerDemo
from previews.avatar import AvatarDemo
from previews.badge import BadgeDemo
from previews.button import ButtonDemo
from previews.card import CardDemo
from previews.checkbox import CheckboxDemo
from previews.radio_group import RadioGroupDemo
from previews.dialog import DialogDemo
from previews.date_picker import DatePickerDemo
from previews.date_range_picker import DateRangePickerDemo
from previews.drawer import DrawerDemo
from previews.accordion import AccordionDemo
from previews.file_picker import FilePickerDemo
from previews.chat import ChatDemo
from previews.icon import IconDemo
from previews.image import ImageDemo
from previews.menu import MenuDemo
from previews.progress import ProgressDemo
from previews.select import SelectDemo
from previews.combobox import ComboboxDemo
from previews.multi_select import MultiSelectDemo
from previews.code_block import CodeBlockDemo
from previews.markdown import MarkdownDemo
from previews.skeleton import SkeletonDemo
from previews.spinner import SpinnerDemo
from previews.stack import StackDemo
from previews.switch import SwitchDemo
from previews.slider import SliderDemo
from previews.table import TableDemo
from previews.data_table import DataTableDemo
from previews.data_chart import DataChartDemo
from previews.chart_cell import ChartCellDemo
from previews.virtual_list import VirtualListDemo
from previews.charts import ChartsDemo
from previews.page import PageDemo
from previews.pagination import PaginationDemo
from previews.breadcrumbs import BreadcrumbsDemo
from previews.stepper import StepperDemo
from previews.sidebar import SidebarDemo
from previews.tabs import TabsDemo
from previews.text_field import TextFieldDemo
from previews.textarea import TextareaDemo
from previews.toast import ToastDemo
from previews.tooltip import TooltipDemo
from previews.video_player import VideoPlayerDemo
from previews.theme_toggle import ThemeToggleDemo
from components.theme_toggle import ThemeToggle

# The side menu: (title, file), in the order the page shows them.
PAGES = [
    {"title": "Button", "file": "button"},
    {"title": "Badge", "file": "badge"},
    {"title": "Avatar", "file": "avatar"},
    {"title": "Image", "file": "image"},
    {"title": "Icon", "file": "icon"},
    {"title": "Card", "file": "card"},
    {"title": "Stack", "file": "stack"},
    {"title": "Page", "file": "page"},
    {"title": "TextField", "file": "text_field"},
    {"title": "Textarea", "file": "textarea"},
    {"title": "Checkbox", "file": "checkbox"},
    {"title": "RadioGroup", "file": "radio_group"},
    {"title": "Switch", "file": "switch"},
    {"title": "Slider", "file": "slider"},
    {"title": "Select", "file": "select"},
    {"title": "Combobox", "file": "combobox"},
    {"title": "MultiSelect", "file": "multi_select"},
    {"title": "Tabs", "file": "tabs"},
    {"title": "Alert", "file": "alert"},
    {"title": "Toast", "file": "toast"},
    {"title": "Tooltip", "file": "tooltip"},
    {"title": "ThemeToggle", "file": "theme_toggle"},
    {"title": "Spinner", "file": "spinner"},
    {"title": "Skeleton", "file": "skeleton"},
    {"title": "Progress", "file": "progress"},
    {"title": "AsyncView", "file": "async_view"},
    {"title": "Dialog", "file": "dialog"},
    {"title": "DatePicker", "file": "date_picker"},
    {"title": "DateRangePicker", "file": "date_range_picker"},
    {"title": "Drawer", "file": "drawer"},
    {"title": "Accordion", "file": "accordion"},
    {"title": "Menu", "file": "menu"},
    {"title": "Table", "file": "table"},
    {"title": "DataTable", "file": "data_table"},
    {"title": "DataChart", "file": "data_chart"},
    {"title": "ChartCell", "file": "chart_cell"},
    {"title": "VirtualList", "file": "virtual_list"},
    {"title": "Charts", "file": "charts"},
    {"title": "Pagination", "file": "pagination"},
    {"title": "Breadcrumbs", "file": "breadcrumbs"},
    {"title": "Stepper", "file": "stepper"},
    {"title": "Sidebar", "file": "sidebar"},
    {"title": "CodeBlock", "file": "code_block"},
    {"title": "Markdown", "file": "markdown"},
    {"title": "FilePicker", "file": "file_picker"},
    {"title": "Chat", "file": "chat"},
    {"title": "AudioPlayer", "file": "audio_player"},
    {"title": "VideoPlayer", "file": "video_player"},
]


@component
def Preview(title: str, file: str, children=None):
    return section(
        id=file,
        className="scroll-mt-6 flex flex-col gap-3",
        children=[
            div(
                className="flex flex-wrap items-baseline justify-between gap-2",
                children=[
                    h2(title, className="text-lg font-semibold text-zinc-900 dark:text-zinc-100"),
                    p(
                        code(f"components/{file}.py"),
                        " · ",
                        code(f"previews/{file}.py"),
                        className="text-xs text-zinc-500 dark:text-zinc-400",
                    ),
                ],
            ),
            div(
                className="flex min-h-40 items-center justify-center rounded-2xl bg-zinc-50 p-8 ring-1 ring-zinc-950/5 "
                "dark:bg-zinc-950 dark:ring-white/10",
                children=[children],
            ),
        ],
    )


@component
def Contents():
    return div(
        className="mx-auto flex max-w-6xl gap-10 px-6 py-10",
        children=[
            aside(
                className="sticky top-10 hidden h-[calc(100vh-5rem)] w-44 shrink-0 overflow-y-auto md:block",
                children=[
                    nav(
                        className="flex flex-col gap-0.5 text-sm",
                        children=[
                            a(
                                page["title"],
                                href=f"#{page['file']}",
                                key=page["file"],
                                className="rounded-md px-2 py-1 text-zinc-600 hover:bg-zinc-100 hover:text-zinc-900 "
                                "dark:text-zinc-400 dark:hover:bg-zinc-800 dark:hover:text-zinc-100",
                            )
                            for page in PAGES
                        ],
                    )
                ],
            ),
            main(
                className="flex min-w-0 flex-1 flex-col gap-12",
                children=[
                    header(
                        className="flex items-start justify-between gap-4",
                        children=[
                            div(
                                className="flex flex-col gap-2",
                                children=[
                                    h1("spidder components", className="text-2xl font-semibold text-zinc-900 dark:text-zinc-100"),
                                    p(
                                        "Every component in components/, as its preview in previews/ shows it. "
                                        "Save a file and this page reloads. The button on the right turns it dark.",
                                        className="text-sm text-zinc-600 dark:text-zinc-400",
                                    ),
                                ],
                            ),
                            ThemeToggle(),
                        ],
                    ),
                    Preview("Button", "button", children=[ButtonDemo()]),
                    Preview("Badge", "badge", children=[BadgeDemo()]),
                    Preview("Avatar", "avatar", children=[AvatarDemo()]),
                    Preview("Image", "image", children=[ImageDemo()]),
                    Preview("Icon", "icon", children=[IconDemo()]),
                    Preview("Card", "card", children=[CardDemo()]),
                    Preview("Stack", "stack", children=[StackDemo()]),
                    Preview("Page", "page", children=[PageDemo()]),
                    Preview("TextField", "text_field", children=[TextFieldDemo()]),
                    Preview("Textarea", "textarea", children=[TextareaDemo()]),
                    Preview("Checkbox", "checkbox", children=[CheckboxDemo()]),
                    Preview("RadioGroup", "radio_group", children=[RadioGroupDemo()]),
                    Preview("Switch", "switch", children=[SwitchDemo()]),
                    Preview("Slider", "slider", children=[SliderDemo()]),
                    Preview("Select", "select", children=[SelectDemo()]),
                    Preview("Combobox", "combobox", children=[ComboboxDemo()]),
                    Preview("MultiSelect", "multi_select", children=[MultiSelectDemo()]),
                    Preview("Tabs", "tabs", children=[TabsDemo()]),
                    Preview("Alert", "alert", children=[AlertDemo()]),
                    Preview("Toast", "toast", children=[ToastDemo()]),
                    Preview("Tooltip", "tooltip", children=[TooltipDemo()]),
                    Preview("ThemeToggle", "theme_toggle", children=[ThemeToggleDemo()]),
                    Preview("Spinner", "spinner", children=[SpinnerDemo()]),
                    Preview("Skeleton", "skeleton", children=[SkeletonDemo()]),
                    Preview("Progress", "progress", children=[ProgressDemo()]),
                    Preview("AsyncView", "async_view", children=[AsyncViewDemo()]),
                    Preview("Dialog", "dialog", children=[DialogDemo()]),
                    Preview("DatePicker", "date_picker", children=[DatePickerDemo()]),
                    Preview("DateRangePicker", "date_range_picker", children=[DateRangePickerDemo()]),
                    Preview("Drawer", "drawer", children=[DrawerDemo()]),
                    Preview("Accordion", "accordion", children=[AccordionDemo()]),
                    Preview("Menu", "menu", children=[MenuDemo()]),
                    Preview("Table", "table", children=[TableDemo()]),
                    Preview("DataTable", "data_table", children=[DataTableDemo()]),
                    Preview("DataChart", "data_chart", children=[DataChartDemo()]),
                    Preview("ChartCell", "chart_cell", children=[ChartCellDemo()]),
                    Preview("VirtualList", "virtual_list", children=[VirtualListDemo()]),
                    Preview("Charts", "charts", children=[ChartsDemo()]),
                    Preview("Pagination", "pagination", children=[PaginationDemo()]),
                    Preview("Breadcrumbs", "breadcrumbs", children=[BreadcrumbsDemo()]),
                    Preview("Stepper", "stepper", children=[StepperDemo()]),
                    Preview("Sidebar", "sidebar", children=[SidebarDemo()]),
                    Preview("CodeBlock", "code_block", children=[CodeBlockDemo()]),
                    Preview("Markdown", "markdown", children=[MarkdownDemo()]),
                    Preview("FilePicker", "file_picker", children=[FilePickerDemo()]),
                    Preview("Chat", "chat", children=[ChatDemo()]),
                    Preview("AudioPlayer", "audio_player", children=[AudioPlayerDemo()]),
                    Preview("VideoPlayer", "video_player", children=[VideoPlayerDemo()]),
                ],
            ),
        ],
    )


@component
def Playground():
    # The whole page turns dark with the ThemeToggle in its header, so each
    # component can be checked in both.
    return div["min-h-screen bg-white dark:bg-zinc-900"](Contents())
