"""Transparent recording gateway in front of the Anthropic Messages API (lane `sonnet`).

    python3 anthropic_tap.py            (started by ci_run.sh; env below)

Unlike the LiteLLM lanes it changes NOTHING in a request: body, beta headers, effort,
max_tokens and thinking blocks go upstream byte for byte as the CLI wrote them, and the reply
goes back as it came. It only swaps the local key for the real one and records everything:
  <dir>/audit.jsonl            one line per request (settings, usage, times, cost; no content)
  <dir>/raw/<arm>.requests.jsonl   full request bodies, with request number and time
  <dir>/raw/<arm>.responses.jsonl  full replies (raw SSE text), status and headers
The arm is the URL prefix: http://127.0.0.1:14000/a/<arm>/v1/messages.

Env: TAP_KEY (local key), ANTHROPIC_API_KEY, HARNESS_RACE_AUDIT_DIR, TAP_BUDGET_USD (the job stops
being served above it), TAP_FAKE=1 (a scripted model, no upstream call, $0), TAP_PORT.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import os
import re
import time
from pathlib import Path

import aiohttp
from aiohttp import web

UPSTREAM = "https://api.anthropic.com"
DIR = Path(os.environ["HARNESS_RACE_AUDIT_DIR"])
RAW = DIR / "raw"
KEY = os.environ["TAP_KEY"]
REAL = os.environ.get("ANTHROPIC_API_KEY", "")
FAKE = os.environ.get("TAP_FAKE") == "1"
BUDGET = float(os.environ.get("TAP_BUDGET_USD") or 0)
ALLOWED = {"v1/messages", "v1/messages/count_tokens"}
# USD per 1M: input, cache write 5 min, cache write 1 h, cache read, output (list, 2026-12-10).
PRICES = [(re.compile(r"sonnet-5"), (2.0, 2.5, 4.0, 0.10, 10.0)),
          (re.compile(r"haiku-5"), (0.10, 0.125, 0.20, 0.01, 0.50)),
          (re.compile(r"opus-5-[56]"), (4.0, 5.0, 8.0, 0.20, 20.0))]
STATE = {"n": 0, "spent": 0.0, "stopped": False}
LAST: dict[tuple, dict] = {}


def price(model: str, usage: dict) -> float | None:
    p = next((p for rx, p in PRICES if rx.search(model or "")), None)
    if p is None:
        return None
    made = usage.get("cache_creation") or {}
    w1h = made.get("ephemeral_1h_input_tokens") or 0
    w5m = (usage.get("cache_creation_input_tokens") or 0) - w1h
    fresh, read = usage.get("input_tokens") or 0, usage.get("cache_read_input_tokens") or 0
    cost = (fresh * p[0] + w5m * p[1] + w1h * p[2] + read * p[3] + (usage.get("output_tokens") or 0) * p[4]) / 1e6
    if "haiku-5" in model and fresh + w5m + w1h + read > 100_000:
        cost *= 5
    return cost


def write(path: Path, record: dict) -> None:
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def context(arm: str) -> dict:
    try:
        return json.loads((DIR / "context" / f"{arm}.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def bare(value):
    """Without cache marks, which may move between requests without being an edit."""
    if isinstance(value, dict):
        return {k: bare(v) for k, v in value.items() if k != "cache_control"}
    return [bare(v) for v in value] if isinstance(value, list) else value


def digest(value) -> str:
    return hashlib.sha256(json.dumps(bare(value), sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]


def shape(arm: str, task: str, body: dict) -> dict:
    """Settings and form of a request, and whether it only appends to an earlier one."""
    msgs = body.get("messages") or []
    tools = body.get("tools") or []
    kinds: dict[str, int] = {}
    for m in msgs:
        for b in m["content"] if isinstance(m.get("content"), list) else [{"type": "text"}]:
            kinds[f"{m.get('role')}.{b.get('type')}"] = kinds.get(f"{m.get('role')}.{b.get('type')}", 0) + 1
    hashes = [digest(m) for m in msgs]
    out = {k: body[k] for k in ("model", "max_tokens", "stream", "thinking", "output_config", "tool_choice",
                                "temperature", "context_management", "speed", "service_tier") if k in body}
    out.update(keys=sorted(body), messages_count=len(msgs), tools_count=len(tools),
               tool_names=[t.get("name") or t.get("type") for t in tools], blocks=kinds,
               system_sha=digest(body.get("system")), tools_sha=digest(tools),
               system_chars=len(json.dumps(body.get("system") or "", ensure_ascii=False)),
               tools_chars=len(json.dumps(tools, ensure_ascii=False)), body_chars=len(json.dumps(body)))
    root = (arm, task, out["system_sha"], hashes[0] if hashes else "")
    old = LAST.get(root)
    if old:
        same = 0
        for a, b in zip(old["hashes"], hashes):
            if a != b:
                break
            same += 1
        # a message that grew at the end (blocks appended to the last user turn) is no edit
        out["history"] = {"prev": len(old["hashes"]), "same": same, "edited": same < len(old["hashes"]) - 1,
                          "tools_changed": old["tools"] != out["tools_sha"]}
    LAST[root] = {"hashes": hashes, "tools": out["tools_sha"]}
    return out


def parse_sse(text: str) -> dict:
    """Usage, stop reason, block kinds and errors of a streamed (or plain JSON) reply."""
    out: dict = {"usage": {}, "blocks": [], "tools": []}
    if text.lstrip().startswith("{"):
        d = json.loads(text)
        out.update(usage=d.get("usage") or {}, model=d.get("model"), stop=d.get("stop_reason"), error=d.get("error"),
                   blocks=[b.get("type") for b in d.get("content") or []], transformations=d.get("input_transformations"))
        return out
    sizes: dict[int, int] = {}
    for line in text.splitlines():
        if not line.startswith("data:"):
            continue
        try:
            e = json.loads(line[5:])
        except ValueError:
            continue
        kind = e.get("type")
        if kind == "message_start":
            m = e.get("message") or {}
            out.update(model=m.get("model"), transformations=m.get("input_transformations"), message_id=m.get("id"))
            out["usage"].update(m.get("usage") or {})
        elif kind == "content_block_start":
            b = e.get("content_block") or {}
            out["blocks"].append(b.get("type"))
            if b.get("type") == "tool_use":
                out["tools"].append(b.get("name"))
        elif kind == "content_block_delta":
            d = e.get("delta") or {}
            sizes[e.get("index", 0)] = sizes.get(e.get("index", 0), 0) + len(d.get("text") or d.get("partial_json") or d.get("thinking") or "")
        elif kind == "message_delta":
            out["stop"] = (e.get("delta") or {}).get("stop_reason")
            if (e.get("delta") or {}).get("stop_details"):
                out["stop_details"] = e["delta"]["stop_details"]
            out["usage"].update({k: v for k, v in (e.get("usage") or {}).items() if v is not None})
        elif kind == "message_stop":
            out["complete"] = True
        elif kind == "error":
            out["error"] = e.get("error")
    out["block_chars"] = [sizes.get(i, 0) for i in range(len(out["blocks"]))]
    return out


def fake_events(body: dict) -> list[dict]:
    """One shell call, then a short answer: enough to run the whole bench for nothing."""
    shell = next((t["name"] for t in body.get("tools") or [] if str(t.get("name")).lower() == "bash"), None)
    done = any(b.get("type") == "tool_result" for m in body.get("messages") or []
               for b in (m["content"] if isinstance(m.get("content"), list) else []))
    usage = {"input_tokens": 10, "cache_read_input_tokens": 0, "cache_creation_input_tokens": 100, "output_tokens": 5}
    start = {"type": "message_start", "message": {"id": "msg_fake", "type": "message", "role": "assistant", "content": [],
             "model": body.get("model"), "stop_reason": None, "stop_sequence": None, "usage": usage}}
    if shell and not done:
        block = {"type": "tool_use", "id": f"toolu_fake{STATE['n']}", "name": shell, "input": {}}
        delta = {"type": "input_json_delta", "partial_json": json.dumps({"command": "pwd; ls -la | head -5; date"})}
        stop = "tool_use"
    else:
        block, stop = {"type": "text", "text": ""}, "end_turn"
        delta = {"type": "text_delta", "text": "Done (scripted reply, no model)."}
    return [start, {"type": "content_block_start", "index": 0, "content_block": block},
            {"type": "content_block_delta", "index": 0, "delta": delta}, {"type": "content_block_stop", "index": 0},
            {"type": "message_delta", "delta": {"stop_reason": stop, "stop_sequence": None}, "usage": {"output_tokens": 20}},
            {"type": "message_stop"}]


def refuse(status: int, kind: str, text: str) -> web.Response:
    return web.json_response({"type": "error", "error": {"type": kind, "message": text}}, status=status)


async def health(_request: web.Request) -> web.Response:
    return web.json_response({"ok": True, "fake": FAKE, "spent_usd": round(STATE["spent"], 4), "stopped": STATE["stopped"]})


async def serve(request: web.Request) -> web.StreamResponse:
    arm, path = request.match_info["arm"], request.match_info["path"].strip("/")
    given = request.headers.get("x-api-key") or request.headers.get("authorization", "").removeprefix("Bearer ")
    now = time.time()
    base = {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now)), "start_epoch": round(now, 3), "harness": arm,
            **{k: context(arm).get(k) for k in ("run_id", "task_id")}, "path": path, "requested_alias": f"hard12-{arm}"}
    if given != KEY:
        return refuse(401, "authentication_error", "wrong local key")
    if path not in ALLOWED or request.method != "POST":
        write(DIR / "audit.jsonl", {**base, "event": "not_served", "method": request.method})
        return refuse(404, "not_found_error", f"{request.method} {path} is not served here")
    if STATE["stopped"]:
        return refuse(403, "permission_error", "the bench's spend limit for this job is reached")
    raw = await request.read()
    body = json.loads(raw)
    STATE["n"] += 1
    n = STATE["n"]
    write(RAW / f"{arm}.requests.jsonl", {"n": n, "t": now, "task": base["task_id"], "path": str(request.rel_url), "body": body})
    seen = {k: v for k, v in request.headers.items() if k.lower() in ("anthropic-beta", "anthropic-version", "user-agent", "x-app")
            or k.lower().startswith("x-stainless-retry") or k.lower() == "x-stainless-timeout"}
    record = {**base, "n": n, "client": seen, "sent": shape(arm, str(base["task_id"]), body)}
    headers = {k: v for k, v in request.headers.items() if k.lower() not in
               ("host", "content-length", "x-api-key", "authorization", "accept-encoding", "connection", "transfer-encoding")}
    headers.update({"x-api-key": REAL, "accept-encoding": "identity"})
    chunks: list[bytes] = []
    first = first_text = None
    reply: web.StreamResponse | None = None
    status, got, broken = 0, {}, None
    try:
        if FAKE:
            events = [f"event: {e['type']}\ndata: {json.dumps(e)}\n\n".encode() for e in fake_events(body)]
            if path.endswith("count_tokens"):
                events = [b'{"input_tokens": 100}']
            reply = web.StreamResponse(status=200, headers={"content-type": "text/event-stream" if len(events) > 1 else "application/json"})
            await reply.prepare(request)
            status, first = 200, time.time()
            for e in events:
                chunks.append(e)
                await reply.write(e)
        else:
            async with request.app["http"].post(f"{UPSTREAM}/{path}", params=request.query, data=raw, headers=headers) as up:
                status, got = up.status, {k.lower(): v for k, v in up.headers.items()}
                keep = {k: v for k, v in up.headers.items() if k.lower() not in ("content-length", "transfer-encoding", "connection", "content-encoding")}
                reply = web.StreamResponse(status=status, headers=keep)
                await reply.prepare(request)
                async for piece in up.content.iter_any():
                    first = first or time.time()
                    if first_text is None and b"content_block_delta" in piece:
                        first_text = time.time()
                    chunks.append(piece)
                    await reply.write(piece)
        await reply.write_eof()
    except (ConnectionResetError, aiohttp.ClientError, asyncio.TimeoutError, asyncio.CancelledError) as exc:
        broken = f"{type(exc).__name__}: {str(exc)[:200]}"
        if isinstance(exc, asyncio.CancelledError):
            raise
        if reply is None:
            return refuse(502, "api_error", f"upstream connection failed: {broken}")
        return reply
    finally:
        end = time.time()
        text = b"".join(chunks).decode("utf-8", "replace")
        try:
            r = parse_sse(text)
        except ValueError:
            r = {"usage": {}, "blocks": [], "tools": [], "error": text[:500]}
        u = r["usage"]
        model = r.get("model") or body.get("model") or ""
        counted = path.endswith("count_tokens")
        cost = 0.0 if FAKE or counted or status != 200 else price(model, u)
        STATE["spent"] += cost or 0
        inp = sum(u.get(k) or 0 for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
        ok = status == 200 and not r.get("error") and not broken and (counted or not body.get("stream") or r.get("complete"))
        limits = {k.removeprefix("anthropic-ratelimit-"): v for k, v in got.items() if k.startswith("anthropic-ratelimit")}
        record.update(status="success" if ok else "failure", http=status, stream=bool(body.get("stream")),
                      latency_s=round(end - now, 3), ttfb_s=round(first - now, 3) if first else None,
                      ttft_s=round(first_text - now, 3) if first_text else None, upstream_model_reported=model,
                      input_tokens=inp, cached_input_tokens=u.get("cache_read_input_tokens") or 0,
                      cache_written_tokens=u.get("cache_creation_input_tokens") or 0, output_tokens=u.get("output_tokens") or 0,
                      reasoning_tokens=(u.get("output_tokens_details") or {}).get("thinking_tokens"), usage=u,
                      cost_usd=cost, stop_reason=r.get("stop"), stop_details=r.get("stop_details"), reply_blocks=r["blocks"],
                      reply_chars=r.get("block_chars"), reply_tools=r["tools"], transformations=r.get("transformations"),
                      request_id=got.get("request-id"), retry_after=got.get("retry-after"), limits=limits, broken=broken,
                      error=None if ok else json.dumps(r.get("error") or broken or text[:500], ensure_ascii=False),
                      spent_job_usd=round(STATE["spent"], 4))
        if counted:
            record["event"] = "count_tokens"
        write(DIR / "audit.jsonl", record)
        write(RAW / f"{arm}.responses.jsonl", {"n": n, "t": now, "end": end, "status": status, "headers": got, "text": text})
        if BUDGET and STATE["spent"] > BUDGET and not STATE["stopped"]:
            STATE["stopped"] = True
            write(DIR / "audit.jsonl", {**base, "event": "budget_stop", "spent_usd": STATE["spent"]})
            (DIR.parent / "logs" / "ABORT").write_text(f"spend limit of this job reached: ${STATE['spent']:.2f}\n")
    return reply


async def session(app: web.Application):
    app["http"] = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=None, sock_connect=30, sock_read=900), auto_decompress=False)
    yield
    await app["http"].close()


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    if not FAKE and not REAL:
        raise SystemExit("no ANTHROPIC_API_KEY")
    app = web.Application(client_max_size=1 << 30)
    app.cleanup_ctx.append(session)
    app.router.add_get("/health/liveliness", health)
    app.router.add_route("*", "/a/{arm}/{path:.*}", serve)
    web.run_app(app, host="0.0.0.0", port=int(os.environ.get("TAP_PORT") or 4100), access_log=None)


if __name__ == "__main__":
    main()
