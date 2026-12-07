# Lesson: Implementing a client

**Official lesson:** https://academy.claude.com/courses/introduction-to-model-context-protocol/implementing-a-client  
**Module:** 3 · ~7 min  
**Code snapshot after this:** `code/02-after-client-tools`

## Client architecture

![Client session](images/01-client-session-architecture.webp)

- **MCP Client** — your wrapper class  
- **Client Session** — real connection (SDK)

## Where the client sits in the flow

![Client list and call](images/02-client-list-and-call-tools.webp)

Host uses client to **list tools** for Claude, then **call tools** when Claude asks.

## Implement

```python
async def list_tools(self) -> list[types.Tool]:
    result = await self.session().list_tools()
    return result.tools

async def call_tool(self, tool_name: str, tool_input: dict) -> types.CallToolResult | None:
    return await self.session().call_tool(tool_name, tool_input)
```

## Test

```python
async with MCPClient(command="uv", args=["run", "mcp_server.py"]) as client:
    print(await client.list_tools())
```

```bash
uv run mcp_client.py
uv run main.py
# Ask: What is the contents of the report.pdf document?
```

## Self-check

- [ ] Printed tools include schemas/descriptions  
- [ ] Chat uses the tool instead of hallucinating doc text  
