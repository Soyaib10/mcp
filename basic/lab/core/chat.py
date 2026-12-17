from typing import Any

from core.tools import ToolManager
from mcp_client import MCPClient


class Chat:
    def __init__(
        self,
        claude_service: Any,
        clients: dict[str, MCPClient],
    ):
        self.claude_service = claude_service
        self.clients = clients
        self.messages: list[dict] = []

    async def _process_query(self, query: str):
        self.messages.append({
            "role": "user",
            "content": query,
        })

    async def run(self, query: str) -> str:
        final_text_response = ""

        await self._process_query(query)

        while True:
            response = self.claude_service.chat(
                messages=self.messages,
                tools=(
                    await ToolManager
                    .get_all_tools(self.clients)
                ),
            )
            self.claude_service.add_assistant_message(
                self.messages, response
            )

            if response.stop_reason == "tool_use":
                print(
                    self.claude_service
                    .text_from_message(response)
                )
                parts = (
                    await ToolManager
                    .execute_tool_requests(
                        self.clients, response
                    )
                )
                self.claude_service.add_user_message(
                    self.messages, parts
                )
            else:
                final_text_response = (
                    self.claude_service
                    .text_from_message(response)
                )
                break

        return final_text_response
