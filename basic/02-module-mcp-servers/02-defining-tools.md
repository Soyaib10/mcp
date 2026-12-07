# Lesson: Defining tools with MCP

**Official lesson:** https://academy.claude.com/courses/introduction-to-model-context-protocol/defining-tools-with-mcp  
**Module:** 2 · ~7 min  
**Code snapshot after this:** `code/01-after-tools`

## What the DocumentMCP server looks like

![Document MCP tools](images/02-document-mcp-tools.webp)

Server exposes tools that read/update docs (pdf, xlsx, txt, md, …). In the starter project docs live in an in-memory dict.

## Big idea

With Python SDK (`FastMCP`), tools = normal functions + `@mcp.tool`. SDK builds JSON schemas from type hints + Pydantic `Field` descriptions.

## Implement now

In `mcp_server.py`:

1. `from pydantic import Field`
2. Add `@mcp.tool` `read_doc_contents(doc_id)`
3. Add `@mcp.tool` `edit_document(doc_id, old_str, new_str)`

### Reader

```python
@mcp.tool(
    name="read_doc_contents",
    description="Read the contents of a document and return it as a string.",
)
def read_document(
    doc_id: str = Field(description="Id of the document to read"),
):
    if doc_id not in docs:
        raise ValueError(f"Doc with id {doc_id} not found")
    return docs[doc_id]
```

### Editor

```python
@mcp.tool(
    name="edit_document",
    description="Edit a document by replacing a string in the documents content with a new string",
)
def edit_document(
    doc_id: str = Field(description="Id of the document that will be edited"),
    old_str: str = Field(description="The text to replace. Must match exactly, including whitespace"),
    new_str: str = Field(description="The new text to insert in place of the old text"),
):
    if doc_id not in docs:
        raise ValueError(f"Doc with id {doc_id} not found")
    docs[doc_id] = docs[doc_id].replace(old_str, new_str)
```

## Why Field descriptions matter

Claude uses them to choose arguments. Vague descriptions → bad tool calls.

## Verify

Next lesson: **Inspector**. Peek: `code/01-after-tools/mcp_server.py`
