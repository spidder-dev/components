from spidder import component, div, h3, p

from components.charts import AreaChart, BarChart, Donut, LineChart, SegmentedBar, Stat

# A shop's revenue, from the spidder Cookbook's chart recipe.
MONTHS = [
    {"month": month, "revenue": revenue, "before": before}
    for month, revenue, before in zip(
        ["Dec", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov"],
        [114300, 80300, 76500, 90300, 90000, 98500, 98700, 93500, 99400, 103000, 113300, 128500],
        [93800, 64700, 61900, 71900, 71200, 78100, 77700, 72800, 77600, 78700, 85500, 101200],
    )
]
DAYS = [
    {"day": day, "revenue": revenue, "before": before}
    for day, revenue, before in zip(
        [f"Nov {d}" for d in range(22, 31)] + [f"Dec {d}" for d in range(1, 22)],
        [4240, 3790, 3770, 3770, 3960, 5410, 4590, 4340, 4590, 3950, 4330, 4360, 4600, 5120, 4890,
         4150, 4200, 4230, 4260, 4690, 4880, 4890, 4440, 4400, 4590, 4520, 4670, 5070, 5160, 4260],
        [3690, 3880, 3910, 2900, 3040, 3150, 3530, 3570, 4400, 3880, 3050, 3210, 3650, 3730, 3740,
         4280, 3900, 3600, 3340, 3480, 3690, 3880, 4590, 4020, 3540, 3480, 3650, 3910, 4400, 4480],
    )
]


# The last 7 days' revenue by channel: the recipe's total, split as the chart designs split it.
CHANNELS = [
    {"channel": "Online", "revenue": 18949},
    {"channel": "In store", "revenue": 8821},
    {"channel": "Wholesale", "revenue": 4900},
]
THIRTY_DAYS = sum([day["revenue"] for day in DAYS])
THIRTY_BEFORE = sum([day["before"] for day in DAYS])
YEAR = sum([month["revenue"] for month in MONTHS])
YEAR_BEFORE = sum([month["before"] for month in MONTHS])


@component
def ChartsDemo():
    return div(
        className="grid w-full max-w-3xl gap-6",
        children=[
            div(
                className="grid gap-4 sm:grid-cols-3",
                children=[
                    Stat(
                        "Revenue, last 30 days",
                        f"${THIRTY_DAYS:,}",
                        change=(THIRTY_DAYS - THIRTY_BEFORE) / THIRTY_BEFORE * 100,
                        since="vs the 30 days before",
                        trend=[day["revenue"] for day in DAYS],
                    ),
                    Stat(
                        "Revenue, last 12 months",
                        f"${YEAR:,}",
                        change=(YEAR - YEAR_BEFORE) / YEAR_BEFORE * 100,
                        since="vs the year before",
                        trend=[month["revenue"] for month in MONTHS],
                    ),
                    Stat("Best day", "$5,410", since="Nov 27"),
                ],
            ),
            div(
                className="flex flex-col gap-1",
                children=[
                    h3("Revenue per day", className="text-sm font-semibold text-zinc-900"),
                    p("Nov 22 – Dec 21, against the 30 days before", className="text-sm text-zinc-500"),
                    LineChart(
                        DAYS,
                        x="day",
                        y=["revenue", "before"],
                        names=["This period", "The 30 days before"],
                        label="Revenue per day",
                        prefix="$",
                    ),
                ],
            ),
            div(
                className="flex flex-col gap-1",
                children=[
                    h3("Revenue per day", className="text-sm font-semibold text-zinc-900"),
                    p("The last 30 days", className="text-sm text-zinc-500"),
                    AreaChart(DAYS, x="day", y="revenue", label="Revenue per day, last 30 days", prefix="$", height=180),
                ],
            ),
            div(
                className="flex flex-col gap-1",
                children=[
                    h3("Revenue per month", className="text-sm font-semibold text-zinc-900"),
                    p("Dec 2025 – Nov 2026", className="text-sm text-zinc-500"),
                    BarChart(
                        MONTHS,
                        x="month",
                        y="revenue",
                        label="Revenue per month",
                        prefix="$",
                    ),
                ],
            ),
            div(
                className="grid gap-6 sm:grid-cols-2",
                children=[
                    div(
                        className="flex flex-col gap-3",
                        children=[
                            h3("Revenue by channel", className="text-sm font-semibold text-zinc-900"),
                            SegmentedBar(CHANNELS, name="channel", value="revenue", label="Revenue by channel, last 7 days", prefix="$"),
                        ],
                    ),
                    div(
                        className="flex flex-col gap-3",
                        children=[
                            h3("The same, round a ring", className="text-sm font-semibold text-zinc-900"),
                            Donut(CHANNELS, name="channel", value="revenue", caption="7 days", label="Revenue by channel, last 7 days, as a ring", prefix="$"),
                        ],
                    ),
                ],
            ),
        ],
    )
