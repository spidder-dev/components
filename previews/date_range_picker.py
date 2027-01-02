from datetime import date, timedelta

from spidder import component, div, state
from components.date_range_picker import DateRangePicker


@component
def DateRangePickerDemo():
    today = date.today()
    period, set_period = state([(today - timedelta(days=18)).isoformat(), today.isoformat()])
    recent, set_recent = state([(today - timedelta(days=29)).isoformat(), today.isoformat()])
    stay, set_stay = state([])
    long, set_long = state([(today - timedelta(days=49)).isoformat(), today.isoformat()])
    return div(
        DateRangePicker(period, on_change=set_period, label="Period", max=today.isoformat(), monday_first=True),
        DateRangePicker(stay, on_change=set_stay, label="Your stay", ranges={}, min=today.isoformat(), align="right"),
        DateRangePicker(recent, on_change=set_recent, label="A range with a name", max=today.isoformat()),
        DateRangePicker(long, on_change=set_long, label="31 days at most", max=today.isoformat(), max_days=31, align="right"),
        className="grid grid-cols-1 min-h-[34rem] w-full max-w-3xl content-start justify-between gap-7 sm:grid-cols-[20rem_20rem]",
    )
