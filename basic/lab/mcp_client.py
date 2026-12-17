import asyncio
import json
from contextlib import AsyncExitStack
from typing import Optional

from mcp import (
    ClientSession,
    StdioServerParameters,
    types,
)
from mcp.client.stdio import stdio_client
from pydantic import AnyUrl


class MCPClient:
    def __init__(
        self,
        command: str,
        args: list[str],
        env: Optional[dict] = None,
    ):
        self._command = command
        self._args = args
        self._env = env
        self._exit_stack = AsyncExitStack()
        self._session: ClientSession | None = None

    async def connect(self):
        params = StdioServerParameters(
            command=self._command,
            args=self._args,
            env=self._env,
        )
        transport = stdio_client(params)
        streams = (
            await self._exit_stack
            .enter_async_context(transport)
        )
        read, write = streams
        session = ClientSession(read, write)
        self._session = (
            await self._exit_stack
            .enter_async_context(session)
        )
        await self._session.initialize()

    async def cleanup(self):
        await self._exit_stack.aclose()
        self._session = None

    async def __aenter__(self):
        await self.connect()
        return self

    async def __aexit__(self, *exc):
        await self.cleanup()

    def session(self) -> ClientSession:
        if self._session is None:
            raise RuntimeError("Not connected")
        return self._session

    async def list_tools(self) -> list[types.Tool]:
        result = await self.session().list_tools()
        return result.tools

    async def call_tool(
        self,
        tool_name: str,
        tool_input: dict,
    ) -> types.CallToolResult:
        return await self.session().call_tool(
            tool_name, tool_input
        )

    async def read_resource(self, uri: str):
        result = await self.session().read_resource(
            AnyUrl(uri)
        )
        resource = result.contents[0]
        if isinstance(
            resource,
            types.TextResourceContents,
        ):
            if resource.mimeType == "application/json":
                return json.loads(resource.text)
            return resource.text

    async def list_prompts(
        self,
    ) -> list[types.Prompt]:
        result = await self.session().list_prompts()
        return result.prompts

    async def get_prompt(
        self,
        prompt_name: str,
        args: dict[str, str],
    ) -> list[types.PromptMessage]:
        result = await self.session().get_prompt(
            prompt_name, args
        )
        return result.messages


async def main() -> None:
    async with MCPClient(
        command="uv",
        args=["run", "mcp_server.py"],
    ) as client:
        tools = await client.list_tools()
        for tool in tools:
            print(tool.name)

        result = await client.call_tool(
            "read_doc_contents",
            {"doc_id": "report.pdf"},
        )
        for block in result.content:
            print(block.text)

        names = await client.read_resource(
            "docs://documents"
        )
        print(names)

        text = await client.read_resource(
            "docs://documents/report.pdf"
        )
        print(text)

        prompts = await client.list_prompts()
        for p in prompts:
            print(p.name)

        messages = await client.get_prompt(
            "format", {"doc_id": "report.pdf"}
        )
        for m in messages:
            print(m.content.text)


if __name__ == "__main__":
    asyncio.run(main())
