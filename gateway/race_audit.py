"""LiteLLM proxy callback for the four-harness race.

1. Enforces the frozen inference profile (config/inference_profile.json) on the
   FINAL provider kwargs, whatever client protocol the harness spoke.
2. Refuses any request whose alias is not one of the four race aliases.
3. Appends one sanitized JSON line per provider attempt to
   $HARNESS_RACE_AUDIT_DIR/audit.jsonl. No message content, no secrets.

Run attribution: the controller writes $HARNESS_RACE_AUDIT_DIR/context/<harness>.json
({"run_id":..., "task_id":...}) before a run; the alias identifies the harness.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import os
import threading
import time
from pathlib import Path
from typing import Any, Optional

try:  # pragma: no cover - imported inside the gateway only
    from litellm.integrations.custom_logger import CustomLogger
except Exception:  # noqa: BLE001 - unit tests import without litellm
    class CustomLogger:  # type: ignore[no-redef]
        pass

HERE = Path(__file__).resolve().parent
# HARNESS_RACE_PROFILE lets a separate gateway instance (e.g. HARD12) use its
# own frozen profile; unset keeps the race default.
PROFILE = json.loads(Path(
    os.environ.get("HARNESS_RACE_PROFILE") or (HERE.parent / "config" / "inference_profile.json")
).read_text(encoding="utf-8"))
ALIASES: dict[str, str] = PROFILE["aliases"]
ENFORCED: dict[str, Any] = PROFILE["enforced"]
STRIPPED = tuple(PROFILE["stripped_request_fields"])
UPSTREAM_MODEL = PROFILE["upstream_model"]
_LOCK = threading.Lock()


class Pace:
    """One queue for all arms of a lane that allows only so many requests in so many seconds
    (profile "pace"). First come, first served; the wait is logged as queue_s, so a comparison
    of times can leave it out."""

    def __init__(self, requests: int, seconds: float) -> None:
        self.requests, self.seconds = requests, seconds
        self.sent: list[float] = []
        self.lock = asyncio.Lock()

    async def turn(self) -> float:
        began = time.monotonic()
        async with self.lock:
            while True:
                now = time.monotonic()
                self.sent = [t for t in self.sent if now - t < self.seconds]
                if len(self.sent) < self.requests:
                    self.sent.append(now)
                    return now - began
                await asyncio.sleep(self.sent[0] + self.seconds - now + 0.01)


PACE = Pace(**PROFILE["pace"]) if PROFILE.get("pace") else None
_QUEUED: dict[str, float] = {}  # litellm call id -> seconds its current attempt waited for its turn


def audit_dir() -> Path:
    return Path(os.environ.get("HARNESS_RACE_AUDIT_DIR") or (HERE.parent / "logs" / "gateway"))


def _context(harness: str) -> dict:
    path = audit_dir() / "context" / f"{harness}.json"
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def enforce_profile(kwargs: dict) -> dict:
    """Normalize provider kwargs (OpenAI chat shape) to the frozen profile."""
    for field in STRIPPED:
        kwargs.pop(field, None)
    for key, value in ENFORCED.items():
        kwargs[key] = value
    if "reasoning_effort" in ENFORCED:  # stepfun-style upstreams only
        allowed = list(kwargs.get("allowed_openai_params") or [])
        if "reasoning_effort" not in allowed:
            allowed.append("reasoning_effort")
        kwargs["allowed_openai_params"] = allowed
    extra = kwargs.get("extra_body")
    if isinstance(extra, dict):
        for field in STRIPPED:
            extra.pop(field, None)
    routing = PROFILE.get("extra_body")  # e.g. OpenRouter provider pinning, for every arm
    if isinstance(routing, dict):
        merged = dict(extra) if isinstance(extra, dict) else {}
        merged.update(routing)
        kwargs["extra_body"] = merged
    return kwargs


def sanitize_sent(kwargs: dict) -> dict:
    """The non-content parameters of a request, for the audit line."""
    keep = ("model", "temperature", "top_p", "reasoning_effort", "max_tokens", "stream",
            "tool_choice", "parallel_tool_calls", "stop")
    out = {k: kwargs[k] for k in keep if k in kwargs}
    tools = kwargs.get("tools")
    if isinstance(tools, list):
        out["tools_count"] = len(tools)
    msgs = kwargs.get("messages")
    if isinstance(msgs, list):
        out["messages_count"] = len(msgs)
        out["tool_result_messages"] = sum(1 for m in msgs if isinstance(m, dict) and m.get("role") == "tool")
        # How many of the replies that called tools carry their reasoning back (every arm).
        calls = [m for m in msgs if isinstance(m, dict) and m.get("role") == "assistant" and m.get("tool_calls")]
        out["call_messages"] = len(calls)
        out["reasoning_messages"] = sum(1 for m in calls if m.get("reasoning_content") or m.get("reasoning"))
    stripped_present = [k for k in STRIPPED if k in kwargs]
    if stripped_present:
        out["stripped_fields_still_present"] = stripped_present
    return out


def request_shape(data: Any) -> dict:
    """What a request is made of, by name only (no content): its fields, the roles and
    types of its messages or input items, the types of their content parts and of its
    tools. Enough to see which part an upstream refuses."""
    if not isinstance(data, dict):
        return {}
    skip = ("metadata", "proxy_server_request", "litellm_metadata", "secret_fields")
    shape: dict[str, Any] = {"keys": sorted(str(k) for k in data if k not in skip)}
    items = data.get("input") if isinstance(data.get("input"), list) else data.get("messages")
    if isinstance(items, list):
        roles: dict[str, int] = {}
        kinds: dict[str, int] = {}
        parts: dict[str, int] = {}
        for item in items:
            if not isinstance(item, dict):
                continue
            for bucket, value in ((roles, item.get("role")), (kinds, item.get("type"))):
                if value is not None:
                    bucket[str(value)] = bucket.get(str(value), 0) + 1
            content = item.get("content")
            for part in content if isinstance(content, list) else []:
                if isinstance(part, dict):
                    name = str(part.get("type"))
                    parts[name] = parts.get(name, 0) + 1
        shape.update(roles=roles, item_types=kinds, part_types=parts)
    tools = data.get("tools")
    if isinstance(tools, list):
        types: dict[str, int] = {}
        for tool in tools:
            name = str(tool.get("type")) if isinstance(tool, dict) else type(tool).__name__
            types[name] = types.get(name, 0) + 1
        shape["tool_types"] = types
    return shape


def _responses_arm(arm: str | None, call_type: Any) -> bool:
    """Arms whose Responses API requests LiteLLM bridges to a chat upstream: codex always;
    muse_code only when it really speaks the Responses API (its chat requests pass as sent)."""
    return arm == "codex" or (arm == "muse_code" and "respon" in str(call_type))


def responses_request_for_chat_upstream(data: dict) -> list[str]:
    """The `codex` arm speaks the Responses API to upstreams that only serve chat
    completions. Two things in its requests have no form there: the `developer` role
    (these upstreams know system, user, assistant and tool) and tools that are not
    functions (hosted or free-form tools the upstream cannot run). The role is renamed,
    such tools are left out. Returns what was changed, for the audit."""
    changed: list[str] = []
    items = data.get("input")
    renamed = 0
    for item in items if isinstance(items, list) else []:
        if isinstance(item, dict) and item.get("role") == "developer":
            item["role"] = "system"
            renamed += 1
    if renamed:
        changed.append(f"developer->system x{renamed}")
    # Codex records one reply as its function calls followed by the reply's text message.
    # Bridged to a Messages upstream (Anthropic), that text lands after the tool results and
    # the request ends with an assistant turn, which Claude 5.x rejects ("does not support
    # assistant message prefill"). Put the text before the calls of its own reply.
    if isinstance(items, list):
        moved = 0
        i = 1
        while i < len(items):
            item = items[i]
            if (isinstance(item, dict) and item.get("type", "message") == "message"
                    and item.get("role") == "assistant"):
                j = i
                while j > 0 and isinstance(items[j - 1], dict) and items[j - 1].get("type") == "function_call":
                    j -= 1
                if j < i:
                    items.insert(j, items.pop(i))
                    moved += 1
            i += 1
        if moved:
            changed.append(f"assistant text before its calls x{moved}")
    tools = data.get("tools")
    if isinstance(tools, list):
        kept = [t for t in tools if not isinstance(t, dict) or t.get("type") == "function"]
        if len(kept) != len(tools):
            changed.append(f"dropped {len(tools) - len(kept)} non-function tools")
            data["tools"] = kept
    return changed


# Fields of a Responses request that LiteLLM's bridge passes on to the chat upstream as they
# are. ReformBoss answers such a request with 400 invalid_parameter_error (devc2).
CODEX_ONLY_FIELDS = ("client_metadata", "prompt_cache_key", "parallel_tool_calls", "store",
                     "include", "previous_response_id", "truncation", "text", "service_tier",
                     "safety_identifier", "user")
_TEXT_PARTS = ("text", "input_text", "output_text")


def _as_text(content: Any) -> Any:
    """A list of text parts as one string; any other content is left as it is."""
    if not isinstance(content, list):
        return content
    texts = []
    for part in content:
        if not isinstance(part, dict) or part.get("type") not in _TEXT_PARTS:
            return content
        if part.get("text"):
            texts.append(str(part["text"]))
    return "\n\n".join(texts)


def chat_request_for_plain_upstream(kwargs: dict) -> list[str]:
    """The `codex` arm's request after LiteLLM bridged it from the Responses API, made
    into one a plain chat-completions upstream accepts. Seen with Codex CLI 0.171.0
    against a strict local upstream: the bridge forwards Responses-only fields; gives
    content as a list of text parts; sends two system messages; and splits one reply into
    an assistant message with the tool calls and another with the text, which then sits
    between a call and its result. Here those fields are dropped, text parts become a
    string, system messages become one, the pieces of one reply become one assistant
    message and empty assistant messages go. Returns what was changed."""
    changed: list[str] = []
    for holder, label in ((kwargs, ""), (kwargs.get("extra_body"), "extra_body.")):
        if isinstance(holder, dict):
            for field in CODEX_ONLY_FIELDS:
                if field in holder:
                    holder.pop(field)
                    changed.append(f"-{label}{field}")
    if kwargs.get("tool_choice") == "auto":  # the default; the other arms do not send it
        kwargs.pop("tool_choice")
        changed.append("-tool_choice")
    for tool in kwargs.get("tools") or []:  # the bridge adds "strict": false to every function
        function = tool.get("function") if isinstance(tool, dict) else None
        if isinstance(function, dict) and function.get("strict") is False:
            function.pop("strict")
    messages = kwargs.get("messages")
    if not isinstance(messages, list):
        return changed
    out: list[Any] = []
    merged = dropped = 0
    for message in messages:
        if not isinstance(message, dict):
            out.append(message)
            continue
        m = dict(message)
        if m.get("role") == "developer":
            m["role"] = "system"
        if "content" in m:
            m["content"] = _as_text(m["content"])
        role, text = m.get("role"), m.get("content")
        prev = out[-1] if out and isinstance(out[-1], dict) else None
        same = prev is not None and prev.get("role") == role
        plain = isinstance(text or "", str) and (prev is None or isinstance(prev.get("content") or "", str))
        if role == "assistant" and not text and not m.get("tool_calls"):
            dropped += 1
            continue
        if same and plain and role in ("system", "assistant"):
            both = [t for t in (prev.get("content"), text) if t]
            prev["content"] = "\n\n".join(both) if both else prev.get("content")
            calls = [*(prev.get("tool_calls") or []), *(m.get("tool_calls") or [])]
            if calls:
                prev["tool_calls"] = calls
            merged += 1
            continue
        out.append(m)
    kwargs["messages"] = out
    if merged or dropped:
        changed.append(f"messages: {merged} merged, {dropped} empty dropped")
    return changed


# Reasoning replay. The chat upstreams here (GLM, DeepSeek) expect the model's own
# reasoning back as `reasoning_content` on the assistant message of every tool call; without
# it they soon stop thinking (codex12: 80% of first calls reasoned, 3% after 30 tool
# results). KaroX and OpenCode speak chat completions and send it themselves. LiteLLM's
# bridges lose it: the Responses one drops reasoning items (codex); the Messages one turns
# thinking into plain reply text and puts it, as a second assistant message, between the tool
# call and its result (claude_code). The gateway joins the pieces of a reply again, keeps
# the reasoning of each reply by tool-call id and puts it back unchanged: what a provider
# with a native Responses or Messages endpoint does for these CLIs.
REPLAY_ARMS = ("codex", "claude_code")
REPLAY_WAIT_S = 3.0
_REASONING: dict[str, str] = {}  # tool call id -> reasoning of the reply that made it ("" = none)


def _get(obj: Any, key: str) -> Any:
    return obj.get(key) if isinstance(obj, dict) else getattr(obj, key, None)


def _replays(arm: str | None) -> bool:
    return arm in REPLAY_ARMS and "claude" not in UPSTREAM_MODEL.lower()


_CHECKS: dict[str, dict[str, int]] = {}  # litellm call id -> reasoning_check of its request
COLLISIONS = {"count": 0}  # a call id stored twice in one scope with different reasoning


def reasoning_scope(arm: str | None) -> str:
    """Stored reasoning is kept per arm and trial, so no reply can take another's."""
    return f"{arm}|{_context(arm or '').get('task_id')}|"


