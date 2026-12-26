"""Does the thread of the task survive a checkpoint at 90K tokens? Recorded GLM sessions, KaroX's own _summarize.
probe.py <n> : session n (0..9). Writes D:/early/comp/<n>.json"""
import asyncio, json, os, random, re, sys, time, tempfile, glob
from pathlib import Path
from dataclasses import replace
from karox6.core.config import SessionConfig
from karox6.core.session import Session
from karox6.core.messages import Message
from karox6.providers.openai_chat import OpenAIChatProvider
from karox6.providers.base import complete_with_retry
C = json.load(open('D:/early/pick.json')); by = {}
for c in sorted(C):
    if c[3] - c[2] >= 25: by.setdefault(c[0], []).append(c)
rng = random.Random(26); names = sorted(by); rng.shuffle(names); PICK = [(*(c := rng.choice(by[t]))[:4], 'D:/проекты/bench-wt-codex/' + c[4]) for t in names[:10]]
Q = """Pause. Before you go on, write down the state of the work for a colleague. Do not call any tool; answer from what you know now, exactly in this Markdown structure, with exact paths, names, commands and values:

## Requirements
- [each requirement of the task: done | partly | not started, and what is missing]
## Changes made
- [file: what was changed there]
## How to test
- [the exact commands that work in this environment, and their last result]
## Dead ends
- [what was tried and did not work, and why]
## Facts learned about the code
- [facts a colleague needs to finish the work: file, symbol, behaviour]
## Next steps
- [the next three concrete actions, in order]"""
def load(path, cut):
    msgs, n = [], 0
    for l in open(path, encoding='utf8'):
        r = json.loads(l)
        if r['kind'] == 'usage':
            if n == cut: return msgs, r['usage']['input_tokens']
            n += 1
        elif r['kind'] == 'message': msgs.append(Message.from_dict(r['message']))
        elif r['kind'] == 'reset': raise SystemExit('has a reset')
def changed(msgs, path):
    d = glob.glob(path.split('/agent/')[0] + '/verifier/agent.diff'); known = re.findall(r'^diff --git a/(\S+)', open(d[0], encoding='utf8', errors='replace').read(), re.M) if d else []
    out = set()
    for m in msgs:
        for c in m.tool_calls:
            a = c.arguments
            if c.name in ('edit', 'write', 'apply_patch'):
                out |= {k for k in known if k in a}
            elif re.search(r"write_text|\.write\(|sed -i|cat >|tee ", a): out |= {k for k in known if k in a}
    return sorted(out)
async def main(n):
    task, run, cut, steps, path = PICK[n]; msgs, tokens = load(path, cut); files = changed(msgs, path)
    tmp = Path(tempfile.mkdtemp(dir='D:/pt'))
    cfg = SessionConfig(model='glm-5.3-flash', workspace=tmp, home=tmp / 'home', compact_at_tokens=90_000, final_check=True, reasoning_effort='high')
    prov = OpenAIChatProvider('https://freeinference.org/v1', os.environ['FREEINFERENCE_API_KEY'])
    s = Session(cfg, prov, messages=msgs); s._last_input_tokens = tokens
    from types import SimpleNamespace; s.files = SimpleNamespace(changed_files=lambda: files)
    async def ask(messages):
        req = s._request(); req.messages = s._wire([*messages, Message('user', Q, meta={'kind': 'compaction_request'})]); req.tools = []
        t = time.time(); r = await complete_with_retry(prov, req, None, cfg.retry); u = r.usage
        return {'text': r.message.content, 's': round(time.time() - t), 'in': u.input_tokens, 'cached': u.cached_tokens, 'out': u.output_tokens, 'finish': r.finish_reason}
    full = list(s.messages); out = Path(f'D:/early/comp/{n}.json')
    res = json.loads(out.read_text(encoding='utf8')) if out.exists() else {'task': task, 'run': run, 'cut': cut, 'steps': steps, 'tokens': tokens, 'files': files, 'path': path}
    save = lambda: out.write_text(json.dumps(res), encoding='utf8')
    if 'full1' not in res: res['full1'] = await ask(full); save()
    if 'full2' not in res: res['full2'] = await ask(full); save()
    if 'compacted' not in res and 'short' not in res:
        t = time.time(); res['ok'] = await s._summarize(tokens, lambda e: None); res['summary_s'] = round(time.time() - t); res['after'] = s._last_input_tokens
        res['checkpoint'] = next((m.content for m in s.messages if m.meta.get('kind') == 'compaction'), None); res['compacted'] = [m.to_dict() for m in s.messages]; save()
    if 'short' not in res: res['short'] = await ask([Message.from_dict(m) for m in res['compacted']]); save()
    print(n, task, tokens, '->', res['after'], 'summary', res['summary_s'], 's', {k: (res[k]['s'], res[k]['in'], res[k]['cached'], res[k]['out'], res[k]['finish']) for k in ('full1', 'short', 'full2')}, 'files', len(files))
if len(sys.argv) < 2:
    for i, p in enumerate(PICK): m, t = load(p[4], p[2]); print(i, p[:4], t, len(m), changed(m, p[4]))
else: asyncio.run(main(int(sys.argv[1])))
