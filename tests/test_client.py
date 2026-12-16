"""Tests for the LLM client, using a mock OpenAI-compatible endpoint."""

from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from resale_listing_analyzer.client import ChatMessage, LLMClientError, chat_completion


class FakeHandler(BaseHTTPRequestHandler):
    server_version = "FakeLLM/0.1"

    responses = []  # list of (status, body_bytes) consumed in order
    captured_requests = []  # list of parsed request bodies

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length)
        try:
            FakeHandler.captured_requests.append(json.loads(raw.decode("utf-8")))
        except (json.JSONDecodeError, UnicodeDecodeError):
            FakeHandler.captured_requests.append(raw)

        status, body = FakeHandler.responses.pop(0)
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


@pytest.fixture
def fake_endpoint():
    FakeHandler.responses = []
    FakeHandler.captured_requests = []
    server = ThreadingHTTPServer(("127.0.0.1", 0), FakeHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}"
    finally:
        server.shutdown()
        server.server_close()


def test_happy_path(fake_endpoint):
    body = json.dumps(
        {"choices": [{"message": {"content": "Optimized title here"}}], "model": "llama3"}
    ).encode()
    FakeHandler.responses.append((200, body))

    result = chat_completion(
        endpoint=fake_endpoint,
        model="llama3",
        messages=[ChatMessage(role="user", content="Analyze this item.")],
    )

    assert result.content == "Optimized title here"
    assert result.model == "llama3"
    request = FakeHandler.captured_requests[0]
    assert request["model"] == "llama3"
    assert request["stream"] is False
    assert request["messages"][0]["role"] == "user"


def test_http_error(fake_endpoint):
    FakeHandler.responses.append((500, b"internal error"))

    with pytest.raises(LLMClientError):
        chat_completion(
            endpoint=fake_endpoint,
            model="llama3",
            messages=[ChatMessage(role="user", content="hi")],
        )


def test_invalid_json(fake_endpoint):
    FakeHandler.responses.append((200, b"not json"))

    with pytest.raises(LLMClientError):
        chat_completion(
            endpoint=fake_endpoint,
            model="llama3",
            messages=[ChatMessage(role="user", content="hi")],
        )


def test_unreachable_endpoint():
    with pytest.raises(LLMClientError):
        chat_completion(
            endpoint="http://127.0.0.1:1",
            model="llama3",
            messages=[ChatMessage(role="user", content="hi")],
            timeout=2.0,
        )
