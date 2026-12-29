"""Entry point for the rooms MCP server."""

from rooms_mcp.config import load_settings
from rooms_mcp.mcp.server import build_server


def main() -> None:
    server = build_server(load_settings())
    server.run(transport="streamable-http")


if __name__ == "__main__":
    main()
