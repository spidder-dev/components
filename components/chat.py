from __future__ import annotations

from typing import Callable, Optional

from spidder import button, component, div, focus, form, h2, input, label, li, merge_classes, p, span, state, textarea, ul, unique_id

from .button import Button
from .code_block import CodeCopy
from .file_picker import file_size_label
from .icon import Icon
from .markdown import Markdown
from .styles import ACCENT_RING, SURFACE

# The small square buttons under an answer and in the box.
CHAT_TOOL = (
    "grid size-8 shrink-0 cursor-pointer place-items-center rounded-lg text-zinc-500 dark:text-zinc-400 transition-colors "
    "hover:bg-zinc-950/5 dark:hover:bg-white/10 hover:text-zinc-900 dark:hover:text-zinc-100 " + ACCENT_RING
)


@component
def ChatAnswer(
    text: str,
    writing: bool = False,
    stopped: bool = False,
    cut: bool = False,
    rating: str = "",
    place: int = 0,
    last: bool = False,
    on_retry: Optional[Callable[[], None]] = None,
    on_rate: Optional[Callable[[int, str], None]] = None,
    images: bool = False,
):
    """An answer in a `Chat`, with what can be done with it under it.
    `place` is where it is in the messages; the `last` can be asked again."""
    return div(
        span(
            Icon("sparkle", size="sm"),
            aria_hidden="true",
            className="grid size-7 shrink-0 place-items-center rounded-lg bg-accent text-accent-contrast forced-colors:border",
        ),
        div(
            span("Answer: ", className="sr-only"),
            p(
                "Thinking…",
                className="animate-pulse pt-0.5 text-sm leading-relaxed text-zinc-500 dark:text-zinc-400 motion-reduce:animate-none",
            )
            if writing and not text
            else Markdown(text, writing=writing, cut=cut or stopped, images=images, className="pt-0.5"),
            p("You stopped this answer.", className="text-[13px] text-zinc-500 dark:text-zinc-400") if stopped else None,
            div(
                CodeCopy(text, label="Copy answer"),
                button(
                    Icon("refresh", size="sm"), type="button", aria_label="Write another answer", title="Another answer", on_click=on_retry, className=CHAT_TOOL
                )
                if on_retry and last
                else None,
                button(
                    Icon("thumb-up", size="sm"),
                    type="button",
                    aria_label="Good answer",
                    title="Good answer",
                    aria_pressed="true" if rating == "up" else "false",
                    on_click=lambda: on_rate(place, "" if rating == "up" else "up"),
                    className=CHAT_TOOL + (" bg-zinc-950/[0.07] dark:bg-white/15 text-zinc-900 dark:text-zinc-100" if rating == "up" else ""),
                )
                if on_rate
                else None,
                button(
                    Icon("thumb-down", size="sm"),
                    type="button",
                    aria_label="Bad answer",
                    title="Bad answer",
                    aria_pressed="true" if rating == "down" else "false",
                    on_click=lambda: on_rate(place, "" if rating == "down" else "down"),
                    className=CHAT_TOOL + (" bg-zinc-950/[0.07] dark:bg-white/15 text-zinc-900 dark:text-zinc-100" if rating == "down" else ""),
                )
                if on_rate
                else None,
                className="-ml-2 flex items-center gap-0.5",
            )
            if text and not writing
            else None,
            className="flex min-w-0 flex-1 flex-col gap-1.5",
        ),
        className="flex gap-3",
    )


