# Lesson: Introducing MCP

**Official lesson:** https://academy.claude.com/courses/introduction-to-model-context-protocol/introducing-mcp  
**Module:** 1 — Introduction · ~5 min video

## Sample problem — GitHub chat app

![Sample app](images/01-sample-app-github-chat.webp)

Claude needs many tools to answer questions about GitHub data.

## Without MCP — you write every tool

![Tool functions burden](images/02-tool-functions-burden.webp)

Schemas + functions for every GitHub action — you write, test, maintain all of it.

## What MCP does

![MCP shifts burden](images/03-mcp-shifts-burden.webp)

Tool definitions + execution move onto specialized **MCP Servers**.

## MCP Servers

![MCP Servers](images/04-mcp-servers-github.webp)

An MCP Server wraps an outside service (e.g. GitHub) and exposes tools/schemas/functions.

## Architecture overview

![Architecture](images/05-architecture-overview.webp)

Host app → MCP Client → one or more MCP Servers → Outside Services.  
Each server exposes **Tools**, **Prompts**, **Resources**.

## Big idea

MCP is a communication layer that gives Claude tools and context without you hand-writing every integration in your host app.

## Key vocabulary

| Term | Meaning |
| --- | --- |
| Host / Our Server | Your application (here: CLI chat) |
| MCP Client | Protocol bridge inside your app |
| MCP Server | Specialized process exposing tools/resources/prompts |
| Transport | How client↔server talk (stdio, HTTP, WebSocket, …) |

## Common misconception

MCP ≠ tool use.

- **Tool use** = Claude deciding to call a tool
- **MCP** = where those tool definitions/executions live and how they are discovered

## Coding connection

Later you build **DocumentMCP** — in-memory `docs` dict — and a client over **stdio**.

## Self-check

1. Who authors MCP servers? Anyone / often the service provider.
2. Why not call APIs directly? You’d author schemas + wrappers yourself.
3. What three primitives will the server expose? Tools, resources, prompts.
