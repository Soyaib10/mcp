# Lesson: Accessing resources

**Official lesson:** https://academy.claude.com/courses/introduction-to-model-context-protocol/accessing-resources  
**Module:** 3 · ~5 min  
**Code snapshot after this:** `code/03-after-resources`

## Autocomplete flow

![Read resource autocomplete](images/05-read-resource-autocomplete.webp)

`ReadResourceRequest` for `docs://documents` → list of doc names → UI autocomplete.

## Context injection (no tool call)

![Context injection](images/04-resource-context-injection.webp)

App fetches doc content and wraps it into the prompt sent to Claude.

## Implement `read_resource`

```python
import json
from pydantic import AnyUrl

async def read_resource(self, uri: str) -> Any:
    result = await self.session().read_resource(AnyUrl(uri))
    resource = result.contents[0]

    if isinstance(resource, types.TextResourceContents):
        if resource.mimeType == "application/json":
            return json.loads(resource.text)
        return resource.text
```

## CLI test

Type `@` → pick a doc → content injected without Claude needing a tool call.

## Why this matters

- Tools = model decides when to fetch  
- Resources = app decides (UI / known context)  
