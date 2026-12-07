# Lesson: MCP clients

**Official lesson:** https://academy.claude.com/courses/introduction-to-model-context-protocol/mcp-clients  
**Module:** 1 — Introduction · ~5 min video

## Transport agnostic

Same protocol messages can ride on different transports.

### Standard IO (local)

![STDIO transport](images/06-transport-stdio.webp)

### WebSockets (network)

![WebSockets transport](images/07-transport-websockets.webp)

In this course project: `StdioServerParameters` + `stdio_client` launch `mcp_server.py`.

## Message types — discover tools

![ListTools](images/08-list-tools-messages.webp)

`ListToolsRequest` → `ListToolsResult`

## Message types — call a tool

![CallTool](images/09-call-tool-messages.webp)

`CallToolRequest` → `CallToolResult`

## Full end-to-end flow

![Full flow](images/10-full-request-flow.webp)

User asks “What repositories do I have?”

1. User → host  
2. Host asks MCP client for tools  
3. Client ↔ server: ListTools  
4. Host sends query + tools to Claude  
5. Claude chooses a tool  
6. Host asks client to call tool  
7. Client ↔ server: CallTool (server hits external API)  
8. Result returns to Claude  
9. Claude answers user  

## Coding connection

In `mcp_client.py`:

```python
await self.session().list_tools()
await self.session().call_tool(name, args)
```

## Self-check

1. What does transport-agnostic mean?
2. Who decides to call a tool — Claude or the MCP server process alone?
3. Why wrap `ClientSession` in your own class? (lifecycle / cleanup)
