from spidder import component, div, every, state
from components.button import Button
from components.card import Card
from components.markdown import Markdown

REPORT = """# Your sales in December

December closed at **$48,200**, up **12%** on November. Most of the growth came from [returning customers](https://spidder.in), as `orders.csv` shows.

| Region | Sales | Change |
|--------|------:|-------:|
| North | $21,400 | +18% |
| South | $15,900 | +9% |
| West | $10,900 | −3% |

## What to do next

1. Look at why the West region fell.
2. Offer returning customers the **January bundle**.

- [x] Export the numbers
- [ ] Share them with the team

> [!NOTE]
> Refunds from the last two days are not counted yet.
"""

ANSWER = """To load the file, read it on your server and send the rows. **Keep the file there**, never in the page:

```python
@app.get("/api/sales")
def sales():
    return read_rows("orders.csv")
```

Then `fetch("/api/sales")` gives the page its rows. Two things to check:

- the file is *not* in the `public` folder
- the address asks who is signed in
"""


@component
def MarkdownDemo():
    # An answer as it would arrive, a few letters at a time.
    length, set_length = state(len(ANSWER))
    every(0.05, lambda: set_length(length + 6) if length < len(ANSWER) else None)
    return div(
        Card(children=[Markdown(REPORT)]),
        Card(
            children=[
                div(Markdown(ANSWER[:length], writing=length < len(ANSWER)), className="min-h-96"),
                Button("Write it again", variant="secondary", size="sm", on_click=lambda: set_length(0)),
            ]
        ),
        className="flex w-full max-w-xl flex-col gap-5 text-left",
    )
