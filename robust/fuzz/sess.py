"""sess.py SEED N: a saved conversation with damaged bytes or lines must still load, and what loads must be a
history an API takes: every tool result right after the call it answers, every call answered once."""
import json, random, sys, tempfile, traceback, collections
from pathlib import Path
from karox6.core.messages import Message, ToolCall
from karox6.core import store as S
home = Path(tempfile.mkdtemp(prefix="sess")); st = S.SessionStore(home, "a"); st.append("meta", workspace=str(home), system_prompt="p")
def turn(k):
    st.message(Message("user", f"q{k} текст")); ids = [f"c{k}_{i}" for i in range(k % 4)]
    if ids:
        st.message(Message("assistant", "", tool_calls=[ToolCall(id=i, name="bash", arguments='{"command": "ls"}') for i in ids]))
        for i in ids: st.message(Message("tool", "out\u2028 " * 3, tool_call_id=i, name="bash"))
    st.message(Message("assistant", "a" * k)); st.append("usage", usage={"input_tokens": 5}, cost_usd=0.1)
for k in range(12): turn(k)
st.reset(S.SessionStore.load(home, "a").messages[-8:]); [turn(k) for k in range(12, 18)]
good = st.path.read_bytes(); bad = collections.Counter(); first = {}
def valid(ms):
    want = []
    for m in ms:
        if m.role == "tool":
            if m.tool_call_id not in want: return f"result {m.tool_call_id} answers no call"
            want.remove(m.tool_call_id)
        else:
            if want: return f"calls {want} without a result"
            if m.role == "assistant": want = [c.id for c in m.tool_calls]
    return f"calls {want} without a result" if want else None
seed, n = int(sys.argv[1]), int(sys.argv[2])
for s in range(seed, seed + n):
    r = random.Random(s); d = bytearray(good); kind = r.choice(["cut", "zeros", "lines", "bytes", "value", "swap", "glue"])
    ls = good.split(b"\n")
    if kind == "cut": d = d[: r.randrange(len(d))]
    elif kind == "zeros": a = r.randrange(len(d)); b = min(len(d), a + r.choice([1, 100, 4096])); d[a:b] = bytes(b - a)
    elif kind == "lines": d = b"\n".join(x for x in ls if r.random() > .1)
    elif kind == "bytes":
        for _ in range(r.randint(1, 20)): d[r.randrange(len(d))] = r.randrange(256)
    elif kind == "swap": i = r.randrange(len(ls) - 1); ls[i], ls[i + 1] = ls[i + 1], ls[i]; d = b"\n".join(ls)
    elif kind == "glue": i = r.randrange(len(ls) - 2); ls[i:i + 2] = [ls[i][: r.randrange(len(ls[i]) + 1)] + ls[i + 1]]; d = b"\n".join(ls)
    else:
        i = r.randrange(len(ls) - 1); o = json.loads(ls[i]); t = o.get("message") if isinstance(o.get("message"), dict) and r.random() < .7 else o
        k = r.choice(list(t)); v = r.choice([None, 5, "x", [], {}, [1], {"a": 1}, True, -1.5, [None], "nan"])
        if r.random() < .3: ls[i] = json.dumps(v).encode()
        elif r.random() < .3: del t[k]; ls[i] = json.dumps(o).encode()
        else: t[k] = v; ls[i] = json.dumps(o).encode()
        d = b"\n".join(ls)
    st.path.write_bytes(bytes(d))
    try:
        loaded = S.SessionStore.load(home, "a"); why = valid(loaded.messages); S.recent_sessions(home, workspace=home); S.recent_sessions(home); S.SessionStore.first_prompt(home, "a")
        if why is None: S.SessionStore(home, "a").message(Message("user", "next")); why = None if S.SessionStore.load(home, "a").messages[-1].content == "next" else "a new message is lost"
    except Exception as e: why = "raised " + repr(e)[:90].split("(")[0]; first.setdefault((kind, why), traceback.format_exc()[-300:])
    if why: bad[kind, why.split(" c")[0] if why.startswith("res") else why[:60]] += 1; first.setdefault((kind, why[:20]), f"seed {s}")
print("games", n, "bad", sum(bad.values())); [print(v, k) for k, v in bad.most_common(20)]
