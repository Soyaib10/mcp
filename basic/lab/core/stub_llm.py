from types import SimpleNamespace


class StubLLM:
    """Temporary stand-in until a real LLM is chosen."""

    def add_user_message(self, messages, message):
        content = getattr(message, "content", message)
        messages.append({
            "role": "user",
            "content": content,
        })

    def add_assistant_message(
        self, messages, message
    ):
        messages.append({
            "role": "assistant",
            "content": message.content,
        })

    def text_from_message(self, message):
        return "\n".join(
            block.text
            for block in message.content
            if block.type == "text"
        )

    def chat(self, messages, tools=None):
        if not messages:
            last = "(empty)"
        else:
            last = messages[-1]["content"]
        if isinstance(last, list):
            last = "\n".join(
                p.get("text", "")
                for p in last
                if isinstance(p, dict)
            )
        return SimpleNamespace(
            stop_reason="end_turn",
            content=[
                SimpleNamespace(
                    type="text",
                    text=(
                        "No LLM connected yet.\n"
                        f"Prompt sent:\n{last}"
                    ),
                )
            ],
        )