def _digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8", "replace")).hexdigest()[:16] if text else ""


def reasoning_check(messages: Any, scope: str = "") -> dict[str, int]:
    """Does every reply that called tools go upstream with exactly the reasoning the model
    gave it? match, mismatch (other text), missing (the model reasoned, none sent), none (the
    model gave no reasoning), unseen (a reply the gateway never saw). Every arm, not only
    the replayed ones; counted per request, no content kept."""
    counts = {"match": 0, "mismatch": 0, "missing": 0, "none": 0, "unseen": 0}
    for message in messages if isinstance(messages, list) else []:
        ids = _call_ids(message)
        if not ids:
            continue
        known = [_REASONING[scope + i] for i in ids if scope + i in _REASONING]
        want = next((t for t in known if t), "")
        sent = message.get("reasoning_content") or message.get("reasoning") or ""
        if not isinstance(sent, str):
            sent = json.dumps(sent, sort_keys=True)
        if not known:
            counts["unseen"] += 1
        elif not want:
            counts["none"] += 1
        elif not sent:
            counts["missing"] += 1
        else:
            counts["match" if _digest(sent.strip()) == _digest(want.strip()) else "mismatch"] += 1
    return counts


def remember_reasoning(response: Any, scope: str = "") -> int:
    """Store the reasoning of a finished chat or Responses reply under its call ids."""
    ids: list[str] = []
    text = ""
    for choice in _get(response, "choices") or []:
        message = _get(choice, "message")
        text += _get(message, "reasoning_content") or ""
        ids += [_get(call, "id") for call in _get(message, "tool_calls") or []]
    for item in _get(response, "output") or []:
        if _get(item, "type") == "reasoning":
            text += "".join(_get(part, "text") or "" for part in _get(item, "content") or [])
        elif _get(item, "type") == "function_call":
            ids.append(_get(item, "call_id"))
    with _LOCK:
        for call_id in ids:
            if not call_id:
                continue
            key = scope + str(call_id)
            old = _REASONING.get(key)
            if old and text and old != text:
                COLLISIONS["count"] += 1
            if text or key not in _REASONING:
                _REASONING[key] = text
    return len(ids)


