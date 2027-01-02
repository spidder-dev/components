from spidder import component, div, h3
from components.badge import Badge
from components.breadcrumbs import Breadcrumbs
from components.button import Button
from components.card import Card

ORDER = [
    {"label": "Customers", "href": "#breadcrumbs"},
    {"label": "Maya Rao", "href": "#breadcrumbs"},
    {"label": "Order 1042"},
]
FILE = [
    {"label": "Files", "href": "#files"},
    {"label": "2026", "href": "#2026"},
    {"label": "Invoices", "href": "#invoices"},
    {"label": "December", "href": "#december"},
    {"label": "Acme Ltd", "href": "#acme"},
    {"label": "invoice-1042.pdf"},
]
REPORT = [
    {"label": "Reports", "href": "#breadcrumbs"},
    {"label": "Sales by region and by month for the whole of 2026, with the year before it beside them"},
]


@component
def BreadcrumbsDemo():
    return div(
        Card(
            children=[
                Breadcrumbs(ORDER, home="#top", label="An order"),
                div(
                    h3("Order 1042", className="text-xl font-semibold tracking-tight text-zinc-950 dark:text-zinc-50"),
                    Badge("Paid", tone="green"),
                    div(Button("Refund", variant="secondary", size="sm"), className="ml-auto"),
                    className="mt-2 flex items-center gap-3",
                ),
            ]
        ),
        Card(children=[Breadcrumbs(FILE, label="A file")], className="relative z-10"),
        Card(children=[Breadcrumbs(REPORT, label="A report")]),
        Card(children=[Breadcrumbs(ORDER, label="An order, in a narrow place")], className="w-full max-w-60"),
        className="flex w-full max-w-2xl flex-col gap-5",
    )
