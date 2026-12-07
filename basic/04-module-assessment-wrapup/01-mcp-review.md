# Lesson: MCP review

**Official lesson:** https://academy.claude.com/courses/introduction-to-model-context-protocol/mcp-review  
**Module:** 4 · ~4 min

## Three primitives — memorize this

![MCP Server Primitives](images/01-mcp-server-primitives.webp)

| Need | Primitive | Controlled by |
| --- | --- | --- |
| Give Claude new capabilities | **Tools** | Model |
| Fetch data for UI / context | **Resources** | App |
| Predefined workflows | **Prompts** | User |

### Tools — model-controlled

Claude decides when to call them. Example: `read_doc_contents`, `edit_document`.

### Resources — app-controlled

Your code decides when to read. Example: `@` injection via `docs://documents...`.

### Prompts — user-controlled

User triggers via `/format` or a UI button.

## Coding recap

| Primitive | Server | Client | CLI trigger |
| --- | --- | --- | --- |
| Tools | `@mcp.tool` | `list_tools` / `call_tool` | natural language |
| Resources | `@mcp.resource` | `read_resource` | `@doc` |
| Prompts | `@mcp.prompt` | `list_prompts` / `get_prompt` | `/command` |