def _call_ids(message: Any) -> list[str]:
    if not isinstance(message, dict) or message.get("role") != "assistant":
        return []
    return [str(_get(c, "id")) for c in message.get("tool_calls") or [] if _get(c, "id")]


def replay_reasoning(messages: Any, scope: str = "") -> dict[str, int]:
    """Put the stored reasoning back on the assistant messages that lack it. Returns counts:
    replayed, none (the reply had no reasoning), unknown (a reply the gateway never saw)."""
    counts = {"replayed": 0, "none": 0, "unknown": 0}
    for message in messages if isinstance(messages, list) else []:
        ids = _call_ids(message)
        if not ids or message.get("reasoning_content"):
            continue
        known = [_REASONING[scope + i] for i in ids if scope + i in _REASONING]
        text = next((t for t in known if t), "")
        if text:
            message["reasoning_content"] = text
            content = message.get("content")  # claude_code: the thinking came back as reply text
            if isinstance(content, str) and content.startswith(text):
                message["content"] = content[len(text):].lstrip("\n") or None
        counts["replayed" if text else "none" if known else "unknown"] += 1
    return counts


async def wait_for_last_reply(messages: Any, scope: str = "") -> None:
    """The success callback that stores a reply runs beside the stream's end; a fast tool can
    bring the next request first. Wait briefly for the newest reply's call ids."""
    last = next((ids for m in reversed(messages if isinstance(messages, list) else [])
                 if (ids := _call_ids(m))), [])
    deadline = time.monotonic() + REPLAY_WAIT_S
    while last and not any(scope + i in _REASONING for i in last) and time.monotonic() < deadline:
        await asyncio.sleep(0.02)


