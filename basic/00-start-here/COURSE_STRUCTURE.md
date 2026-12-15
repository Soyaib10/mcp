# Official course structure → this pack

Source: [Introduction to Model Context Protocol](https://academy.claude.com/courses/introduction-to-model-context-protocol/)  
Instructor: Stephen Grider · Anthropic / Claude Academy · ~4 hours · 4 modules

## Module ↔ lesson ↔ pack map

### Module 1 — Introduction (~1h)

| # | Official lesson | Pack notes | Coding |
| --- | --- | --- | --- |
| 1 | Introducing MCP | `01-module-introduction/01-introducing-mcp.md` | Sketch architecture |
| 2 | MCP clients | `01-module-introduction/02-mcp-clients.md` | Trace ListTools/CallTool flow |

Official images: `01-module-introduction/images/`

### Module 2 — Hands-on with MCP servers (~1h)

| # | Official lesson | Pack notes | Coding |
| --- | --- | --- | --- |
| 1 | Project setup | `02-module-mcp-servers/01-project-setup.md` | Setup starter + `.env` |
| 2 | Defining tools with MCP | `02-module-mcp-servers/02-defining-tools.md` | → `code/01-after-tools` |
| 3 | The server inspector | `02-module-mcp-servers/03-server-inspector.md` | `mcp dev mcp_server.py` |

### Module 3 — Connecting with MCP clients (~1h)

| # | Official lesson | Pack notes | Coding |
| --- | --- | --- | --- |
| 1 | Implementing a client | `03-module-mcp-clients/01-implementing-a-client.md` | → `code/02-after-client-tools` |
| 2 | Defining resources | `03-module-mcp-clients/02-defining-resources.md` | server resources |
| 3 | Accessing resources | `03-module-mcp-clients/03-accessing-resources.md` | → `code/03-after-resources` |
| 4 | Defining prompts | `03-module-mcp-clients/04-defining-prompts.md` | `@mcp.prompt` |
| 5 | Prompts in the client | `03-module-mcp-clients/05-prompts-in-the-client.md` | → `code/04-after-prompts-complete` |

Official images: `03-module-mcp-clients/images/` + review slide in module 4

### Module 4 — Assessment and Wrap Up (~30m)

| # | Official lesson | Pack notes | Coding |
| --- | --- | --- | --- |
| 1 | MCP review | `04-module-assessment-wrapup/01-mcp-review.md` | Decide primitive correctly |
| 2 | Final assessment on MCP | `04-module-assessment-wrapup/02-quiz-prep.md` | Take quiz on Academy |

## Learning outcomes (official)

By the end you can:

- Explain MCP architecture and transport-agnostic messaging
- Build an MCP server with Python SDK decorators
- Implement document tools with `Field` descriptions
- Use MCP Inspector to debug
- Define direct + templated resources
- Read resources from a client with MIME handling
- Build prompts and consume them from a client
- Choose tools vs resources vs prompts correctly

## Artifacts from your Downloads folder (optional)

Keep official zips locally under `basic/original-zips/` if you want them (folder is gitignored):

- `cli_project-starter.zip` (from `cli_project-nyyqxfy9.zip`)
- `cli_project-COMPLETE.zip` (from `cli_project_COMPLETE-b23twvys.zip`)

Day-to-day learning uses `basic/project/` plus local snapshots under `basic/code/`.


## Official screenshots

Each module folder has an `images/` directory with renamed course screenshots. See `diagrams/PHOTO_INDEX.md` for the original `sectionNNN` → lesson mapping.
