"""Live preflight: one small tool-call request per arm through the started gateway.

    python3 lane_preflight.py <arms comma list> <gateway key env var>

Run by ci_run.sh after the gateway is healthy and before any Harbor trial, so a lane that
cannot serve the run (quota exhausted, model name missing, key refused, broken tool-call
format) fails the job in minutes instead of producing hours of polluted trials.

Per arm: two requests (plain and streamed) to the arm's gateway alias, each asking for one call
of a tiny tool.
  FAIL  HTTP error, empty answer, finish_reason tool_calls without a tool call, or a tool
        call whose arguments are not a JSON object;
  WARN  a plain text answer (the model chose not to call the tool; the lane works);
  OK    a well-formed tool call.
The request is never retried by this script (litellm's own retries still apply), and it
is attributed to task_id "preflight" in the audit so reports can leave it out.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request

ALIAS = {"claude_code": "claude-haiku-5-5"}
TOOL = {"type": "function", "function": {
    "name": "add", "description": "Add two integers.",
    "parameters": {"type": "object", "properties": {"a": {"type": "integer"}, "b": {"type": "integer"}},
                   "required": ["a", "b"]}}}


def _stream(r) -> dict:
    """Assemble an SSE chat stream into one {"choices": [{"message", "finish_reason"}]}."""
    text, calls, fin = "", {}, None
    for raw in r:
        line = raw.decode(errors="replace").strip()
        if not line.startswith("data:") or line[5:].strip() == "[DONE]":
            continue
        ch = (json.loads(line[5:]).get("choices") or [{}])[0]
        fin = ch.get("finish_reason") or fin
        delta = ch.get("delta") or {}
        text += delta.get("content") or ""
        for tc in delta.get("tool_calls") or []:
            c = calls.setdefault(tc.get("index", 0), {"function": {"name": "", "arguments": ""}})
            f = tc.get("function") or {}
            c["function"]["name"] += f.get("name") or ""
            c["function"]["arguments"] += f.get("arguments") or ""
    return {"choices": [{"message": {"content": text, "tool_calls": [calls[k] for k in sorted(calls)]},
                         "finish_reason": fin}]}


def probe(alias: str, key: str, stream: bool) -> tuple[str, str]:
    body = {"model": alias, "max_tokens": 2048, "tools": [TOOL], "stream": stream,
            "messages": [{"role": "user", "content": "Use the add tool to add 2 and 3. Do not answer in text."}]}
    req = urllib.request.Request("http://127.0.0.1:4100/v1/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            d = _stream(r) if stream else json.load(r)
    except urllib.error.HTTPError as e:
        return "FAIL", f"HTTP {e.code}: {e.read()[:300].decode(errors='replace')}"
    except Exception as e:  # noqa: BLE001 - any transport failure fails the lane
        return "FAIL", f"{type(e).__name__}: {str(e)[:300]}"
    ch = (d.get("choices") or [{}])[0]
    msg, fin = ch.get("message") or {}, ch.get("finish_reason")
    calls = msg.get("tool_calls") or []
    if calls:
        for c in calls:
            try:
                args = json.loads((c.get("function") or {}).get("arguments") or "")
            except ValueError:
                return "FAIL", f"tool call arguments are not JSON (finish {fin})"
            if not isinstance(args, dict):
                return "FAIL", f"tool call arguments are not an object (finish {fin})"
        return "OK", f"tool call {calls[0]['function'].get('name')} (finish {fin})"
    if fin == "tool_calls":
        return "FAIL", "finish_reason tool_calls but no tool call in the message"
    if (msg.get("content") or "").strip():
        return "WARN", f"text answer, no tool call (finish {fin})"
    return "FAIL", f"empty answer (finish {fin})"


def main() -> int:
    arms = [a for a in sys.argv[1].replace("+", ",").split(",") if a]
    key = os.environ[sys.argv[2]]
    audit = os.environ.get("H12_AUDIT_DIR")
    # A failing probe is retried every 60 s for up to PREFLIGHT_WAIT_S (default 15 min) before the
    # job fails: provider outages and IP-ban windows are usually minutes long, and a job that
    # dies at once lets the next matrix job start on a fresh runner IP right away, which on
    # ReformBoss itself triggers the "6 IPs in 10 minutes" ban (2026-12-04: 20 jobs churned).
    deadline = time.time() + float(os.environ.get("PREFLIGHT_WAIT_S") or 900)
    pending = [(arm, stream) for arm in arms for stream in (False, True)]  # every CLI streams
    while True:
        failed = []
        for arm, stream in pending:
            if audit:  # attribute the probe to a "preflight" task in the gateway audit
                with open(os.path.join(audit, "context", f"{arm}.json"), "w", encoding="utf-8") as f:
                    json.dump({"run_id": f"preflight-{arm}", "task_id": "preflight"}, f)
            t = time.time()
            verdict, why = probe(ALIAS.get(arm, f"hard12-{arm}"), key, stream)
            kind = "stream" if stream else "plain"
            print(f"PREFLIGHT {verdict} {arm} {kind}: {why} ({time.time() - t:.1f}s)", flush=True)
            if verdict == "FAIL":
                failed.append((arm, stream))
        if not failed:
            return 0
        if time.time() + 60 > deadline:
            return 1
        print(f"PREFLIGHT retry in 60 s ({int(deadline - time.time())} s left)", flush=True)
        time.sleep(60)
        pending = failed


if __name__ == "__main__":
    sys.exit(main())