@component
def ChatBox(
    on_send: Callable[[str], None],
    id: str,
    placeholder: str = "Ask a question",
    writing: bool = False,
    on_stop: Optional[Callable[[], None]] = None,
    files: Optional[list] = None,
    on_files: Optional[Callable[[list], None]] = None,
    accept: str = "",
):
    """The box a question is written in, which grows with it. Enter sends,
    and Shift and Enter together start a new line."""
    text, set_text = state("")
    # Enter types its new line, and that is when the question is sent: a
    # press of Enter that only picks a word, as when writing Japanese, types
    # none. `before` is the text without the line.
    shift, set_shift = state(False)
    entered, set_entered = state(False)
    before, set_before = state("")
    ready = text.strip() != "" and not writing
    picked = files or []

    def send():
        if ready:
            on_send(text.strip())
            set_text("")

    def typed(now):
        if entered and now.count("\n") == text.count("\n") + 1:
            set_entered(False)
            if ready:
                send()
            else:
                set_before(text)
                set_text(now)
        else:
            set_text(now)

    def key_down(key):
        if key == "Shift":
            set_shift(True)
        elif key == "Enter" and not shift:
            set_before("")
            set_entered(True)

    def key_up(key):
        if key == "Shift":
            set_shift(False)
        elif key == "Enter":
            set_entered(False)
            # Nothing to send, or an answer still being written: the line goes.
            if before != "" or (text == "\n"):
                set_text(before)
                set_before("")

    return form(
        ul(
            [
                li(
                    span(
                        Icon("file", size="sm"),
                        className="grid size-8 shrink-0 place-items-center rounded-lg bg-emerald-100 dark:bg-emerald-500/15 text-emerald-700 dark:text-emerald-300",
                    ),
                    span(
                        span(file["name"], className="truncate font-medium text-zinc-900 dark:text-zinc-100"),
                        span(file_size_label(file["size"]), className="text-zinc-600 dark:text-zinc-400"),
                        className="flex min-w-0 flex-col text-xs leading-snug",
                    ),
                    button(
                        Icon("x", size="sm", className="size-3.5"),
                        type="button",
                        aria_label=f"Remove {file['name']}",
                        on_click=lambda: (on_files([one for j, one in enumerate(picked) if j != i]), focus(id)),
                        className="grid size-6 shrink-0 cursor-pointer place-items-center rounded-md text-zinc-500 dark:text-zinc-400 hover:bg-zinc-950/10 "
                        "dark:hover:bg-white/15 hover:text-zinc-900 dark:hover:text-zinc-100 " + ACCENT_RING,
                    ),
                    key=i,
                    className="flex max-w-56 items-center gap-2 rounded-xl bg-zinc-950/5 dark:bg-white/[0.07] p-1.5 forced-colors:border",
                )
                for i, file in enumerate(picked)
            ],
            aria_label="Files",
            className="flex flex-wrap gap-2 px-1 pt-1",
        )
        if picked
        else None,
        # The hidden copy of the text gives the box its height.
        div(
            span(text + " ", aria_hidden="true", className="invisible px-2 py-1.5 whitespace-pre-wrap [grid-area:1/1] [overflow-wrap:anywhere]"),
            textarea(
                id=id,
                value=text,
                rows=1,
                placeholder=placeholder,
                aria_label=placeholder,
                enterkeyhint="send",
                on_input=typed,
                on_keydown=key_down,
                on_keyup=key_up,
                on_blur=lambda: (set_shift(False), set_entered(False)),
                className="w-full resize-none overflow-hidden bg-transparent px-2 py-1.5 text-zinc-950 dark:text-zinc-50 outline-none [grid-area:1/1] "
                "[overflow-wrap:anywhere] placeholder:text-zinc-500 dark:placeholder:text-zinc-400",
            ),
            className="grid max-h-44 min-w-0 overflow-y-auto text-base leading-normal sm:text-sm sm:leading-relaxed",
        ),
        div(
            label(
                input(
                    type="file",
                    multiple=True,
                    accept=accept or None,
                    aria_label="Add files",
                    on_change=lambda chosen: (on_files(picked + chosen), focus(id)),
                    className="peer sr-only",
                ),
                span(
                    Icon("paperclip"),
                    className="grid size-8 cursor-pointer place-items-center rounded-lg text-zinc-500 dark:text-zinc-400 transition-colors hover:bg-zinc-950/5 "
                    "dark:hover:bg-white/10 hover:text-zinc-900 dark:hover:text-zinc-100 peer-focus-visible:outline-3 peer-focus-visible:outline-accent/50",
                ),
            )
            if on_files
            else None,
            span(className="flex-1"),
            button(
                span(className="size-3 rounded-[3px] bg-current"),
                type="button",
                aria_label="Stop",
                title="Stop",
                on_click=lambda: (on_stop(), focus(id)),
                className="grid size-9 shrink-0 cursor-pointer place-items-center rounded-xl bg-accent text-accent-contrast transition "
                "hover:opacity-85 forced-colors:border " + ACCENT_RING,
            )
            if writing and on_stop
            else button(
                Icon("arrow-up", size="sm"),
                type="submit",
                aria_label="Send",
                title="Send",
                disabled=not ready,
                className="grid size-9 shrink-0 place-items-center rounded-xl transition forced-colors:border "
                + ACCENT_RING
                + (
                    " cursor-pointer bg-accent text-accent-contrast hover:opacity-85"
                    if ready
                    else " bg-zinc-200 dark:bg-zinc-700 text-zinc-500 dark:text-zinc-400"
                ),
            ),
            className="flex items-center gap-2",
        ),
        on_submit=send,
        className="flex flex-col gap-1.5 rounded-[1.25rem] bg-white dark:bg-zinc-900 p-2 ring-1 ring-inset ring-zinc-950/12 dark:ring-white/[0.17] "
        "shadow-[0_8px_24px_-12px_rgb(24_24_27/0.18)] transition-shadow forced-colors:border has-[textarea:focus]:ring-accent/60",
    )


