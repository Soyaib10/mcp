from typing import List, Tuple

from mcp.types import Prompt, PromptMessage

from core.chat import Chat
from mcp_client import MCPClient


class CliChat(Chat):
    def __init__(
        self,
        doc_client: MCPClient,
        clients: dict[str, MCPClient],
        claude_service,
    ):
        super().__init__(
            clients=clients,
            claude_service=claude_service,
        )
        self.doc_client = doc_client

    async def list_prompts(self) -> list[Prompt]:
        return await self.doc_client.list_prompts()

    async def list_docs_ids(self) -> list[str]:
        return await self.doc_client.read_resource(
            "docs://documents"
        )

    async def get_doc_content(
        self, doc_id: str
    ) -> str:
        return await self.doc_client.read_resource(
            f"docs://documents/{doc_id}"
        )

    async def get_prompt(
        self,
        command: str,
        doc_id: str,
    ) -> list[PromptMessage]:
        return await self.doc_client.get_prompt(
            command, {"doc_id": doc_id}
        )

    async def _extract_resources(
        self, query: str
    ) -> str:
        mentions = [
            word[1:]
            for word in query.split()
            if word.startswith("@")
        ]
        doc_ids = await self.list_docs_ids()
        mentioned_docs: list[Tuple[str, str]] = []

        for doc_id in doc_ids:
            if doc_id in mentions:
                content = await self.get_doc_content(
                    doc_id
                )
                mentioned_docs.append(
                    (doc_id, content)
                )

        return "".join(
            f'\n<document id="{doc_id}">\n'
            f"{content}\n</document>\n"
            for doc_id, content in mentioned_docs
        )

    async def _process_command(
        self, query: str
    ) -> bool:
        if not query.startswith("/"):
            return False

        words = query.split()
        if len(words) < 2:
            print("Usage: /<prompt> <doc_id>")
            return False

        command = words[0].replace("/", "")
        try:
            messages = await self.doc_client.get_prompt(
                command, {"doc_id": words[1]}
            )
        except Exception as e:
            print(f"Error: {e}")
            return False
        self.messages += (
            convert_prompt_messages_to_message_params(
                messages
            )
        )
        return True

    async def _process_query(self, query: str):
        if await self._process_command(query):
            return

        added_resources = (
            await self._extract_resources(query)
        )
        prompt = (
            "The user has a question:\n"
            f"<query>{query}</query>\n\n"
            "The following context may be useful "
            "in answering their question:\n"
            f"<context>{added_resources}</context>\n\n"
            "Note the user's query might contain "
            "references to documents like "
            "'@report.pdf'. The '@' is only a way "
            "of mentioning the doc. The actual name "
            "of the document would be 'report.pdf'. "
            "If the document content is included in "
            "this prompt, you don't need to use an "
            "additional tool to read the document.\n"
            "Answer the user's question directly "
            "and concisely. Don't refer to the "
            "provided context in any way.\n"
        )
        self.messages.append({
            "role": "user",
            "content": prompt,
        })


def convert_prompt_message_to_message_param(
    prompt_message: PromptMessage,
) -> dict:
    role = (
        "user"
        if prompt_message.role == "user"
        else "assistant"
    )
    content = prompt_message.content

    if isinstance(content, str):
        text = content
    else:
        text = getattr(content, "text", "")
        if not text and isinstance(content, dict):
            text = content.get("text", "")

    return {"role": role, "content": text}


def convert_prompt_messages_to_message_params(
    prompt_messages: List[PromptMessage],
) -> List[dict]:
    return [
        convert_prompt_message_to_message_param(msg)
        for msg in prompt_messages
    ]
