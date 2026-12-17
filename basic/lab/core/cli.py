from typing import List, Optional

from prompt_toolkit import PromptSession
from prompt_toolkit.completion import (
    Completer,
    Completion,
)
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.styles import Style
from prompt_toolkit.history import InMemoryHistory
from prompt_toolkit.auto_suggest import (
    AutoSuggest,
    Suggestion,
)
from prompt_toolkit.document import Document
from prompt_toolkit.buffer import Buffer

from core.cli_chat import CliChat


class CommandAutoSuggest(AutoSuggest):
    def __init__(self, prompts: List):
        self.prompts = prompts
        self.prompt_dict = {
            p.name: p for p in prompts
        }

    def get_suggestion(
        self,
        buffer: Buffer,
        document: Document,
    ) -> Optional[Suggestion]:
        text = document.text

        if not text.startswith("/"):
            return None

        parts = text[1:].split()

        if len(parts) == 1:
            cmd = parts[0]

            if cmd in self.prompt_dict:
                prompt = self.prompt_dict[cmd]
                if prompt.arguments:
                    return Suggestion(
                        f" {prompt.arguments[0].name}"
                    )

        return None


class UnifiedCompleter(Completer):
    def __init__(self):
        self.prompts = []
        self.prompt_dict = {}
        self.resources = []

    def update_prompts(self, prompts: List):
        self.prompts = prompts
        self.prompt_dict = {
            p.name: p for p in prompts
        }

    def update_resources(self, resources: List):
        self.resources = resources

    def get_completions(
        self, document, complete_event
    ):
        text = document.text
        before = document.text_before_cursor

        if "@" in before:
            pos = before.rfind("@")
            prefix = before[pos + 1:]
            for doc_id in self.resources:
                if doc_id.lower().startswith(
                    prefix.lower()
                ):
                    yield Completion(
                        doc_id,
                        start_position=-len(prefix),
                        display=doc_id,
                        display_meta="Resource",
                    )
            return

        if not text.startswith("/"):
            return

        parts = text[1:].split()

        if (
            len(parts) <= 1
            and not text.endswith(" ")
        ):
            prefix = parts[0] if parts else ""
            for p in self.prompts:
                if p.name.startswith(prefix):
                    yield Completion(
                        p.name,
                        start_position=-len(prefix),
                        display=f"/{p.name}",
                        display_meta=p.description or "",
                    )
            return

        if len(parts) == 1 and text.endswith(" "):
            if parts[0] in self.prompt_dict:
                for doc_id in self.resources:
                    yield Completion(
                        doc_id,
                        start_position=0,
                        display=doc_id,
                    )
            return

        if len(parts) >= 2:
            doc_prefix = parts[-1]
            for doc_id in self.resources:
                if doc_id.lower().startswith(
                    doc_prefix.lower()
                ):
                    yield Completion(
                        doc_id,
                        start_position=-len(doc_prefix),
                        display=doc_id,
                    )


class CliApp:
    def __init__(self, agent: CliChat):
        self.agent = agent
        self.resources = []
        self.prompts = []

        self.completer = UnifiedCompleter()
        self.command_autosuggester = (
            CommandAutoSuggest([])
        )
        self.kb = KeyBindings()

        @self.kb.add("/")
        def _(event):
            buf = event.app.current_buffer
            if (
                buf.document.is_cursor_at_the_end
                and not buf.text
            ):
                buf.insert_text("/")
                buf.start_completion(
                    select_first=False
                )
            else:
                buf.insert_text("/")

        @self.kb.add("@")
        def _(event):
            buf = event.app.current_buffer
            buf.insert_text("@")
            if buf.document.is_cursor_at_the_end:
                buf.start_completion(
                    select_first=False
                )

        @self.kb.add(" ")
        def _(event):
            buf = event.app.current_buffer
            text = buf.text
            buf.insert_text(" ")
            if text.startswith("/"):
                parts = text[1:].split()
                if len(parts) == 1:
                    buf.start_completion(
                        select_first=False
                    )

        self.history = InMemoryHistory()
        self.session = PromptSession(
            completer=self.completer,
            history=self.history,
            key_bindings=self.kb,
            style=Style.from_dict({
                "prompt": "#aaaaaa",
                "completion-menu.completion": (
                    "bg:#222222 #ffffff"
                ),
                "completion-menu.completion.current": (
                    "bg:#444444 #ffffff"
                ),
            }),
            complete_while_typing=True,
            complete_in_thread=True,
            auto_suggest=self.command_autosuggester,
            reserve_space_for_menu=4,
        )

    async def initialize(self):
        await self.refresh_resources()
        await self.refresh_prompts()

    async def refresh_resources(self):
        try:
            docs = (
                await self.agent.list_docs_ids()
            )
            self.resources = docs
            self.completer.update_resources(docs)
        except Exception as e:
            print(f"Error refreshing resources: {e}")

    async def refresh_prompts(self):
        try:
            prompts = (
                await self.agent.list_prompts()
            )
            self.prompts = prompts
            self.completer.update_prompts(prompts)
            self.command_autosuggester = (
                CommandAutoSuggest(prompts)
            )
            self.session.auto_suggest = (
                self.command_autosuggester
            )
        except Exception as e:
            print(f"Error refreshing prompts: {e}")

    async def run(self):
        while True:
            try:
                text = (
                    await self.session
                    .prompt_async("> ")
                )
                if not text.strip():
                    continue
                reply = await self.agent.run(text)
                print(f"\nResponse:\n{reply}")
            except (KeyboardInterrupt, EOFError):
                break
