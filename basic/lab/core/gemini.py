import json
import urllib.error
import urllib.request
import uuid
from types import SimpleNamespace

_ALLOWED_SCHEMA_KEYS = {
    "type",
    "description",
    "properties",
    "required",
    "items",
    "enum",
    "nullable",
    "format",
    "minimum",
    "maximum",
    "minItems",
    "maxItems",
}


def _get(obj, key, default=None):
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


def _clean_schema(schema):
    if not isinstance(schema, dict):
        return schema
    out = {}
    for k, v in schema.items():
        if k not in _ALLOWED_SCHEMA_KEYS:
            continue
        if k == "properties" and isinstance(v, dict):
            out[k] = {
                name: _clean_schema(sub)
                for name, sub in v.items()
            }
        elif k == "items":
            out[k] = _clean_schema(v)
        elif k == "type" and isinstance(v, list):
            out[k] = v[0] if v else "string"
        else:
            out[k] = v
    return out


class Gemini:
    def __init__(self, model: str, api_key: str):
        self.model = model
        self.api_key = api_key
        self._tool_names: dict[str, str] = {}

    def add_user_message(self, messages, message):
        content = getattr(message, "content", message)
        messages.append({
            "role": "user",
            "content": content,
        })

    def add_assistant_message(
        self, messages, message
    ):
        messages.append({
            "role": "assistant",
            "content": message.content,
        })

    def text_from_message(self, message):
        return "".join(
            block.text
            for block in message.content
            if block.type == "text"
        )

    def _convert_messages(self, messages):
        contents = []
        for msg in messages:
            role = (
                "user"
                if msg["role"] == "user"
                else "model"
            )
            content = msg["content"]

            if isinstance(content, str):
                parts = [{"text": content}]
            else:
                parts = []
                for block in content:
                    btype = _get(block, "type")
                    if btype == "text":
                        p = {
                            "text": _get(
                                block, "text", ""
                            )
                        }
                        sig = _get(
                            block, "thought_signature"
                        )
                        if sig:
                            p["thoughtSignature"] = sig
                        parts.append(p)
                    elif btype == "tool_use":
                        name = _get(block, "name", "")
                        args = _get(
                            block, "input", {}
                        )
                        bid = _get(block, "id", "")
                        self._tool_names[bid] = name
                        p = {
                            "functionCall": {
                                "name": name,
                                "args": args,
                            }
                        }
                        sig = _get(
                            block, "thought_signature"
                        )
                        if sig:
                            p["thoughtSignature"] = sig
                        parts.append(p)
                    elif btype == "tool_result":
                        tid = _get(
                            block, "tool_use_id", ""
                        )
                        name = self._tool_names.get(
                            tid, ""
                        )
                        text = _get(
                            block, "content", ""
                        )
                        parts.append({
                            "functionResponse": {
                                "name": name,
                                "response": {
                                    "content": text
                                },
                            }
                        })
            contents.append({
                "role": role,
                "parts": parts,
            })
        return contents

    def _convert_tools(self, tools):
        if not tools:
            return None
        declarations = []
        for t in tools:
            declarations.append({
                "name": t["name"],
                "description": t.get(
                    "description", ""
                ),
                "parameters": _clean_schema(
                    t["input_schema"]
                ),
            })
        return [{
            "functionDeclarations": declarations
        }]

    def _parse_response(self, payload):
        candidates = payload.get("candidates") or []
        if not candidates:
            raise RuntimeError(
                f"No candidates: {payload}"
            )
        parts = (
            candidates[0]
            .get("content", {})
            .get("parts", [])
        )
        blocks = []
        has_tool = False
        for part in parts:
            sig = part.get("thoughtSignature")
            if "text" in part:
                blocks.append(SimpleNamespace(
                    type="text",
                    text=part["text"],
                    thought_signature=sig,
                ))
            elif "functionCall" in part:
                fc = part["functionCall"]
                has_tool = True
                blocks.append(SimpleNamespace(
                    type="tool_use",
                    id=f"call_{uuid.uuid4().hex[:8]}",
                    name=fc.get("name", ""),
                    input=fc.get("args", {}),
                    thought_signature=sig,
                ))
        return SimpleNamespace(
            stop_reason=(
                "tool_use" if has_tool else "end_turn"
            ),
            content=blocks,
        )

    def chat(self, messages, tools=None, **kwargs):
        body = {
            "contents": self._convert_messages(
                messages
            ),
        }
        gemini_tools = self._convert_tools(tools)
        if gemini_tools:
            body["tools"] = gemini_tools

        url = (
            "https://generativelanguage.googleapis"
            f".com/v1beta/models/{self.model}"
            ":generateContent"
        )
        req = urllib.request.Request(
            url,
            data=json.dumps(body).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": self.api_key,
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req) as resp:
                payload = json.loads(
                    resp.read().decode("utf-8")
                )
        except urllib.error.HTTPError as e:
            detail = e.read().decode(
                "utf-8", "replace"
            )
            raise RuntimeError(
                f"Gemini API error {e.code}: "
                f"{detail}"
            ) from e

        return self._parse_response(payload)
