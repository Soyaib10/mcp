# Verification commands

```bash
# Install
uv venv && source .venv/bin/activate
uv pip install -e .

# Inspector (server only)
mcp dev mcp_server.py

# Client harness
uv run mcp_client.py

# Full chat app
uv run main.py
```

## Manual CLI tests

| Action | Example | Expect |
| --- | --- | --- |
| Tool read | `What is in report.pdf?` | uses `read_doc_contents` |
| Tool edit | `In plan.md replace X with Y` | uses `edit_document` |
| Resource | `@financials.docx summarize` | content injected |
| Prompt | `/format` → pick doc | reformats via tools |

## Diff against snapshots

```bash
diff -u code/01-after-tools/mcp_server.py ~/projects/mcp-learn/mcp_server.py
diff -u code/02-after-client-tools/mcp_client.py ~/projects/mcp-learn/mcp_client.py
diff -u code/03-after-resources/mcp_server.py ~/projects/mcp-learn/mcp_server.py
diff -u code/04-after-prompts-complete/mcp_server.py ~/projects/mcp-learn/mcp_server.py
diff -u code/04-after-prompts-complete/mcp_client.py ~/projects/mcp-learn/mcp_client.py
```
