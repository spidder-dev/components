from spidder import component, div, state
from components.multi_select import MultiSelect

TEAMS = ["Design", "Engineering", "Finance", "Marketing", "Operations", "Sales"]
PEOPLE = {
    "Design": "12 people",
    "Engineering": "48 people",
    "Finance": "7 people",
    "Marketing": "19 people",
    "Operations": "11 people",
    "Sales": "33 people",
}
CITIES = [
    "Amsterdam", "Berlin", "Copenhagen", "Delhi", "Dublin", "Lagos", "Lisbon", "London", "Madrid", "Mumbai",
    "Nairobi", "New York", "Oslo", "Paris", "Seoul", "Singapore", "Sydney", "Tokyo", "Toronto", "Vienna",
]


@component
def MultiSelectDemo():
    teams, set_teams = state(["Design", "Engineering"])
    cities, set_cities = state(["Berlin", "Delhi", "Lagos", "Oslo", "Paris", "Seoul", "Tokyo", "Vienna"])
    days, set_days = state(["Mon", "Tue", "Thu"])
    ways, set_ways = state(["Email", "Phone", "Post"])
    return div(
        MultiSelect(TEAMS, teams, on_change=set_teams, label="Teams", placeholder="Add a team", notes=PEOPLE),
        MultiSelect(CITIES, cities, on_change=set_cities, label="Cities", placeholder="Add a city"),
        MultiSelect(
            ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"], days, on_change=set_days, label="Open on", variant="pills"
        ),
        MultiSelect(
            ["Email", "Phone", "Post", "Text message", "WhatsApp"],
            ways,
            on_change=set_ways,
            label="Ways to reach you, up to 3",
            placeholder="Add a way",
            limit=3,
        ),
        className="flex min-h-[30rem] w-full max-w-xl flex-col gap-7",
    )
