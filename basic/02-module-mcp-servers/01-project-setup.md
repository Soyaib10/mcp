# Lesson: Project setup

**Official lesson:** Project setup (Hands-on with MCP servers)  
**Module:** 2 · ~3 min

## Important architecture note

![Both client and server](images/01-both-client-and-server.png)

Real products usually implement **either** a client **or** a server.  
This course builds **both** so you see how they talk.

## What you’re building

A CLI document chatbot:

- **MCP server** (`mcp_server.py`) — in-memory docs + tools/resources/prompts
- **MCP client** (`mcp_client.py`) — talk to that server
- **Host** (`main.py` + `core/`) — Claude chat UX (`@` docs, `/` prompts)

## Setup steps

1. Start from `code/00-starter` or `original-zips/cli_project-starter.zip`
2. Set `ANTHROPIC_API_KEY` in `.env`
3. Install with uv (recommended) or pip
4. Run `uv run main.py` once to confirm the CLI boots

## Next coding TODO

Open `mcp_server.py` — starter docs + TODO comments. Next lesson adds **tools**.
