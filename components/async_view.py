from __future__ import annotations

from typing import Callable, Optional

from spidder import merge_classes, component, div, p

from .alert import Alert
from .button import Button
from .spinner import Spinner


@component
def AsyncView(
    loading: bool,
    error: Optional[str] = None,
    *content,
    children=None,
    label: str = "Loading",
    on_retry: Optional[Callable[[], None]] = None,
    className: str = "",
):
    """What to show while data loads: a Spinner while `loading`, an Alert if
    there is an `error` (with a Retry button if you pass `on_retry`), and
    its content once it has arrived: after `error`, by position, or as
    `children=`. Made for the values `fetch` gives::

        users, loading, error, reload = fetch("/api/users")
        AsyncView(loading, error, ul([li(u["name"], key=u["id"]) for u in users]), on_retry=reload)
    """
    return div(
        className=merge_classes("", className),
        children=[
            div(className="flex justify-center py-8", children=[Spinner(label, variant="dots")])
            if loading
            else Alert(
                "Something went wrong",
                tone="error",
                children=div(
                    className="flex flex-col items-start gap-3",
                    children=[
                        p(error),
                        Button("Try again", on_click=on_retry, variant="secondary", size="sm", icon="arrow-right")
                        if on_retry
                        else None,
                    ],
                ),
            )
            if error
            else div(content, children),
        ],
    )
