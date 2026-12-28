"""sonnet56 (prereg/sonnet56.md): KaroX vs Claude Code on Sonnet 5.6. Runs offline on downloaded run dirs:
    python -X utf8 sonnet56_eval.py <run dir> [<run dir> ...] [--json out.json]     (later dirs replace earlier trials of a task)
A pair counts if both trials reached the model, have a verifier result and did not end on a fault of the provider or the bench."""
import collections, datetime as dt, glob, json, math, os, random, sys

ARMS = ('karox6', 'claude_code'); NAMES = {'karox6': 'karox6', 'claude-code': 'claude_code', 'claude_code': 'claude_code'}
args = sys.argv[1:]; OUT = None
if '--json' in args:
    i = args.index('--json'); OUT = args[i + 1]; del args[i:i + 2]
ts = lambda s: dt.datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp()


def agent_end(arm, td):
    """How the agent's own log ends: (status, reason)."""
    p = os.path.join(td, 'agent', 'karox6.jsonl' if arm == 'karox6' else 'claude-code.jsonl'); end = ('no end', '')
    if os.path.exists(p):
        for l in open(p, encoding='utf8', errors='replace'):
            try:
                if arm == 'karox6' and '"run_finished"' in l:
                    o = json.loads(l); end = (str(o.get('status')), str(o.get('reason') or ''))
                elif arm != 'karox6' and '"type":"result"' in l:
                    o = json.loads(l); end = ('error' if o.get('is_error') else str(o.get('subtype')), str(o.get('result') or '')[:200] if o.get('is_error') else '')
            except ValueError:
                pass
    return end


