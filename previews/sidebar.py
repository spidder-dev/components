from spidder import component, div, h3, state
from components.sidebar import Sidebar

PAGES = [
    {"label": "Home", "href": "#home", "icon": "home"},
    {"label": "Orders", "href": "#orders", "icon": "folder", "count": 12},
    {"label": "Customers", "href": "#customers", "icon": "users"},
    {
        "label": "Products",
        "icon": "package",
        "items": [{"label": "All products", "href": "#products"}, {"label": "Stock", "href": "#stock"}],
    },
    {"section": "Money"},
    {"label": "Payments", "href": "#payments", "icon": "credit-card"},
    {"label": "Reports", "href": "#reports", "icon": "chart"},
]


@component
def SidebarDemo():
    picked, set_picked = state("")
    return Sidebar(
        PAGES,
        "#orders",
        div(
            h3("Orders", className="text-lg font-semibold tracking-tight text-zinc-950 dark:text-zinc-50"),
            div(
                [div(key=i, className="h-16 rounded-xl bg-zinc-950/[0.04] dark:bg-white/[0.05]") for i in range(3)],
                className="grid grid-cols-3 gap-3",
            ),
            [div(key=i, className="h-10 rounded-lg bg-zinc-950/[0.04] dark:bg-white/[0.05]") for i in range(4)],
            f"You picked {picked}." if picked else None,
            className="flex flex-col gap-3 p-5 text-sm",
        ),
        title="Acme",
        user="Maya Rao",
        user_note="Owner",
        menu=["Settings", "Sign out"],
        on_menu=set_picked,
        className="h-[34rem] min-h-0 max-w-3xl rounded-2xl ring-1 ring-zinc-950/10 dark:ring-white/10",
    )
