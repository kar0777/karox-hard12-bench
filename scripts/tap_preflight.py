"""Preflight of the sonnet lane: one tiny request per arm through the recording gateway.

    python3 tap_preflight.py <arms comma list> <gateway key env var>
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request


def ask(arm: str, key: str, body: dict, beta: str = "") -> tuple[int, dict]:
    head = {"x-api-key": key, "content-type": "application/json", "anthropic-version": "2023-06-01"}
    if beta:
        head["anthropic-beta"] = beta
    req = urllib.request.Request(f"http://127.0.0.1:4100/a/{arm}/v1/messages", data=json.dumps(body).encode(), headers=head)
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


def probe_binding(arm: str, key: str) -> None:
    """Trial only (~$0.02): is a history edited before a thinking block really refused on this
    account, and does the field KaroX sends turn that into a dropped block? Printed, never fails the job."""
    base = {"model": "claude-sonnet-5-6", "max_tokens": 6000, "output_config": {"effort": "high"}}
    first = {"role": "user", "content": "Find the smallest n > 1000 with n = 3 mod 7, n = 5 mod 11 and n = 2 mod 13. Think it through, then answer."}
    code, one = ask(arm, key, {**base, "messages": [first]})
    kinds = [b.get("type") for b in one.get("content") or []]
    print("PROBE first reply", code, kinds, one.get("usage"), flush=True)
    edited = [{"role": "user", "content": "(shortened) Find n."}, {"role": "assistant", "content": one.get("content")},
              {"role": "user", "content": "Add 1 to it and reply with the number."}]
    code, two = ask(arm, key, {**base, "messages": edited})
    print("PROBE edited history, no field:", code, json.dumps(two.get("error") or two.get("content"))[:400], flush=True)
    rule = {"type": "adaptive", "block_binding": {"prefix_mismatch_behavior": "drop_block"}}
    code, three = ask(arm, key, {**base, "thinking": rule, "messages": edited}, "thinking-binding-controls-2026-08-01")
    print("PROBE edited history, drop_block:", code, three.get("input_transformations"),
          json.dumps(three.get("error") or three.get("content"))[-300:], flush=True)


def main() -> int:
    key, bad = os.environ[sys.argv[2]], 0
    for arm in [a for a in sys.argv[1].replace("+", ",").split(",") if a]:
        with open(os.path.join(os.environ["H12_AUDIT_DIR"], "context", f"{arm}.json"), "w", encoding="utf-8") as f:
            json.dump({"run_id": f"preflight-{arm}", "task_id": "preflight"}, f)
        body = {"model": "claude-sonnet-5-6", "max_tokens": 2000, "stream": True, "output_config": {"effort": "low"},
                "messages": [{"role": "user", "content": "Reply with the word ok."}]}
        req = urllib.request.Request(f"http://127.0.0.1:4100/a/{arm}/v1/messages", data=json.dumps(body).encode(),
                                     headers={"x-api-key": key, "content-type": "application/json", "anthropic-version": "2023-06-01"})
        for attempt in range(5):
            try:
                with urllib.request.urlopen(req, timeout=120) as r:
                    text = r.read().decode()
                ok, why = '"message_stop"' in text, text[-200:]
            except urllib.error.HTTPError as e:
                ok, why = False, f"HTTP {e.code}: {e.read()[:300].decode(errors='replace')}"
            except OSError as e:
                ok, why = False, repr(e)[:300]
            if ok:
                break
            time.sleep(30)
        print(f"PREFLIGHT {'OK' if ok else 'FAIL'} {arm}{'' if ok else ': ' + why}", flush=True)
        bad += not ok
        if ok and arm == "karox6" and os.environ.get("TAP_PROBE") == "1":
            try:
                probe_binding(arm, key)
            except Exception as e:  # noqa: BLE001 - only information
                print(f"PROBE failed: {e!r}", flush=True)
    return bad


if __name__ == "__main__":
    sys.exit(main())
