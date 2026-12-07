# Prerequisites & Environment

## Knowledge

- Basic Python (functions, dicts, type hints)
- Async/await familiarity helps for the client
- API request/response basics (JSON)

## Tools

| Tool | Why |
| --- | --- |
| Python 3.10–3.13 | Course runtime |
| uv | Fast installs + `uv run` |
| Node.js 22.19+ | MCP Inspector UI |
| Anthropic API key | CLI chat in later lessons |
| Code editor | Edit `mcp_server.py` / `mcp_client.py` |

## Project files you’ll touch most

| File | Role |
| --- | --- |
| `mcp_server.py` | DocumentMCP server: tools, resources, prompts |
| `mcp_client.py` | Thin wrapper over MCP `ClientSession` |
| `main.py` | Wires Claude + MCP client into the CLI |
| `core/` | Chat loop, tool conversion, prompt-toolkit UI |
| `.env` | `ANTHROPIC_API_KEY`, `CLAUDE_MODEL`, `USE_UV` |

## Install (uv)

```bash
uv venv
source .venv/bin/activate
uv pip install -e .
```

## Install (pip)

```bash
python -m venv .venv
source .venv/bin/activate
pip install "anthropic<1" python-dotenv prompt-toolkit "mcp[cli]>=1.8.0,<2"
# set USE_UV=0 in .env
```

## SDK version warning

Use MCP SDK **v1** for this course (`mcp[cli]<2`).
v2 renamed `FastMCP` → `MCPServer`.
