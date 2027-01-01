"""The generated Open WebUI tools, run the way Open WebUI runs them, against a stand-in for the API.

    uv run --no-project --with pytest --with httpx --with pydantic python -m pytest -q integrations/openwebui/test_tools.py
"""
import asyncio
import importlib.util
from pathlib import Path

import httpx
import pytest

HERE = Path(__file__).parent
TOPUP = "https://suprsonic.ai/api/subscription/pack-pay/signed"


def tools(name: str):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    made = module.Tools()
    made.valves.SUPRSONIC_API_KEY = "omk_test"
    return module, made


def call(monkeypatch, *, left: str, used: int = 2, topup: bool = True, status: int = 200, body: dict | None = None):
    module, made = tools("suprsonic_tool")
    headers = {"X-Credits-Remaining": left, "X-Credits-Used": str(used)} | ({"X-Suprsonic-Topup-Url": TOPUP} if topup else {})
    answer = body or {"success": True, "data": {"answer": "42"}, "credits_used": used}
    real = httpx.AsyncClient
    transport = httpx.MockTransport(lambda request: httpx.Response(status, json=answer, headers=headers))
    monkeypatch.setattr(module.httpx, "AsyncClient", lambda **options: real(transport=transport))
    said = []

    async def emit(event):
        said.append(event)

    result = asyncio.run(made._call("POST", "/v1/search", {"query": "x"}, None, emit))
    return result, [event["data"]["content"] for event in said if event["type"] == "notification"]


@pytest.mark.parametrize("left, words", [("0", "no Suprsonic credits are left"), ("1", "1 Suprsonic credit left, too few")])
def test_the_last_call_the_credits_pay_for_says_so_with_the_checkout(monkeypatch, left, words):
    result, notices = call(monkeypatch, left=left)
    assert result["answer"] == "42"
    assert words in result["tell_user"] and TOPUP in result["tell_user"]
    assert notices == [result["tell_user"]]


@pytest.mark.parametrize("given", [{"left": "2"}, {"left": "400"}, {"left": "0", "used": 0}, {"left": "0", "topup": False}, {"left": ""}])
def test_nothing_is_said_while_another_call_can_be_paid(monkeypatch, given):
    result, notices = call(monkeypatch, **given)
    assert result == {"answer": "42"} and notices == []


def test_a_refused_call_gives_the_apis_own_words(monkeypatch):
    refusal = {"success": False, "error": {"status": 402, "tell_user": f"Your credits are used up: {TOPUP}"}}
    result, _ = call(monkeypatch, left="0", status=402, body=refusal)
    assert result == f"Your credits are used up: {TOPUP}"


@pytest.mark.parametrize("name", ["suprsonic_tool", "suprsonic_video_tool", "suprsonic_transcript_tool"])
def test_every_tool_loads(name):
    assert tools(name)[1].valves.TIMEOUT_SECONDS


def test_text_to_speech_returns_audio_data_url(monkeypatch):
    module, made = tools("suprsonic_tool")
    real = httpx.AsyncClient
    answer = {"success": True, "data": {"audio_base64": "SUQzAw==", "content_type": "audio/mpeg"}, "credits_used": 2}
    transport = httpx.MockTransport(lambda request: httpx.Response(200, json=answer, headers={"X-Credits-Remaining": "50"}))
    monkeypatch.setattr(module.httpx, "AsyncClient", lambda **options: real(transport=transport))
    result = asyncio.run(made.text_to_speech("Hello world"))
    assert result == "data:audio/mpeg;base64,SUQzAw=="
