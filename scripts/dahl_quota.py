"""How many tokens each Dahl key still has (at least): a request is refused with 402 when prompt + max_tokens is over
the balance. Names only, never values. python dahl_quota.py [--pick SLOT SLOTS MIN]: print the names for one job."""
import json, os, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor as P
NAMES = ["DAHL_API_KEY"] + [f"DAHL_API_KEY_{i}" for i in range(2, 41)]
MODEL = "deepseek-ai/DeepSeek-V4-Flash-0731"
def ask(name, tokens):
    body = json.dumps({"model": MODEL, "messages": [{"role": "user", "content": "Say ok"}], "max_tokens": tokens}).encode()
    for _ in range(4):
        q = urllib.request.Request("https://inference.dahl.global/v1/chat/completions", body, {"Authorization": "Bearer " + os.environ[name], "Content-Type": "application/json"})
        try: urllib.request.urlopen(q, timeout=60).read(); return "ok"
        except urllib.error.HTTPError as e:
            said = e.read().decode("utf-8", "replace")[:160]
            if e.code != 429: return f"{e.code} {said}"
        except Exception as e: said = type(e).__name__
        time.sleep(3)
    return "429 " + said
names = [n for n in NAMES if os.environ.get(n)]
if "--pick" in sys.argv:
    i = sys.argv.index("--pick"); slot, slots, least = map(int, sys.argv[i + 1:i + 4])
    live = [n for n, a in zip(names, P(8).map(lambda n: ask(n, least), names)) if a == "ok"]
    print(" ".join(live[slot % len(live)::slots] if slots <= len(live) else [live[slot % len(live)]]) if live else "")
else:
    for n in names: print(n, {t: ask(n, t) for t in (1000, 500_000, 2_000_000, 8_000_000)}, flush=True)
