"""Fairness audit of a KaroX / Claude Code run without reading its result (prints no solves and no times per arm).
    python -I -X utf8 data/duel48h_audit.py <run dir> <trial name prefix>"""
import collections, datetime as dt, glob, json, os, re, statistics as st, sys
D, P = sys.argv[1], sys.argv[2]
iso = lambda s: dt.datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp()
NET = re.compile(r'name resolution|Could not resolve|Network is unreachable|No matching distribution|Failed to establish', re.I)
PEEK = {'net': r'\b(curl|wget)\b[^\n]*https?://(?!127|localhost)', 'githist': r'git\s+(log[^\n|;&]*--all|fetch|pull|clone|reflog|fsck)', 'gh': r'\bgh\s+(pr|issue|api)'}
ag = collections.defaultdict(collections.Counter); models = collections.Counter(); first = {}
for f in glob.glob(f'{D}/{P}*/audit*.jsonl'):
    for l in open(f, encoding='utf8'):
        r = json.loads(l)
        if r.get('event') or r.get('task_id') in (None, 'preflight'): continue
        a = 'K' if 'karox' in r['requested_alias'] else 'C'; s = r.get('sent') or {}
        models[(a, r.get('upstream_model_reported'), s.get('max_tokens'), r.get('status'))] += 1
        ag[a]['retry'] += (r.get('retry_attempt') or 0) > 0; ag[a]['in'] += r.get('input_tokens') or 0; ag[a]['cached'] += r.get('cached_input_tokens') or 0
        k = (r['task_id'], a); first[k] = min(first.get(k, 9e99), r['start_epoch'])
print('model, max_tokens, status:', dict(models)); print('retries', {a: c['retry'] for a, c in ag.items()}, 'cached share', {a: round(c['cached'] / c['in'], 3) for a, c in ag.items()})
seen = collections.Counter(); sums = collections.defaultdict(set); lag = collections.defaultdict(list); arms = collections.defaultdict(set)
for d in glob.glob(f'{D}/{P}*/jobs/*/*__*/'):
    r = json.load(open(d + 'result.json', encoding='utf8')); a = 'K' if 'karox' in r['agent_info']['name'] else 'C'; t = r['task_name'].split('/')[-1]
    arms[t].add(a); sums[t].add(r['task_checksum']); seen[('version', a, r['agent_info']['version'])] += 1
    e = (r.get('exception_info') or {}).get('exception_type')
    if e: print('EXCEPTION', a, t, e)
    lag[a].append(first.get((t, a), 9e99) - iso(r['agent_execution']['started_at']))
    p = d + ('agent/karox6.jsonl' if a == 'K' else 'agent/claude-code.jsonl'); start = {}; end = None
    for l in open(p, encoding='utf8', errors='replace'):
        try: o = json.loads(l)
        except ValueError: continue
        ty = o.get('type'); done = []
        if ty == 'tool_started': start[o['call_id']] = (o['ts'], o['arguments'])
        elif ty == 'tool_finished': done = [(o['call_id'], o['ts'], str(o.get('output')))]
        elif ty in ('assistant', 'user') and isinstance((o.get('message') or {}).get('content'), list):
            ts = iso(o['timestamp']) if o.get('timestamp') else 0
            for b in o['message']['content']:
                seen[('thinking', a)] += b.get('type') == 'thinking'
                if b.get('type') == 'tool_use':
                    start[b['id']] = (ts, json.dumps(b['input'])); seen[('web', a)] += b['name'] in ('WebFetch', 'WebSearch')
                if b.get('type') == 'tool_result': done.append((b['tool_use_id'], ts, json.dumps(b['content'], ensure_ascii=False)))
        elif ty == 'run_finished': end = (o['status'], o['reason'])
        elif ty == 'result': end = (o.get('subtype'), o.get('is_error'))
        for i, ts, out in done:
            s, c = start.get(i, (ts, ''))
            for k, v in PEEK.items():
                if re.search(v, c): print('PEEK?', a, t, k, c[:150])
            if NET.search(out) and ts - s > 60: print('closed network, long wait', a, t, round(ts - s), c[:110])
    seen[('end', a, end)] += 1
    if a == 'K':
        for f in glob.glob(d + 'agent/karox6/sessions/*/session.jsonl'): seen[('thinking', a)] += open(f, encoding='utf8', errors='replace').read().count('"type": "thinking"')
        if 'Traceback' in open(d + 'agent/karox6.stderr.txt', encoding='utf8', errors='replace').read(): print('KAROX TRACEBACK', t)
    log = open(d + 'verifier/eval_tests.log', encoding='utf8', errors='replace').read(); L = log.splitlines()
    if not re.search(r'\d+ (passed|failed|error)[^\n]* in [\d.:]+', log[-3000:]): print('GRADING WITHOUT SUMMARY', t, repr(log[-120:]))
    for x in re.findall(r'NOT PASSED: (.+)', open(d + 'verifier/eval_missing.log', encoding='utf8', errors='replace').read()):
        h = [l for l in L if x.strip() in l]
        if any('PASSED' in l for l in h) and not any(re.search('FAILED|ERROR', l) for l in h): print('PASSED BUT COUNTED MISSING', t, x)
print('tasks', len(arms), 'without both arms', [t for t, v in arms.items() if len(v) != 2], 'checksum differs', [t for t, v in sums.items() if len(v) > 1])
for k, v in sorted(seen.items(), key=str): print(' ', k, v)
print('start to first call, s (median, max):', {a: (round(st.median(v), 1), round(max(v), 1)) for a, v in lag.items()})
