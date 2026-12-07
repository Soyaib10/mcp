# Lesson: The server inspector

**Official lesson:** https://academy.claude.com/courses/introduction-to-model-context-protocol/the-server-inspector  
**Module:** 2 · ~4 min

## What you’ll see

![Inspector Tools](images/03-inspector-tools.webp)

Connected over STDIO → Tools tab → `read_doc_contents` / `edit_document` → Run Tool.

## Run it

Needs Node.js **22.19+**.

```bash
mcp dev mcp_server.py
# without uv:
# npx @modelcontextprotocol/inspector mcp run mcp_server.py
```

Open printed URL (usually `http://127.0.0.1:6274`).

## Workflow

1. Flip server switch → Connected  
2. Open **Tools**  
3. Select `read_doc_contents` → enter `deposition.md` → Execute  
4. Select `edit_document`, change text, execute  
5. Re-read to confirm state persisted  

## Checkpoint before Module 3

- [ ] Both tools appear  
- [ ] Read works  
- [ ] Edit + read round-trip works  
