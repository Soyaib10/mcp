# MCP

Claude Academy–aligned Model Context Protocol course materials.

## 1. Basic

Intro track — study pack + small coding lab.

- [`basic/`](basic/) — study pack, modules, checkpoints
- [`basic/lab/`](basic/lab/) — hands-on MCP server + client project
- SDK: MCP Python SDK v1 (`FastMCP`)

```bash
cd basic/lab
cp .env.example .env   # then set ANTHROPIC_API_KEY
uv venv && source .venv/bin/activate
uv pip install -e .
```

## 2. Advanced

Placeholder for advanced MCP topics — multi-server setups, remote transports,
auth, production patterns.

- [`advanced/`](advanced/)
- Coming next.

## 3. rooms-mcp

Meeting-room booking MCP server — the main hands-on project, covering
Lessons 1–13 of the Claude Academy course.

- [`rooms-mcp/`](rooms-mcp/) — server code
- [`rooms-mcp/learning-guide.html`](rooms-mcp/learning-guide.html) — **the
  proper way to learn this track.** Open it in a browser. Interactive Bangla
  guide with 18 chapters, animated flows, quizzes, glossary. Read this, not
  only code.
- SDK: MCP Python SDK v2 (`MCPServer`)

### Layout (layers)

```
rooms_mcp/
  main.py            entry point — run streamable HTTP
  config.py          env settings (BOOKING_API_URL, BOOKING_API_KEY, ISSUER_URL)
  mcp/               interface layer
    server.py        composition root — wire auth + service + handlers
    tools.py         find_available_rooms, book_room, hold_room, confirm_booking
    resources.py     agenda://spring-workshop
    prompts.py       book_team_meeting
  services/
    booking.py       business rules — availability, booking, holds, progress, errors
    holds.py         in-memory hold store (TTL + owner-scoped + one-time)
  clients/
    booking_api.py   HTTP calls to the booking API
  auth/
    provider.py      in-memory test OAuth provider (learning only)
```

Dependencies point inward: `mcp` → `services` → `clients`. Auth sits beside `mcp`.

### Run

```bash
cd rooms-mcp
uv run python dev/mock_booking_api.py   # terminal 1 — mock booking API
uv run python server.py                 # terminal 2 — MCP server
```

Server: `http://127.0.0.1:8000/mcp`. Config comes from `.env`
(`BOOKING_API_URL`, `BOOKING_API_KEY`).

### What it covers (all 13 lessons)

1. **MCP basics** — client ↔ server, JSON-RPC, tools vs resources vs prompts
2. **First booking tool** — `find_available_rooms` end-to-end
3. **Choosing the right primitive** — tool, resource, or prompt
4. **Tool design** — input schema, annotations, hidden `ctx`
5. **Good errors** — actionable `ToolError` messages that guide Claude
6. **Resources** — `agenda://spring-workshop` fresh data by URI
7. **Prompts** — `book_team_meeting` reusable workflow
8. **Availability rules** — filtering, people count, booked slots
9. **Client / LLM loop** — own MCP client calling tools
10. **Testing + transport** — Inspector, mock booking API, Claude Code
    connector, stdio → HTTP
11. **Auth** — OAuth 2.1 + PKCE, discovery, DCR, token identity
    - Metadata: `/.well-known/oauth-protected-resource/mcp`,
      `/.well-known/oauth-authorization-server`
    - Endpoints: `/register`, `/authorize`, `/token`
    - User token is never forwarded downstream; server uses `BOOKING_API_KEY`
12. **State across calls** — `hold_room` → `hold_id` → `confirm_booking`;
    owner-scoped, 300s TTL, one-time use
13. **Long-running progress** — `ctx.report_progress(progress, total)` after
    each downstream step (`1/2`, `2/2`); client must send `_meta.progressToken`
