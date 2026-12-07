# Lesson: Prompts in the client

**Official lesson:** https://academy.claude.com/courses/introduction-to-model-context-protocol  
**Module:** 3 · ~3 min  
**Code snapshot after this:** `code/04-after-prompts-complete`

## CLI slash command

![CLI format](images/12-cli-format-slash.webp)

Type `/format` → pick a doc (Space then Enter).

## Implement client methods

```python
async def list_prompts(self) -> list[types.Prompt]:
    result = await self.session().list_prompts()
    return result.prompts

async def get_prompt(self, prompt_name, args: dict[str, str]):
    result = await self.session().get_prompt(prompt_name, args)
    return result.messages
```

## UX note

1. Type `/`  
2. Arrow to `format`  
3. Press **Space** (not Enter) for options  
4. Highlight doc → Enter  

## Full-stack check

```bash
uv run main.py
# /format → deposition.md
# @report.pdf tell me the key point
```
