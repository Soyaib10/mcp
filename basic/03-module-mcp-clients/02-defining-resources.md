# Lesson: Defining resources

**Official lesson:** https://academy.claude.com/courses/introduction-to-model-context-protocol/defining-resources  
**Module:** 3 · ~10 min

## Feature goal — @mentions

![At mention feature](images/03-at-mention-feature.webp)

Typing `@` lists docs; mentioning a doc injects its contents into the prompt.

## Direct vs templated

![Direct vs templated](images/06-direct-vs-templated-resources.webp)

### Direct (static URI)

```python
@mcp.resource("docs://documents", mime_type="application/json")
def list_docs() -> list[str]:
    return list(docs.keys())
```

### Templated (URI params)

```python
@mcp.resource("docs://documents/{doc_id}", mime_type="text/plain")
def fetch_doc(doc_id: str) -> str:
    if doc_id not in docs:
        raise ValueError(f"Doc with id {doc_id} not found")
    return docs[doc_id]
```

## Inspect resources

![Inspector resources](images/07-inspector-resources.webp)

Resources tab → URIs + Templates → Read `docs://documents`.