def _deployment_alias(kwargs: dict) -> Optional[str]:
    """The public alias of the request a deployment hook sees (bridged calls carry it in
    litellm_metadata, with metadata None)."""
    for key in ("litellm_metadata", "metadata"):
        meta = kwargs.get(key)
        if isinstance(meta, dict) and meta.get("model_group"):
            return str(meta["model_group"])
    group = kwargs.get("model_group")
    return str(group) if group else None


def write_record(record: dict) -> None:
    path = audit_dir() / "audit.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(record, ensure_ascii=False, default=str)
    with _LOCK, path.open("a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def _usage(obj: Any) -> dict:
    usage = getattr(obj, "usage", None)
    if usage is None and isinstance(obj, dict):
        usage = obj.get("usage")
    if usage is None:
        return {}
    if hasattr(usage, "model_dump"):
        usage = usage.model_dump()
    if not isinstance(usage, dict):
        return {}
    ptd = usage.get("prompt_tokens_details") or usage.get("input_tokens_details") or {}
    ctd = usage.get("completion_tokens_details") or usage.get("output_tokens_details") or {}
    prompt = usage.get("prompt_tokens")
    completion = usage.get("completion_tokens")
    cached = ptd.get("cached_tokens") if isinstance(ptd, dict) else None
    if prompt is None and usage.get("input_tokens") is not None:
        if "cache_read_input_tokens" in usage or "cache_creation_input_tokens" in usage:
            # Anthropic shape: input_tokens EXCLUDES cache reads/creations.
            cache_read = int(usage.get("cache_read_input_tokens") or 0)
            prompt = int(usage["input_tokens"]) + cache_read + int(usage.get("cache_creation_input_tokens") or 0)
            cached = cache_read
        else:  # Responses shape: input_tokens already includes cached tokens.
            prompt = usage["input_tokens"]
    if completion is None:
        completion = usage.get("output_tokens")
    return {
        "input_tokens": prompt,
        "cached_input_tokens": cached,
        "output_tokens": completion,
        "reasoning_tokens": ctd.get("reasoning_tokens") if isinstance(ctd, dict) else None,
        "total_tokens": usage.get("total_tokens"),
    }


def _reported_model(obj: Any) -> Optional[str]:
    if obj is None:
        return None
    if isinstance(obj, dict):
        return obj.get("model")
    return getattr(obj, "model", None)


def _alias_of(kwargs: dict) -> Optional[str]:
    meta = (kwargs.get("litellm_params") or {}).get("metadata") or kwargs.get("metadata") or {}
    slo = kwargs.get("standard_logging_object") or {}
    alias = slo.get("model_group") or meta.get("model_group") or kwargs.get("model_group")
    if not alias and kwargs.get("model") in ALIASES:  # failures raised before routing keep the public alias
        alias = kwargs.get("model")
    return alias


class RaceAudit(CustomLogger):
    """Profile enforcement + audit trail."""

    async def async_pre_call_hook(self, user_api_key_dict, cache, data: dict, call_type):  # noqa: ANN001
        alias = data.get("model")
        if alias not in ALIASES:
            raise ValueError(f"harness-race gateway serves only the race aliases, not {alias!r}")
        meta = data.setdefault("metadata", {})
        if isinstance(meta, dict):
            requested = {k: data.get(k) for k in ("temperature", "top_p", "max_tokens", "max_output_tokens",
                                                   "reasoning_effort", "reasoning", "thinking") if k in data}
            meta["race_requested_params"] = json.dumps(requested, default=str)[:400]
            meta["race_call_type"] = str(call_type)
        if _responses_arm(ALIASES.get(alias), call_type):  # the other arms' requests are not looked at here
            try:
                shape = request_shape(data)
                shape["changed"] = responses_request_for_chat_upstream(data)
                if isinstance(meta, dict):
                    meta["race_request_shape"] = json.dumps(shape, default=str)[:1500]
            except Exception:  # noqa: BLE001 - diagnostics must never refuse a request
                pass
        return data

    async def async_pre_call_deployment_hook(self, kwargs: dict, call_type):  # noqa: ANN001
        kwargs = enforce_profile(kwargs)
        try:  # bridged arms only; every other arm's request leaves as it came
            arm = ALIASES.get(_deployment_alias(kwargs) or "")
            if _responses_arm(arm, call_type) or _replays(arm):
                chat_request_for_plain_upstream(kwargs)
        except Exception:  # noqa: BLE001 - a fault of this adapter must not refuse a request
            pass
        try:
            arm = ALIASES.get(_deployment_alias(kwargs) or "")
            scope = reasoning_scope(arm)
            if _replays(arm):
                await wait_for_last_reply(kwargs.get("messages"), scope)
                replay_reasoning(kwargs.get("messages"), scope)
            if kwargs.get("litellm_call_id"):
                check = reasoning_check(kwargs.get("messages"), scope)
                check["collisions"] = COLLISIONS["count"]
                with _LOCK:
                    _CHECKS[str(kwargs["litellm_call_id"])] = check
        except Exception:  # noqa: BLE001 - same
            pass
        if PACE is not None:
            waited = await PACE.turn()
            with _LOCK:
                _QUEUED[str(kwargs.get("litellm_call_id"))] = round(waited, 3)
        return kwargs

    def _record(self, kwargs: dict, response_obj: Any, start_time: Any, end_time: Any, status: str) -> None:
        slo = kwargs.get("standard_logging_object") or {}
        alias = _alias_of(kwargs)
        harness = ALIASES.get(alias or "", "unknown")
        ctx = _context(harness)
        meta = (kwargs.get("litellm_params") or {}).get("metadata") or {}
        sent = (kwargs.get("additional_args") or {}).get("complete_input_dict")
        try:
            latency = (end_time - start_time).total_seconds()
        except Exception:  # noqa: BLE001
            latency = None
        # Request start (epoch s) and time to the first streamed token: LiteLLM sets
        # completion_start_time at the first chunk (equal to end time without streaming).
        try:
            start_epoch = round(start_time.timestamp(), 3)
        except Exception:  # noqa: BLE001
            start_epoch = slo.get("startTime")
        first = kwargs.get("completion_start_time")
        try:
            ttft = round((first - start_time).total_seconds(), 3) if first else None
        except Exception:  # noqa: BLE001
            cst, st = slo.get("completionStartTime"), slo.get("startTime")
            ttft = round(cst - st, 3) if isinstance(cst, (int, float)) and isinstance(st, (int, float)) else None
        record = {
            "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "start_epoch": start_epoch,
            "ttft_s": ttft,
            "harness": harness,
            "run_id": ctx.get("run_id"),
            "task_id": ctx.get("task_id"),
            "requested_alias": alias,
            "upstream_model_config": kwargs.get("model"),
            "upstream_model_reported": _reported_model(response_obj),
            "api_base": slo.get("api_base") or (kwargs.get("litellm_params") or {}).get("api_base"),
            "call_type": meta.get("race_call_type") or kwargs.get("call_type"),
            "client_requested": meta.get("race_requested_params"),
            "sent": sanitize_sent(sent if isinstance(sent, dict) else {k: kwargs.get(k) for k in (
                "model", "temperature", "top_p", "reasoning_effort", "max_tokens", "stream") if k in kwargs}),
            "sent_source": "complete_input_dict" if isinstance(sent, dict) else "kwargs",
            "latency_s": latency,
            "stream": bool(kwargs.get("stream")),
            "status": status,
            # "metadata" may be present and None (the Responses bridge): that raised here and
            # the failure row of a refused request was never written (devc2).
            "retry_attempt": meta.get("attempted_retries"),
        }
        record.update(_usage(response_obj))
        if status != "success":
            exc = kwargs.get("exception")
            record["error"] = f"{type(exc).__name__}: {str(exc)[:300]}" if exc else str(slo.get("error_str"))[:300]
            if isinstance(sent, dict):  # names only: which part of the request was refused
                record["sent_shape"] = request_shape(sent)
        if meta.get("race_request_shape"):
            record["request_shape"] = meta["race_request_shape"]
        with _LOCK:
            check = _CHECKS.pop(str(kwargs.get("litellm_call_id")), None)
            queued = _QUEUED.pop(str(kwargs.get("litellm_call_id")), None)
        if check is not None:
            record["reasoning_check"] = check
        if queued is not None:
            record["queue_s"] = queued
        write_record(record)

    async def async_post_call_failure_hook(self, request_data, original_exception, user_api_key_dict,
                                           traceback_str=None):  # noqa: ANN001
        """Proxy-level failures (e.g. protocol-bridge 400s) that never reach the provider logger."""
        alias = request_data.get("model") if isinstance(request_data, dict) else None
        harness = ALIASES.get(alias or "", "unknown")
        ctx = _context(harness)
        write_record({
            "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "event": "proxy_failure",
            "harness": harness,
            "run_id": ctx.get("run_id"),
            "task_id": ctx.get("task_id"),
            "requested_alias": alias,
            "status": "failure",
            "error": f"{type(original_exception).__name__}: {str(original_exception)[:300]}",
            "request_shape": ((request_data.get("metadata") or {}).get("race_request_shape")
                              if isinstance(request_data, dict) else None),
        })

    async def async_log_success_event(self, kwargs, response_obj, start_time, end_time):  # noqa: ANN001
        try:  # every arm: the reasoning check compares what each one sends back
            arm = ALIASES.get(_alias_of(kwargs) or "")
            remember_reasoning(response_obj, reasoning_scope(arm))
        except Exception:  # noqa: BLE001 - never lose the audit line
            pass
        self._record(kwargs, response_obj, start_time, end_time, "success")

    async def async_log_failure_event(self, kwargs, response_obj, start_time, end_time):  # noqa: ANN001
        self._record(kwargs, response_obj, start_time, end_time, "failure")


proxy_handler_instance = RaceAudit()