FAM = {l.strip().split('/')[-1]: 'tb' if '/tb' in l else 'deepswe' for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sets', 'sonnet56.txt'))}
T = {}
for d in args:
    for root in sorted(glob.glob(d + '/trial-*')):
        A = collections.defaultdict(lambda: collections.Counter()); stop = False
        for f in glob.glob(root + '/audit-*.jsonl'):
            for l in open(f, encoding='utf8'):
                r = json.loads(l)
                if r.get('task_id') == 'preflight':
                    continue
                stop |= r.get('event') == 'budget_stop'
                if r.get('event'):
                    continue
                a = A[r['harness']]
                a['cost'] += r.get('cost_usd') or 0
                if r.get('status') != 'success':
                    a['failed'] += 1; continue
                a['calls'] += 1; a['in'] += r['input_tokens']; a['cached'] += r['cached_input_tokens']; a['written'] += r['cache_written_tokens']
                a['out'] += r['output_tokens']; a['think'] += r['reasoning_tokens'] or 0; a['model_s'] += r['latency_s']
                a['max_in'] = max(a['max_in'], r['input_tokens'])
        C = {}
        for f in glob.glob(root + '/gw/cstats.log'):
            for l in open(f, encoding='utf8', errors='replace'):
                p = l.split()
                if len(p) == 6 and p[1].endswith('__env-main-1') and p[2].isdigit():
                    k = p[1].removesuffix('__env-main-1').lower(); o = C.get(k, (0, 0))
                    C[k] = (max(o[0], int(p[2]) / 1e6), max(o[1], int(p[4]) / 2 ** 20 if p[4].isdigit() else 0))
        for p in glob.glob(root + '/jobs/*/*/result.json'):
            r = json.load(open(p, encoding='utf8'))
            if 'task_name' not in r:
                continue
            arm = NAMES[r['agent_info']['name'].replace('-hard12', '')]; td = os.path.dirname(p); task = r['task_name'].split('/')[-1]
            a = A[arm]; ae = r.get('agent_execution') or {}; rew = (r.get('verifier_result') or {}).get('rewards') or {}
            exc = (r.get('exception_info') or {}).get('exception_type') or ''; st, why = agent_end(arm, td)
            void = None
            if not a['calls']: void = 'never reached the model'
            elif not rew: void = 'no verifier result'
            elif exc == 'CancelledError': void = 'cancelled'
            elif stop: void = 'stopped by the job budget'
            elif (rew.get('reward') or 0) < 1:
                w = why.lower()
                if arm == 'karox6' and w.startswith(('rate_limit', 'server', 'quota', 'provider', 'gateway', 'api')): void = 'provider: ' + why[:80]
                elif arm != 'karox6' and st == 'error' and 'api error' in w: void = 'provider: ' + why[:80]
            c = C.get(os.path.basename(td).lower(), (0, 0))
            T[(task, arm)] = dict(a, family=FAM.get(task, '?'), dir=td, solved=int((rew.get('reward') or 0) >= 1), reward=rew.get('reward'),
                                  sec=ts(ae['finished_at']) - ts(ae['started_at']) if ae.get('finished_at') else 0, exc=exc, end=st, why=why[:160], cpu=c[0], mem=c[1], void=void)
tasks = sorted({t for t, _ in T}); valid = []
for t in tasks:
    v = [f'{a}: ' + (T[(t, a)]['void'] if (t, a) in T else 'missing') for a in ARMS if (t, a) not in T or T[(t, a)]['void']]
    if v: print('VOID', t, v)
    else: valid.append(t)
print(f'pairs {len(tasks)}, valid {len(valid)}\n')
print(f"{'task':44} {'solved K C':>11} {'$ K':>6} {'$ C':>6} {'s K':>5} {'s C':>5} {'calls':>8} {'out k':>12}  ends")
for t in tasks:
    if all((t, a) in T for a in ARMS):
        k, c = (T[(t, a)] for a in ARMS)
        print(f"{t[:44]:44} {k['solved']:>8} {c['solved']:>2} {k.get('cost', 0):6.2f} {c.get('cost', 0):6.2f} {k['sec']:5.0f} {c['sec']:5.0f} {k.get('calls', 0):>4}/{c.get('calls', 0):<3} {k.get('out', 0) / 1e3:5.1f}/{c.get('out', 0) / 1e3:<5.1f}  {k['end']} {k['exc']} | {c['end']} {c['exc']}{'  VOID' if t not in valid else ''}")
S = {a: sum(T[(t, a)]['solved'] for t in valid) for a in ARMS}
ko = [t for t in valid if T[(t, 'karox6')]['solved'] > T[(t, 'claude_code')]['solved']]; co = [t for t in valid if T[(t, 'karox6')]['solved'] < T[(t, 'claude_code')]['solved']]
n = len(ko) + len(co); m = max(len(ko), len(co)); p = min(1.0, 2 * sum(math.comb(n, i) for i in range(m, n + 1)) / 2 ** n) if n else 1.0
diff = len(ko) - len(co); verdict = 'LEAD' if diff >= 5 and p < .1 else 'BEHIND' if diff <= -5 and p < .1 else 'LEVEL (not shown)'
print(f"\nPRIMARY solves KaroX {S['karox6']} - Claude Code {S['claude_code']} of {len(valid)}: {diff:+d}, sign test p = {p:.3f} -> {verdict}\n  only KaroX: {ko}\n  only Claude Code: {co}")
for fam in ('tb', 'deepswe'):
    f = [t for t in valid if T[(t, 'karox6')]['family'] == fam]; print(f'  {fam}: {sum(T[(t, "karox6")]["solved"] for t in f)}:{sum(T[(t, "claude_code")]["solved"] for t in f)} of {len(f)}')
res = dict(solves=S, n=len(valid), p=p, verdict=verdict, only_karox=ko, only_claude=co)


def ratio(key, floor, sel, name):
    v = [math.log(max(T[(t, 'karox6')].get(key, 0), floor) / max(T[(t, 'claude_code')].get(key, 0), floor)) for t in sel]
    if not v: return
    rng = random.Random(12); b = sorted(sum(rng.choices(v, k=len(v))) / len(v) for _ in range(10000)); g, l, h = (math.exp(x) for x in (sum(v) / len(v), b[249], b[9749]))
    x, y = (sum(T[(t, a)].get(key, 0) for t in sel) for a in ARMS); res[name] = dict(n=len(v), geo=g, lo=l, hi=h, karox=x, claude=y)
    print(f"  {name:22} n={len(v):2} KaroX/Claude Code {g:.2f} [{l:.2f}, {h:.2f}] {'LOWER' if h < 1 else 'HIGHER' if l > 1 else 'open'}   totals {x:.5g} vs {y:.5g}")


# prereg note 2026-12-28: a pair where an arm was refused by the model and did no work counts for the solves, not for the ratios
refused = [t for t in valid if any(T[(t, a)].get('calls', 0) <= 1 and 'content_filter' in T[(t, a)]['why'] for a in ARMS)]
work = [t for t in valid if t not in refused]
print('\nSECONDARY', f'(without the refused {refused})' if refused else '')
stats = [t for t in work if all(T[(t, a)]['mem'] for a in ARMS)]
for key, fl, name, sel in (('cost', 1e-3, 'price', work), ('sec', 10, 'agent time', work), ('cpu', 1, 'CPU s', stats), ('mem', 1, 'peak memory MiB', stats), ('calls', 1, 'model calls', work), ('out', 100, 'output tokens', work), ('model_s', 1, 'model time (descr.)', work), ('in', 100, 'input tokens (descr.)', work)):
    ratio(key, fl, sel, name)
both = [t for t in valid if all(T[(t, a)]['solved'] for a in ARMS)]; print('  on tasks both solved:'); ratio('sec', 10, both, 'time, both solved'); ratio('cost', 1e-3, both, 'price, both solved')
for a in ARMS: print(f"  {a}: price per solve ${sum(T[(t, a)].get('cost', 0) for t in valid) / max(S[a], 1):.3f}")
print(f"\nspend of the counted runs ${sum(x.get('cost', 0) for x in T.values()):.2f}")
if OUT: json.dump(dict(res, trials={'|'.join(k): v for k, v in T.items()}), open(OUT, 'w', encoding='utf8'), indent=0)
