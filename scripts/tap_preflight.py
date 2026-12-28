"""Preflight of the sonnet lane: one tiny request per arm through the recording gateway.

    python3 tap_preflight.py <arms comma list> <gateway key env var>
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request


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
    return bad


if __name__ == "__main__":
    sys.exit(main())