@component
def Chat(
    messages: list,
    on_send: Callable[[str], None],
    answer: str = "",
    writing: bool = False,
    error: str = "",
    on_stop: Optional[Callable[[], None]] = None,
    on_retry: Optional[Callable[[], None]] = None,
    on_rate: Optional[Callable[[int, str], None]] = None,
    files: Optional[list] = None,
    on_files: Optional[Callable[[list], None]] = None,
    accept: str = "",
    title: str = "",
    on_new: Optional[Callable[[], None]] = None,
    welcome: str = "What would you like to know?",
    suggestions: Optional[list] = None,
    placeholder: str = "Ask a question",
    images: bool = False,
    className: str = "",
):
    """A chat with an AI, or anything that answers in writing::

        ask, asking, error, answer = post("/api/chat", stream="text", then=add_answer)

        Chat(messages, on_send=send, answer=answer, writing=asking, error=error or "", on_stop=stop, on_retry=again)

    `messages` is the chat so far, a list of dicts: `{"role": "user",
    "content": "Hello"}`, and "assistant" for an answer. `on_send` receives
    a new question; add it to `messages` and ask your server. `answer` is the
    one being written while `writing`. Once whole, it goes in `messages`, as
    `then=` above does. Answers are read as `Markdown`, and `images=True`
    shows their pictures.

    With `on_stop` there is a button that stops the answer: keep what came by
    adding it to `messages` with `"stopped": True`. `on_retry` asks the last
    question again, from under the last answer, or when `error` or a stop
    left it with none. `on_rate` receives an answer's place in `messages` and
    "up", "down" or "" for none: keep it there as `"rating"`.

    With `on_files` people can add files: `files` is the list of those
    picked, and `on_files` receives the new one. A question's own files show
    with it, by name: `"files": ["orders.csv"]`. `accept` is as for an
    input: ".csv,image/*".

    Before the first question it shows `welcome` and the `suggestions`, a
    list of questions to press. `title` and `on_new`, a button for a new
    chat, make a header.

    The question box stays usable while an answer is written. Enter sends,
    and Shift and Enter start a new line. The chat follows the answer as it
    grows, until someone scrolls up to read. It is 36rem tall:
    `className="h-full"` fills what it is in."""
    chat = unique_id("chat")
    top, set_top = state(0)
    last = len(messages) - 1
    open_question = last >= 0 and messages[last]["role"] == "user" and not writing

    def newest():
        # The end scrolls into view as it gets the focus, which goes on to the box.
        focus(f"{chat}-end")
        focus(f"{chat}-box")

    def send(text):
        on_send(text)
        newest()

    return div(
        div(
            h2(title, className="min-w-0 flex-1 truncate text-[15px] font-semibold text-zinc-950 dark:text-zinc-50"),
            button(Icon("edit"), type="button", aria_label="New chat", title="New chat", on_click=on_new, className=CHAT_TOOL) if on_new else None,
            className="flex h-14 shrink-0 items-center gap-2 border-b border-zinc-950/[0.07] dark:border-white/10 pr-3 pl-5",
        )
        if title or on_new
        else None,
        div(
            # Upside down, so that it starts at its end and stays there as the
            # answer grows, until someone scrolls up.
            div(
                div(
                    [
                        div(
                            div(
                                span("You said: ", className="sr-only"),
                                ul(
                                    [
                                        li(
                                            Icon("file", size="sm", className="shrink-0"),
                                            span(name, className="truncate"),
                                            key=i,
                                            className="flex max-w-full items-center gap-1.5 text-[13px] font-medium",
                                        )
                                        for i, name in enumerate(message.get("files", []))
                                    ],
                                    aria_label="Files",
                                    className="mb-1.5 flex flex-col gap-1",
                                )
                                if message.get("files", [])
                                else None,
                                message["content"],
                                className="max-w-[85%] rounded-[1.1rem] rounded-br-md bg-zinc-950/[0.07] dark:bg-white/10 px-4 py-2.5 text-sm leading-relaxed "
                                "whitespace-pre-wrap text-zinc-900 dark:text-zinc-100 [overflow-wrap:anywhere] forced-colors:border",
                            )
                            if message["role"] == "user"
                            else None,
                            ChatAnswer(
                                message["content"],
                                stopped=message.get("stopped", False),
                                rating=message.get("rating", ""),
                                on_retry=on_retry,
                                last=i == last,
                                on_rate=on_rate,
                                place=i,
                                images=images,
                            )
                            if message["role"] != "user"
                            else None,
                            key=i,
                            className="flex flex-col items-end" if message["role"] == "user" else "",
                        )
                        for i, message in enumerate(messages)
                    ],
                    # Heard once it is whole, not word by word.
                    div(ChatAnswer(answer, writing=writing, cut=not writing, images=images), aria_live="off") if writing or (open_question and error and answer) else None,
                    div(
                        Icon("warning", size="sm", className="shrink-0") if error else None,
                        p(
                            ("The answer stopped part-way." if answer else error) if error else "This question has no answer yet.",
                            role="alert" if error else None,
                            className="min-w-0 flex-1",
                        ),
                        Button("Try again", icon="refresh", variant="secondary", size="sm", on_click=on_retry) if on_retry else None,
                        className="flex items-center gap-2.5 rounded-xl py-2 pr-2 pl-3.5 text-[13px] leading-snug forced-colors:border "
                        + (
                            "bg-red-50 dark:bg-red-500/10 text-red-700 dark:text-red-300"
                            if error
                            else "bg-zinc-950/5 dark:bg-white/[0.07] text-zinc-600 dark:text-zinc-300"
                        ),
                    )
                    if open_question
                    else None,
                    span(id=f"{chat}-end", tabindex="-1", className="block h-px outline-none"),
                    role="log",
                    aria_label="Messages",
                    className="flex flex-col gap-5 px-5 pt-5",
                )
                if messages
                else div(
                    p(welcome, className="text-lg font-semibold tracking-tight text-balance text-zinc-950 dark:text-zinc-50"),
                    div(
                        [
                            button(
                                one,
                                key=one,
                                type="button",
                                on_click=lambda: send(one),
                                className="cursor-pointer rounded-full bg-white dark:bg-zinc-900 px-3.5 py-1.5 text-[13px] font-medium text-zinc-700 dark:text-zinc-300 "
                                "ring-1 ring-zinc-950/12 dark:ring-white/[0.17] ring-inset transition-colors hover:bg-zinc-50 dark:hover:bg-zinc-800 "
                                "hover:text-zinc-950 dark:hover:text-zinc-50 forced-colors:border " + ACCENT_RING,
                            )
                            for one in suggestions
                        ],
                        className="flex flex-wrap justify-center gap-2",
                    )
                    if suggestions
                    else None,
                    className="m-auto flex flex-col items-center gap-4 px-5 py-6 text-center",
                ),
                on_scroll=set_top,
                tabindex="0",
                role="group",
                aria_label="Conversation",
                className="flex min-h-0 flex-1 flex-col-reverse overflow-y-auto overscroll-contain pb-3 focus-visible:outline-3 focus-visible:-outline-offset-3 "
                "focus-visible:outline-accent/50",
            ),
            button(
                Icon("arrow-down", size="sm"),
                "Newest",
                type="button",
                on_click=newest,
                className="absolute bottom-3 left-1/2 flex h-8 -translate-x-1/2 cursor-pointer items-center gap-1.5 rounded-full bg-accent pr-3.5 pl-2.5 text-[13px] "
                "font-medium text-accent-contrast shadow-lg shadow-zinc-950/25 transition duration-200 starting:translate-y-2 starting:opacity-0 "
                "motion-reduce:transition-none forced-colors:border " + ACCENT_RING,
            )
            if top < -120
            else None,
            className="relative flex min-h-0 flex-1 flex-col",
        ),
        div(
            ChatBox(
                on_send=send,
                id=f"{chat}-box",
                placeholder=placeholder,
                writing=writing,
                on_stop=on_stop,
                files=files,
                on_files=on_files,
                accept=accept,
            ),
            className="shrink-0 px-3 pb-3",
        ),
        className=merge_classes("flex h-[36rem] w-full min-w-0 flex-col overflow-hidden rounded-2xl text-left " + SURFACE, className),
    )
