import asyncio
import os
from contextlib import AsyncExitStack
from pathlib import Path

from dotenv import load_dotenv

from core.cli import CliApp
from core.cli_chat import CliChat
from core.gemini import Gemini
from mcp_client import MCPClient

load_dotenv(Path(__file__).parent / ".env")


async def main():
    api_key = os.getenv("GEMINI_API_KEY", "")
    model = os.getenv(
        "GEMINI_MODEL", "gemini-2.5-flash"
    )
    if not api_key:
        raise SystemExit(
            "Set GEMINI_API_KEY in .env"
        )

    llm = Gemini(model=model, api_key=api_key)
    clients = {}

    async with AsyncExitStack() as stack:
        doc_client = (
            await stack.enter_async_context(
                MCPClient(
                    command="uv",
                    args=["run", "mcp_server.py"],
                )
            )
        )
        clients["doc_client"] = doc_client

        chat = CliChat(
            doc_client=doc_client,
            clients=clients,
            claude_service=llm,
        )
        cli = CliApp(chat)
        await cli.initialize()
        await cli.run()


if __name__ == "__main__":
    asyncio.run(main())
