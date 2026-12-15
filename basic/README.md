# MCP — Basic

Introduction to Model Context Protocol — study pack.

Course root: [`../`](../). Hands-on code: [`project/`](project/).

Organized companion for the Claude Academy course:
https://academy.claude.com/courses/introduction-to-model-context-protocol/

This pack turns the official `cli_project` starter + complete zips into a **step-by-step coding study path** with diagrams, lesson notes, checkpoints, and working code snapshots.

## Quick start

1. Open [`00-start-here/STUDY_PLAN.md`](00-start-here/STUDY_PLAN.md) — your day-by-day plan.
2. Copy [`code/00-starter`](code/00-starter) to a working folder (or use [`project/`](project/)).
3. Put your Anthropic API key in `.env`.
4. Follow modules **01 → 04** while coding along.
5. Compare your work to the matching snapshot under `code/` when stuck.

## What’s inside

| Folder | Purpose |
| --- | --- |
| `00-start-here/` | Study plan, prerequisites, how to learn with code |
| `01-module-introduction/` | Concepts: what MCP is, clients, message flow |
| `02-module-mcp-servers/` | Project setup, tools, MCP Inspector |
| `03-module-mcp-clients/` | Client, resources, prompts |
| `04-module-assessment-wrapup/` | Review, quiz prep, next steps |
| `diagrams/` | Extra diagrams + `PHOTO_INDEX.md` |
| `*/images/` | Official Claude Academy lesson screenshots |
| `code/` | Incremental snapshots (starter → complete; local, gitignored) |
| `checklists/` | Progress + verification checklists |
| `project/` | Hands-on working project (tracked) |
| `original-zips/` | Optional local copy of official starter/complete zips (gitignored) |

## Course map (official structure)

```
Module 1 — Introduction
  • Introducing MCP
  • MCP clients

Module 2 — Hands-on with MCP servers
  • Project setup
  • Defining tools with MCP
  • The server inspector

Module 3 — Connecting with MCP clients
  • Implementing a client
  • Defining resources
  • Accessing resources
  • Defining prompts
  • Prompts in the client

Module 4 — Assessment and Wrap Up
  • MCP review
  • Final assessment
```

## Code snapshots (learn by building)

| Snapshot | After lesson | You should have |
| --- | --- | --- |
| `code/00-starter` | Before coding | TODOs only |
| `code/01-after-tools` | Defining tools | `read_doc_contents`, `edit_document` |
| `code/02-after-client-tools` | Implementing a client | `list_tools`, `call_tool` |
| `code/03-after-resources` | Resources | server resources + `read_resource` |
| `code/04-after-prompts-complete` | Prompts | full server + client |

## Important SDK note

This course uses **MCP Python SDK v1** (`mcp[cli]>=1.8.0,<2`).
In v2, `FastMCP` was renamed to `MCPServer`. Keep the course pin until you intentionally upgrade.

## Official course

- Course: https://academy.claude.com/courses/introduction-to-model-context-protocol/
- Instructor: Stephen Grider (Anthropic Academy)
- Duration: ~4 hours (self-paced)
- Project: in-memory Document MCP server + CLI chat client
