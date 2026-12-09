"""Write the Dahl gateway config for every Dahl key that is set.

    python3 scripts/dahl_gateway.py <out.yaml>   (prints the env var names it used)

Keys come from DAHL_API_KEY, DAHL_API_KEY_2 .. DAHL_API_KEY_40 (empty ones are skipped).
Each key allows 3 parallel requests (probed 2026-11-21, `parallel_key_limit`, counted per
key), so every alias gets one deployment per key with max_parallel_requests 3 and the
router picks one at random and rests a key that answers 429. The model entries are those of litellm.hard12.dahl2.yaml
(its DAHL_API_KEY deployments), so there is one place that defines them. With DAHL_SLOT/DAHL_SLOTS
(set per job by plan_matrix.py) each job uses only its own subset of the keys. Names only
are printed, never values.
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "..", "gateway", "litellm.hard12.dahl2.yaml")
NAMES = ["DAHL_API_KEY"] + [f"DAHL_API_KEY_{i}" for i in range(2, 41)]


MIN_TOKENS = 500_000  # one hard12 trial uses roughly 0.2-3 M tokens


def spent(name: str) -> bool:
    """True when the key's token allowance is used up or nearly so.

    Such a key fails calls with 402 ("available tokens exhausted", or "this API key has N
    tokens and this request needs at least M"); the agent then crashes and the watchdog
    kills the job (ab3dahl, ab3dahlb 2026-12-08). The probe asks for max_tokens=MIN_TOKENS:
    Dahl checks prompt + max_tokens against the balance before generating, so a key under
    MIN_TOKENS answers 402 and is dropped, and a richer key answers "ok" in a few tokens.
    A much larger max_tokens is answered 429 model_concurrency instead (probed 2026-12-09),
    and so is a busy model: 429 is retried, then the key is kept."""
    body = json.dumps(
        {"model": "zai-org/GLM-5.3-Flash", "messages": [{"role": "user", "content": "ok"}], "max_tokens": MIN_TOKENS}
    ).encode()
    req = urllib.request.Request(
        "https://inference.dahl.global/v1/chat/completions",
        body,
        {"Authorization": "Bearer " + os.environ[name], "Content-Type": "application/json"},
    )
    for _ in range(4):
        try:
            urllib.request.urlopen(req, timeout=60).read()
            return False
        except urllib.error.HTTPError as e:
            if e.code == 402:
                return True
            if e.code != 429:
                return False
        except Exception:
            return False
        time.sleep(3)
    return False


def main() -> None:
    out = sys.argv[1]
    names = [n for n in NAMES if os.environ.get(n)]
    if not names:
        sys.exit("no Dahl key set")
    live = [n for n in names if not spent(n)]
    if len(live) < len(names):
        print("dahl keys out of quota: " + " ".join(n for n in names if n not in live), file=sys.stderr)
    names = live or names
    # One job of several running at once (plan_matrix.py): take only this job's own keys,
    # so jobs never collide on a key's 3-request limit. More slots than keys: share.
    slots = int(os.environ.get("DAHL_SLOTS") or 0)
    slot = int(os.environ.get("DAHL_SLOT") or 0)
    if slots > 1:
        mine = names[slot % slots :: slots] if slots <= len(names) else [names[slot % len(names)]]
        names = mine or names
    src = open(TEMPLATE, encoding="utf-8").read()
    start = src.index("model_list:\n") + len("model_list:\n")
    end = src.index("litellm_settings:")
    entries = re.findall(r"  - model_name: .*\n(?:    .*\n|      .*\n)+", src[start:end])
    base = [e for e in entries if "os.environ/DAHL_API_KEY\n" in e]
    body = "".join(
        e.replace("os.environ/DAHL_API_KEY\n", f"os.environ/{n}\n") for e in base for n in names
    )
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(src[:start] + body + "\n" + src[end:])
    print(" ".join(names))


if __name__ == "__main__":
    main()
