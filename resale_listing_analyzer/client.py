"""Client for OpenAI-compatible chat completion endpoints."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class ChatMessage:
    role: str
    content: str


@dataclass(frozen=True)
class ChatCompletion:
    content: str
    model: str


class LLMClientError(RuntimeError):
    """Raised when the model endpoint is unreachable or returns an error."""


def chat_completion(
    *,
    endpoint: str,
    model: str,
    messages: Iterable[ChatMessage],
    timeout: float = 30.0,
    temperature: float = 0.3,
) -> ChatCompletion:
    """POST a chat completion to an OpenAI-compatible endpoint."""
    url = endpoint.rstrip("/") + "/chat/completions"
    payload = {
        "model": model,
        "messages": [{"role": m.role, "content": m.content} for m in messages],
        "temperature": temperature,
        "stream": False,
    }
    body = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=body,
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read()
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise LLMClientError(f"endpoint returned HTTP {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise LLMClientError(f"could not reach endpoint {url}: {exc}") from exc

    try:
        data = json.loads(raw.decode("utf-8"))
    except json.JSONDecodeError as exc:
        raise LLMClientError(f"endpoint returned invalid JSON: {raw[:200]!r}") from exc

    try:
        content = data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise LLMClientError(f"unexpected completion response shape: {data!r}") from exc

    return ChatCompletion(content=str(content), model=str(data.get("model", model)))
