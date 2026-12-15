import asyncio
import json
from contextlib import AsyncExitStack

from mcp import ClientSession, StdioServerParameters, types
from mcp.client.stdio import stdio_client
from pydantic import AnyUrl


class MCPClient:
    def __init__(self, command: str, args: list[str]):
        self._command = command
        self._args = args
        self._exit_stack = AsyncExitStack()
        self._session: ClientSession | None = None

    async def __aenter__(self):
        params = StdioServerParameters(
            command=self._command,
            args=self._args,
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
        return self

    async def __aexit__(self, *exc):
        await self._exit_stack.aclose()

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
        arguments: dict,
    ) -> types.CallToolResult:
        return await self.session().call_tool(
            tool_name, arguments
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


async def main() -> None:
    async with MCPClient(
        command="uv",
        args=["run", "server.py"],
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


asyncio.run(main())

