from spidder import component, every, state
from components.chat import Chat

QUESTIONS = ["Sum up December", "Find unusual orders", "Best customers"]
SALES = """December closed at **$48,200**, up **12%** on November. Returning customers made most of the difference.

| Region | Sales | Change |
|--------|------:|-------:|
| North | $21,400 | +18% |
| West | $10,900 | −3% |
"""
OTHER = """This chat has no AI behind it: it always says this.

Connect yours with one line:

```python
ask, asking, error, answer = post("/api/chat", stream="text")
```
"""


@component
def ChatDemo():
    messages, set_messages = state(
        [{"role": "user", "content": "How did we do in December?"}, {"role": "assistant", "content": SALES}]
    )
    files, set_files = state([])
    # An answer as it would arrive, a few letters at a time.
    writing, set_writing = state(False)
    length, set_length = state(0)

    def write():
        if not writing:
            return
        if length >= len(OTHER):
            set_messages(messages + [{"role": "assistant", "content": OTHER}])
            set_writing(False)
        else:
            set_length(length + 5)

    every(0.04, write)

    def send(text):
        set_messages(messages + [{"role": "user", "content": text, "files": [file["name"] for file in files]}])
        set_files([])
        set_length(0)
        set_writing(True)

    def stop():
        set_messages(messages + [{"role": "assistant", "content": OTHER[:length], "stopped": True}] if length else messages)
        set_writing(False)

    def again():
        set_messages(messages[:-1] if messages[-1]["role"] == "assistant" else messages)
        set_length(0)
        set_writing(True)

    return Chat(
        messages,
        on_send=send,
        answer=OTHER[:length],
        writing=writing,
        on_stop=stop,
        on_retry=again,
        on_rate=lambda i, rating: set_messages([{**one, "rating": rating} if j == i else one for j, one in enumerate(messages)]),
        files=files,
        on_files=set_files,
        title="December sales",
        on_new=lambda: (set_messages([]), set_writing(False)),
        suggestions=QUESTIONS,
        placeholder="Ask about your sales",
        className="max-w-xl",
    )
