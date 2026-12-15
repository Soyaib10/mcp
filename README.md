# MCP

Claude Academy–aligned Model Context Protocol course materials.

| Track | Path | Status |
| --- | --- | --- |
| **Basic** | [`basic/`](basic/) | Introduction to MCP — study pack + coding project |
| **Advanced** | [`advanced/`](advanced/) | Coming next |

## Start (Basic)

1. Study plan: [`basic/00-start-here/STUDY_PLAN.md`](basic/00-start-here/STUDY_PLAN.md)
2. Hands-on project: [`basic/project/`](basic/project/)

```bash
cd basic/project
cp .env.example .env   # then set ANTHROPIC_API_KEY
uv venv && source .venv/bin/activate
uv pip install -e .
uv run main.py
```
