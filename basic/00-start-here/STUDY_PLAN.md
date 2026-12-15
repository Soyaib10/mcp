# Coding Study Plan — Intro to MCP

Goal: finish the Claude Academy MCP course **while coding**, not just watching.

Recommended pace: **4 sessions × ~60–90 minutes**, or one focused afternoon.

![Study roadmap](../diagrams/04-study-roadmap.jpg)

Official Anthropic screenshots live under each module’s `images/` folder (see `../diagrams/PHOTO_INDEX.md`).

## Prerequisites (do before Session 1)

- [ ] Python **3.10–3.13**
- [ ] `uv` installed (recommended) — https://github.com/astral-sh/uv
- [ ] Node.js **22.19+** (needed for MCP Inspector)
- [ ] Anthropic API key
- [ ] Open official course tab: https://academy.claude.com/courses/introduction-to-model-context-protocol/

### Setup your working project

```bash
# Recommended: use the hands-on project in this track
cd basic/project

# Or start from the starter snapshot
# cp -R basic/code/00-starter /somewhere/mcp-learn && cd /somewhere/mcp-learn

# Or unzip the official starter
# unzip basic/original-zips/cli_project-starter.zip -d /somewhere/mcp-learn

# Configure
cp .env.example .env   # then set ANTHROPIC_API_KEY
uv venv && source .venv/bin/activate
uv pip install -e .
```

Sanity check (chat may not use tools yet — that’s expected):

```bash
uv run main.py
```

---

## Session 1 — Concepts (Module 1) · ~60 min

**Watch / read**
1. Welcome + Introducing MCP
2. MCP clients

**Study pack**
- [`../01-module-introduction/01-introducing-mcp.md`](../01-module-introduction/01-introducing-mcp.md)
- [`../01-module-introduction/02-mcp-clients.md`](../01-module-introduction/02-mcp-clients.md)

**Code along**
- No coding yet. Sketch the architecture by hand:
  - User → Host app → MCP Client → MCP Server → external service → Claude

**Checkpoint**
- [ ] Explain what problem MCP solves (integration burden)
- [ ] Explain transport-agnostic communication (stdio / HTTP / WS)
- [ ] Name the two core tool messages: `ListTools*` and `CallTool*`

---

## Session 2 — Build the server (Module 2) · ~75 min

**Watch / read**
1. Project setup
2. Defining tools with MCP
3. The server inspector

**Study pack**
- [`../02-module-mcp-servers/01-project-setup.md`](../02-module-mcp-servers/01-project-setup.md)
- [`../02-module-mcp-servers/02-defining-tools.md`](../02-module-mcp-servers/02-defining-tools.md)
- [`../02-module-mcp-servers/03-server-inspector.md`](../02-module-mcp-servers/03-server-inspector.md)

**Code along (in your working project)**
1. In `mcp_server.py`, implement:
   - `read_doc_contents`
   - `edit_document`
2. Compare with [`../code/01-after-tools/mcp_server.py`](../code/01-after-tools/mcp_server.py) only if stuck.
3. Test with inspector:

```bash
mcp dev mcp_server.py
# or without uv:
# npx @modelcontextprotocol/inspector mcp run mcp_server.py
```

**Checkpoint**
- [ ] Inspector connects and lists both tools
- [ ] `read_doc_contents` returns `report.pdf` text
- [ ] `edit_document` then re-read shows the change

---

## Session 3A — Client tools (Module 3 start) · ~45 min

**Watch / read**
1. Implementing a client

**Study pack**
- [`../03-module-mcp-clients/01-implementing-a-client.md`](../03-module-mcp-clients/01-implementing-a-client.md)

**Code along**
1. Implement in `mcp_client.py`:
   - `list_tools`
   - `call_tool`
2. Temporarily print tools from `mcp_client.py` main harness
3. Run:

```bash
uv run mcp_client.py
uv run main.py
# Ask: What is the contents of the report.pdf document?
```

**Checkpoint**
- [ ] `list_tools` prints tool schemas
- [ ] Chat answers using `read_doc_contents` (not guessing)

Compare: [`../code/02-after-client-tools`](../code/02-after-client-tools)

---

## Session 3B — Resources (Module 3 middle) · ~45 min

**Watch / read**
1. Defining resources
2. Accessing resources

**Study pack**
- [`../03-module-mcp-clients/02-defining-resources.md`](../03-module-mcp-clients/02-defining-resources.md)
- [`../03-module-mcp-clients/03-accessing-resources.md`](../03-module-mcp-clients/03-accessing-resources.md)

**Code along**
1. Server: add direct + templated resources
2. Client: implement `read_resource` with MIME handling
3. In CLI, try `@report.pdf`

**Checkpoint**
- [ ] Inspector Resources tab shows URI + template
- [ ] `@` autocomplete lists docs
- [ ] Content is injected without a tool call

Compare: [`../code/03-after-resources`](../code/03-after-resources)

---

## Session 3C — Prompts (Module 3 end) · ~45 min

**Watch / read**
1. Defining prompts
2. Prompts in the client

**Study pack**
- [`../03-module-mcp-clients/04-defining-prompts.md`](../03-module-mcp-clients/04-defining-prompts.md)
- [`../03-module-mcp-clients/05-prompts-in-the-client.md`](../03-module-mcp-clients/05-prompts-in-the-client.md)

**Code along**
1. Server: add `format` prompt (optional: also add a `summarize` prompt — TODO in starter)
2. Client: implement `list_prompts` + `get_prompt`
3. In CLI: type `/` → choose `format` → pick a doc (space then enter)

**Checkpoint**
- [ ] Slash commands list prompts
- [ ] Format workflow edits a doc via tools
- [ ] Your project matches [`../code/04-after-prompts-complete`](../code/04-after-prompts-complete)

---

## Session 4 — Review + assessment (Module 4) · ~45 min

**Watch / read**
1. MCP review
2. Final assessment on MCP (on Claude Academy)

**Study pack**
- [`../04-module-assessment-wrapup/01-mcp-review.md`](../04-module-assessment-wrapup/01-mcp-review.md)
- [`../04-module-assessment-wrapup/02-quiz-prep.md`](../04-module-assessment-wrapup/02-quiz-prep.md)

**Code challenge (optional stretch)**
- Add a second prompt: `summarize`
- Add a third tool: `create_document`
- Or connect a second MCP server script via `main.py` argv

**Checkpoint**
- [ ] Can choose tools vs resources vs prompts correctly
- [ ] Pass final assessment on the course site
- [ ] Fill [`../checklists/progress.md`](../checklists/progress.md)

---

## How to study “along with coding”

For every lesson:

1. **Watch once** for the idea (don’t code yet).
2. **Pause** and implement the smallest next TODO yourself.
3. **Verify** with Inspector / CLI / print harness.
4. **Diff** against the matching snapshot only after you try.
5. **Write 2–3 lines** in `checklists/progress.md` about what you learned.

Rule: never open `code/04-after-prompts-complete` first. Struggle a bit — that’s the course.

---

## Suggested calendar

| Day | Focus |
| --- | --- |
| Day 1 | Sessions 1 + 2 (concepts + tools + inspector) |
| Day 2 | Sessions 3A + 3B (client + resources) |
| Day 3 | Sessions 3C + 4 (prompts + review + quiz) |

Total active time: ~4–5 hours.
