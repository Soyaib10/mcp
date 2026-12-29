# rooms-mcp

Meeting-room booking MCP server.

## Layout (layers)

```
rooms_mcp/
  main.py            entry point — run streamable HTTP
  config.py          env settings (BOOKING_API_URL, BOOKING_API_KEY)
  mcp/               interface layer
    server.py        composition root — wire auth + service + handlers
    tools.py         find_available_rooms, book_room, hold_room, confirm_booking
    resources.py     agenda://spring-workshop
    prompts.py       book_team_meeting
  services/
    booking.py       business rules — availability, booking, holds, errors
    holds.py         in-memory hold store (TTL + owner-scoped + one-time)
  clients/
    booking_api.py   HTTP calls to the booking API
  auth/
    provider.py      in-memory test OAuth provider (learning only)
```

Dependencies point inward: `mcp` → `services` → `clients`. Auth sits beside `mcp`.

## Run

```bash
uv run python server.py          # or: uv run rooms-mcp
```

Local mock booking API (separate terminal):

```bash
uv run python dev/mock_booking_api.py
```
