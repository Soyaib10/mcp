# Final assessment prep

![Primitives](images/01-mcp-server-primitives.webp)

**Official quiz:** https://academy.claude.com/courses/introduction-to-model-context-protocol/final-assessment-on-mcp

Take the quiz on Claude Academy after this review. Below are practice prompts — answers at the bottom.

## Practice questions

1. MCP primarily moves which burden away from your host app?
2. Name two transports MCP can use.
3. Which message pair discovers tools?
4. Who decides to invoke a tool — Claude, host UI, or MCP server process alone?
5. When should you prefer a **resource** over a **tool** for document contents?
6. What does a templated resource URI look like in this project?
7. What does an MCP prompt function return?
8. Which primitive is user-controlled?
9. Why use Pydantic `Field(description=...)` on tool args?
10. Which SDK major version does this course target for `FastMCP`?

## Hands-on proof before quiz

- [ ] Inspector: tools + resources + prompts all visible
- [ ] `uv run main.py` can read via tools
- [ ] `@` injects a document
- [ ] `/format` runs the prompt workflow

## Answers

1. Tool/schema + execution integration burden  
2. e.g. stdio, HTTP, WebSockets  
3. `ListToolsRequest` / `ListToolsResult`  
4. Claude (model-controlled), host orchestrates the call  
5. When the **app** should fetch/inject context (UI, @mentions), not wait for the model  
6. `docs://documents/{doc_id}`  
7. A list of messages (`UserMessage` / assistant messages)  
8. Prompts  
9. Helps Claude choose correct arguments  
10. v1 (`mcp[cli]<2`)
