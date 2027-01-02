from spidder import component, div, state
from components.button import Button
from components.card import Card
from components.stepper import Stepper

STEPS = ["Your details", "Delivery", "Payment", "Review"]
NOTES = {
    "Your details": "Maya Rao, maya@rao.example",
    "Delivery": "Where should it go?",
    "Payment": "Card or bank transfer",
    "Review": "Check it all before you pay",
}


@component
def StepperDemo():
    step, set_step = state(1)
    return div(
        Card(
            children=[
                Stepper(STEPS, step, on_step=set_step, label="Checkout"),
                div(
                    Button("Back", variant="secondary", disabled=step == 0, on_click=lambda: set_step(step - 1)),
                    Button("Start again" if step == 4 else "Next", on_click=lambda: set_step(0 if step == 4 else step + 1)),
                    className="mt-6 flex justify-between",
                ),
            ]
        ),
        Card(children=[Stepper(STEPS, 3, wrong=2, label="Checkout with a problem")]),
        div(
            Card(children=[Stepper(STEPS, step, on_step=set_step, notes=NOTES, vertical=True, label="Checkout, down the page")]),
            Card(children=[Stepper(STEPS, step, on_step=set_step, label="Checkout in a narrow place")]),
            className="grid items-start gap-5 sm:grid-cols-2",
        ),
        className="flex w-full max-w-2xl flex-col gap-5",
    )
