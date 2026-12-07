# Lesson: Defining prompts

**Official lesson:** https://academy.claude.com/courses/introduction-to-model-context-protocol/defining-prompts  
**Module:** 3 · ~8 min

## Prompts sit on the MCP server

![Architecture prompts](images/08-architecture-prompts-highlight.webp)

## Why use prompts?

![User vs eval prompt](images/09-user-vs-eval-prompt.webp)

User might type `Convert report.pdf to markdown`.  
A thoroughly-eval’d server prompt gets more consistent results.

## Definition + code shape

![Prompt definition](images/10-prompt-definition.webp)

```python
from mcp.server.fastmcp.prompts import base

@mcp.prompt(
    name="format",
    description="Rewrites the contents of the document in Markdown format.",
)
def format_document(
    doc_id: str = Field(description="Id of the document to format"),
) -> list[base.Message]:
    prompt = f"""
    Your goal is to reformat a document to be written with markdown syntax.
    <document_id>{doc_id}</document_id>
    Use the 'edit_document' tool to edit the document.
    """
    return [base.UserMessage(prompt)]
```

## Test in Inspector

![Inspector prompts](images/11-inspector-prompts.webp)

Prompts tab → `format` → Get Prompt → see interpolated messages.

## Stretch TODO

Also implement a `summarize` prompt (starter TODO).
