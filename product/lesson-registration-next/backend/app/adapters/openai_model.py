"""OpenAI Responses API adapter. Runtime guardrails remain in ``app.ai``.

The adapter sends one request with no tools or stored conversation, enforces the
caller-provided deadline, and never logs request or response content.

Usage is zero only when nothing was sent for certain; the runtime then frees the reservation at once. Any HTTP
answer without usage, a timeout and a line lost half way stay unknown (None), because the provider may have worked.
"""
import json
import socket
import ssl
from collections.abc import Callable, Mapping
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

from app.ports.model_provider import ModelRequest, ModelResult, ModelStatus

Transport = Callable[[str, Mapping[str, str], dict[str, Any], float], tuple[int, Any]]


class NotSent(ConnectionError):
    """No request left this machine: no address, nobody listening, or no trusted connection."""


class _NoRedirect(HTTPRedirectHandler):
    """Another address would get the API key, and its failure would look like a call that was never sent."""

    def redirect_request(self, *args: Any) -> None:
        return None


_OPENER = build_opener(_NoRedirect)
_NOT_SENT = (socket.gaierror, ConnectionRefusedError, ssl.SSLCertVerificationError)


def _http_transport(url: str, headers: Mapping[str, str], payload: dict[str, Any], timeout: float) -> tuple[int, Any]:
    request = Request(url, data=json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8"),
                      headers=dict(headers), method="POST")
    try:
        with _OPENER.open(request, timeout=timeout) as response:
            raw = response.read()
            return response.status, json.loads(raw)
    except HTTPError as exc:
        # Error bodies may contain prompt echoes or provider diagnostics; they are not needed here.
        exc.close()
        return exc.code, None
    except URLError as exc:
        if isinstance(exc.reason, (TimeoutError, socket.timeout)):
            raise TimeoutError from None
        if isinstance(exc.reason, _NOT_SENT):
            raise NotSent from None
        raise ConnectionError from None
    except (json.JSONDecodeError, UnicodeDecodeError):
        return 200, None


def _usage(body: Any) -> tuple[int | None, int | None]:
    if not isinstance(body, Mapping) or not isinstance(body.get("usage"), Mapping):
        return None, None
    usage = body["usage"]
    input_tokens, output_tokens = usage.get("input_tokens"), usage.get("output_tokens")
    if not isinstance(input_tokens, int) or isinstance(input_tokens, bool) or input_tokens < 0:
        input_tokens = None
    if not isinstance(output_tokens, int) or isinstance(output_tokens, bool) or output_tokens < 0:
        output_tokens = None
    return input_tokens, output_tokens


def _output_text(body: Mapping[str, Any]) -> tuple[str | None, bool]:
    output = body.get("output")
    if not isinstance(output, list):
        return None, False
    texts: list[str] = []
    refused = False
    for item in output:
        if not isinstance(item, Mapping):
            return None, False
        if item.get("type") == "function_call":
            return None, False
        if item.get("type") != "message":
            continue
        content = item.get("content")
        if not isinstance(content, list):
            return None, False
        for part in content:
            if not isinstance(part, Mapping):
                return None, False
            if part.get("type") == "refusal":
                refused = True
            elif part.get("type") == "output_text" and isinstance(part.get("text"), str):
                texts.append(part["text"])
            else:
                return None, False
    return ("".join(texts) if texts else None), refused


class OpenAIResponsesProvider:
    """Single-call OpenAI provider with a configurable model and injectable transport for tests."""

    endpoint = "https://api.openai.com/v1/responses"

    def __init__(self, api_key: str, model: str, *, transport: Transport = _http_transport) -> None:
        if not isinstance(api_key, str) or not api_key.strip():
            raise ValueError("OpenAI API key is required")
        if not isinstance(model, str) or not model.strip():
            raise ValueError("OpenAI model is required")
        self._api_key = api_key.strip()
        self._model = model.strip()
        self._transport = transport
        self._endpoint = self.endpoint

    def generate(self, request: ModelRequest) -> ModelResult:
        if request.timeout_seconds <= 0 or request.max_output_tokens <= 0:
            return ModelResult(ModelStatus.TIMEOUT, input_tokens=0, output_tokens=0)
        agent = request.agent.lower()
        if not agent.isascii() or not agent.replace("_", "").isalnum():
            return ModelResult(ModelStatus.INVALID_OUTPUT, input_tokens=0, output_tokens=0)
        payload = {
            "model": self._model,
            "instructions": request.instructions,
            "input": json.dumps(request.input, ensure_ascii=False, separators=(",", ":")),
            "max_output_tokens": request.max_output_tokens,
            "store": False,
            "text": {"format": {"type": "json_schema", "name": f"agent_{agent}",
                                 "strict": True, "schema": request.output_schema}},
        }
        headers = {"Authorization": f"Bearer {self._api_key}", "Content-Type": "application/json"}
        try:
            http_status, body = self._transport(self._endpoint, headers, payload, request.timeout_seconds)
        except TimeoutError:
            return ModelResult(ModelStatus.TIMEOUT)
        except NotSent:
            return ModelResult(ModelStatus.UNAVAILABLE, input_tokens=0, output_tokens=0)
        except (ConnectionError, OSError, socket.timeout):
            return ModelResult(ModelStatus.UNAVAILABLE)
        except Exception:
            return ModelResult(ModelStatus.UNAVAILABLE)

        if not isinstance(http_status, int) or http_status < 200 or http_status >= 300:
            status = ModelStatus.INVALID_OUTPUT if http_status in (400, 422) else ModelStatus.UNAVAILABLE
            return ModelResult(status)
        if not isinstance(body, Mapping):
            return ModelResult(ModelStatus.INVALID_OUTPUT)
        input_tokens, output_tokens = _usage(body)
        if body.get("status") != "completed":
            return ModelResult(ModelStatus.INVALID_OUTPUT, input_tokens=input_tokens, output_tokens=output_tokens)
        text, refused = _output_text(body)
        if refused:
            return ModelResult(ModelStatus.REFUSED, input_tokens=input_tokens, output_tokens=output_tokens)
        if text is None:
            return ModelResult(ModelStatus.INVALID_OUTPUT, input_tokens=input_tokens, output_tokens=output_tokens)
        try:
            output = json.loads(text)
        except (json.JSONDecodeError, TypeError):
            return ModelResult(ModelStatus.INVALID_OUTPUT, input_tokens=input_tokens, output_tokens=output_tokens)
        if not isinstance(output, dict):
            return ModelResult(ModelStatus.INVALID_OUTPUT, input_tokens=input_tokens, output_tokens=output_tokens)
        return ModelResult(ModelStatus.OK, output, input_tokens, output_tokens)
