"""The codex and claude_code arms must send the model its own reasoning back.

Runs the real LiteLLM bridges against a fake transport (no server, no network):
    uv run --no-project --python 3.12 --with 'litellm[proxy]==1.91.0' python gateway/tests/test_reasoning_replay.py
"""
import asyncio
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
os.environ["HARNESS_RACE_PROFILE"] = str(ROOT / "config" / "inference_profile_hard12_freeinference.json")
os.environ["HARNESS_RACE_AUDIT_DIR"] = tempfile.mkdtemp()
os.environ["LITELLM_LOCAL_MODEL_COST_MAP"] = "True"
sys.path.insert(0, str(ROOT / "gateway"))

import httpx  # noqa: E402
import litellm  # noqa: E402
import race_audit  # noqa: E402

THOUGHT = "I should list the files first."
SENT: list[dict] = []


def _sse() -> bytes:
    n = len(SENT)
    base = {"id": f"c{n}", "object": "chat.completion.chunk", "created": 1, "model": "glm-5.3-flash"}
    deltas = [{"role": "assistant", "reasoning_content": THOUGHT[:10]}, {"reasoning_content": THOUGHT[10:]},
              {"content": "Looking."},
              {"tool_calls": [{"index": 0, "id": f"call_{n}", "type": "function",
                               "function": {"name": "sh", "arguments": "{\"c\": \"ls\"}"}}]}]
    chunks = [dict(base, choices=[{"index": 0, "delta": d, "finish_reason": None}]) for d in deltas]
    chunks.append(dict(base, choices=[{"index": 0, "delta": {}, "finish_reason": "tool_calls"}]))
    chunks.append(dict(base, choices=[], usage={"prompt_tokens": 5, "completion_tokens": 5, "total_tokens": 10}))
    return b"".join(b"data: " + json.dumps(c).encode() + b"\n\n" for c in chunks) + b"data: [DONE]\n\n"


async def fake(self, request):  # noqa: ANN001
    body = json.loads(await request.aread())
    SENT.append(body)
    return httpx.Response(200, headers={"content-type": "text/event-stream"}, content=_sse(), request=request)


httpx.AsyncHTTPTransport.handle_async_request = fake
litellm.disable_aiohttp_transport = True
litellm.callbacks = [race_audit.RaceAudit()]


def router() -> litellm.Router:
    return litellm.Router(model_list=[{"model_name": a, "litellm_params": {
        "model": "openai/glm-5.3-flash", "api_base": "https://upstream.invalid/v1", "api_key": "x",
        "use_chat_completions_api": True}} for a in ("hard12-codex", "claude-haiku-5-5", "hard12-karox6")])


def replayed(body: dict) -> list:
    return [m.get("reasoning_content") for m in body["messages"] if m["role"] == "assistant"]


async def codex(r) -> None:  # noqa: ANN001
    tools = [{"type": "function", "name": "sh", "parameters": {"type": "object", "properties": {}}}]
    items = [{"role": "user", "content": [{"type": "input_text", "text": "go"}]}]
    for _ in range(3):
        stream = await r.aresponses(model="hard12-codex", input=items, tools=tools, stream=True, store=False)
        async for event in stream:
            if os.environ.get("DEBUG"):
                print(str(event)[:260])
            item = getattr(event, "item", None)
            if getattr(event.type, "value", event.type) == "response.output_item.done" and item.type == "function_call":
                call = item.call_id
        items += [{"type": "message", "role": "assistant", "content": [{"type": "output_text", "text": "Looking."}]},
                  {"type": "function_call", "call_id": call, "name": "sh", "arguments": "{\"c\": \"ls\"}"},
                  {"type": "function_call_output", "call_id": call, "output": "a.py"}]


async def claude(r) -> None:  # noqa: ANN001
    tools = [{"name": "sh", "description": "shell", "input_schema": {"type": "object", "properties": {}}}]
    messages = [{"role": "user", "content": "go"}]
    for _ in range(3):
        stream = await r.aanthropic_messages(model="claude-haiku-5-5", messages=messages, tools=tools,
                                             max_tokens=100, stream=True)
        raw = b"".join([c if isinstance(c, bytes) else str(c).encode() async for c in stream]).decode()
        events = [json.loads(line[5:]) for line in raw.splitlines() if line.startswith("data:")]
        call = next(e["content_block"]["id"] for e in events
                    if e.get("type") == "content_block_start" and e["content_block"]["type"] == "tool_use")
        messages += [{"role": "assistant", "content": [
                        {"type": "thinking", "thinking": THOUGHT, "signature": ""},
                        {"type": "text", "text": "Looking."},
                        {"type": "tool_use", "id": call, "name": "sh", "input": {"c": "ls"}}]},
                     {"role": "user", "content": [{"type": "tool_result", "tool_use_id": call, "content": "a.py"}]}]


async def main() -> None:
    r = router()
    for name, turns in (("codex", codex), ("claude", claude)):
        SENT.clear()
        getattr(race_audit, "_REASONING", {}).clear()
        await turns(r)
        got = replayed(SENT[-1])
        print(name, got)
        assert got == [THOUGHT, THOUGHT], (name, got, SENT[-1]["messages"])
        assert [m["role"] for m in SENT[-1]["messages"]] == ["user"] + ["assistant", "tool"] * 2, SENT[-1]["messages"]
        assert all(m["content"] == "Looking." for m in SENT[-1]["messages"] if m["role"] == "assistant")
    await asyncio.sleep(0.3)
    rows = [json.loads(line) for line in (race_audit.audit_dir() / "audit.jsonl").read_text().splitlines()]
    assert rows[-1]["sent"]["reasoning_messages"] == rows[-1]["sent"]["call_messages"] == 2, rows[-1]
    # A chat arm's request leaves as it came.
    msgs = [{"role": "assistant", "content": "x", "tool_calls": [{"id": "call_1", "type": "function",
             "function": {"name": "sh", "arguments": "{}"}}]}, {"role": "tool", "tool_call_id": "call_1", "content": "y"}]
    SENT.clear()
    async for _ in await r.acompletion(model="hard12-karox6", messages=msgs, stream=True):
        pass
    assert replayed(SENT[-1]) == [None]
    print("OK")


asyncio.run(main())
