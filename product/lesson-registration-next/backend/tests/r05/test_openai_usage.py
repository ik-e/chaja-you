"""Which failed model calls certainly used nothing, and which stay unknown (real sockets, no OpenAI call)."""

import socket
import threading
from datetime import UTC, datetime, timedelta

import pytest

from app.adapters.openai_model import OpenAIResponsesProvider
from app.ai.runtime import AgentProfile, AIRuntime, Invocation
from app.ports.model_provider import ModelRequest

NOW = datetime(2026, 12, 23, tzinfo=UTC)
ANY = {"type": "object"}


@pytest.fixture(autouse=True)
def no_proxy(monkeypatch):
    for name in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY", "all_proxy", "ALL_PROXY"):
        monkeypatch.delenv(name, raising=False)


@pytest.fixture
def server():
    """Reads the request, then answers with the given bytes (nothing = hang up)."""
    opened = []

    def start(answer, received=None):
        listener = socket.create_server(("127.0.0.1", 0))
        opened.append(listener)

        def serve():
            try:
                while True:
                    line, _ = listener.accept()
                    with line:
                        data = line.recv(65536)
                        if received is not None:
                            received.append(data)
                        line.sendall(answer)
            except OSError:
                pass

        threading.Thread(target=serve, daemon=True).start()
        return f"http://127.0.0.1:{listener.getsockname()[1]}/"

    yield start
    for listener in opened:
        listener.close()


def closed_port():
    with socket.create_server(("127.0.0.1", 0)) as listener:
        return f"http://127.0.0.1:{listener.getsockname()[1]}/"


def provider(url):
    result = OpenAIResponsesProvider("test-key", "test-model")
    result._endpoint = url
    return result


def usage(url, **changes):
    values = {"agent": "A2", "instructions": "x", "input": {}, "output_schema": ANY,
              "max_output_tokens": 10, "timeout_seconds": 3.0, **changes}
    result = provider(url).generate(ModelRequest(**values))
    return result.input_tokens, result.output_tokens


def reply(status):
    return f"HTTP/1.1 {status}\r\nContent-Length: 2\r\nConnection: close\r\n\r\n{{}}".encode()


def test_nothing_sent_is_zero():
    assert usage(closed_port()) == (0, 0)  # nobody listening
    assert usage("http://no-such-host.invalid/") == (0, 0)  # no address
    assert usage(closed_port(), timeout_seconds=0) == (0, 0)  # refused before sending
    assert usage(closed_port(), agent="A 2") == (0, 0)


@pytest.mark.parametrize("answer", [b"", reply("400 Bad"), reply("401 No"), reply("429 Busy"), reply("500 Broken")])
def test_anything_that_may_have_arrived_stays_unknown(server, answer):
    assert usage(server(answer)) == (None, None)


@pytest.mark.parametrize("status", [301, 302, 303, 307, 308])
def test_a_moved_address_is_not_followed(server, status):
    def moved(target):
        return f"HTTP/1.1 {status} Moved\r\nLocation: {target}\r\nContent-Length: 0\r\nConnection: close\r\n\r\n".encode()

    other = []
    assert usage(server(moved(server(reply("200 OK"), other)))) == (None, None)
    assert other == []  # no request, so no API key either
    assert usage(server(moved(closed_port()))) == (None, None)  # the first server did get the call


def run(url, calls):
    profile = AgentProfile("A2", frozenset({"t"}), ANY, ANY, "x", 3000, 600)
    runtime = AIRuntime(provider(url), {"p": profile}, lambda: NOW)
    statuses = [
        runtime.invoke(Invocation(f"i{n}", "t", "A2", "p", 1, {}, NOW + timedelta(seconds=3), True)).status
        for n in range(calls)
    ]
    return statuses, runtime


def test_unsent_calls_never_fill_the_pool_and_unknown_ones_still_do(server):
    statuses, runtime = run(closed_port(), 40)
    assert set(statuses) == {"provider_failure"} and runtime.retained == {} and runtime._reserved == 0
    statuses, runtime = run(server(reply("429 Busy")), 28)
    assert statuses.count("provider_failure") == 27 and statuses[-1] == "capacity_exceeded"
    assert len(runtime.retained) == 27
