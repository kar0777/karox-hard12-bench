"""duel13h (prereg duel13h.md): fg2_eval.py for karox6 vs claude-code on the Anthropic lane; writes duel1012h_eval.json.
(arm from the audit alias / result agent name / trial name instead of the job name).
    python -I fg2_eval.py <run dir> [<re-run dir> ...]   (later dirs replace earlier trials of a task)

Validity, ONE function for every arm (prereg): a trial is void if it never reached the model, was
cancelled by the watchdog, has no verifier result, or ended on a provider/gateway error without a
solve. A task counts only if every arm is valid. Reasoning gate from the gateway audit's
reasoning_check. Primary: paired solves karox6 - codex, bootstrap 10,000, seed 12. Secondary:
per-task geometric-mean ratios (time, cost, calls, output tokens from the audit; CPU/peak memory
from gw/cstats.log)."""
import collections, glob, json, math, os, random, sys

ARMS = ('karox6', 'claude-code')
TRIAL_ARM = {}  # lower-case trial name -> arm, for cstats
PRICE = (0.15, 0.03, 0.50)  # USD per 1M input / cached / output, one list for every arm (as codex12)
PROVIDER = ('rate_limit', 'server', 'quota', 'provider', 'gateway', 'api')


def arm_of(d):
    return d.rsplit('-', 1)[-1]


def agent_log_error(arm, trial_dir):
    """Did the agent itself end on a provider/gateway error? (from its own log)."""
    if arm.startswith('karox6'):
        p = os.path.join(trial_dir, 'agent', 'karox6.jsonl')
        if not os.path.exists(p):
            return None
        reason = ''
        for line in open(p, encoding='utf8', errors='replace'):
            if '"run_finished"' in line:
                try:
                    reason = str(json.loads(line).get('reason') or '')
                except ValueError:
                    pass
        return 'karox:' + reason if reason.lower().startswith(PROVIDER) else None
    p = os.path.join(trial_dir, 'agent', 'codex.jsonl')
    s = open(p, encoding='utf8', errors='replace').read() if os.path.exists(p) else ''
    if '"type":"turn.failed"' in s:
        return 'codex:turn.failed'
    if '"type":"error"' in s and '"type":"turn.completed"' not in s:
        return 'codex:error'
    return None


def time_limited(arm, trial_dir):
    p = os.path.join(trial_dir, 'agent', 'karox6.jsonl')
    if not arm.startswith('karox6') or not os.path.exists(p):
        return False
    return any('"run_finished"' in l and '"reason": "time limit' in l for l in open(p, encoding='utf8', errors='replace'))


def validity(arm, trial_dir, result, calls):
    """Return None if the trial is valid, else why it is void. Same rule for every arm."""
    if result is None:
        return 'missing'
    rew = ((result.get('verifier_result') or {}).get('rewards') or {}).get('reward')
    exc = (result.get('exception_info') or {}).get('exception_type')
    if calls == 0:
        return 'never reached the model'
    if exc == 'CancelledError':
        return 'cancelled'
    if rew is None:
        return 'no verifier result'
    if rew < 1:
        e = agent_log_error(arm, trial_dir)
        if e:
            return 'provider error: ' + e
        if time_limited(arm, trial_dir):
            return None  # the agent's own log ends on its time limit: valid, whatever Harbor recorded afterwards (fix 2026-12-19)
        if exc and any(k in exc.lower() for k in ('ratelimit', 'rate_limit', 'capacity', 'apierror', 'apiconnection')):
            return 'provider error: ' + exc
    return None


# ---- load: later run dirs replace earlier trials
trials = {}   # (task, arm) -> dict
audit = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0, 0, 0]))  # dir->(task,arm)->[calls,in,cached,out,fail]
rc = collections.defaultdict(collections.Counter)
coll = collections.Counter()
for d in sys.argv[1:]:
    seen = {}
    for root in sorted(glob.glob(d + '/trial-*')):
        for f in glob.glob(root + '/audit*.jsonl'):
            for line in open(f, encoding='utf8'):
                r = json.loads(line)
                if r.get('task_id') in (None, 'preflight') or r.get('event'):
                    continue
                arm = {'claude-haiku-5-5': 'claude-code'}.get(r.get('requested_alias') or '', (r.get('requested_alias') or '').replace('hard12-', ''))
                if arm not in ARMS:
                    continue
                a = audit[d][(r['task_id'], arm)]
                if r.get('status') != 'success':
                    a[4] += 1
                    continue
                a[0] += 1; a[1] += r.get('input_tokens') or 0; a[2] += r.get('cached_input_tokens') or 0; a[3] += r.get('output_tokens') or 0
                c = r.get('reasoning_check') or {}
                for k, v in c.items():
                    if k == 'collisions':
                        coll[arm] = max(coll[arm], v)
                    else:
                        rc[arm][k] += v
        for p in glob.glob(root + '/jobs/*/*/result.json'):
            r = json.load(open(p, encoding='utf8'))
            if 'task_name' not in r:
                continue
            arm = r['agent_info']['name'].replace('-hard12', '')
            TRIAL_ARM[os.path.basename(os.path.dirname(p)).lower()] = arm
            seen[(r['task_name'].split('/')[-1], arm)] = (os.path.dirname(p), r)
        for hf in glob.glob(root + '/harbor_failures*.txt'):
            for line in open(hf, encoding='utf8'):
                if line.strip():
                    t = line.split()[0].split('-', 3)[-1]
                    for arm in ARMS:
                        seen.setdefault((t, arm), (None, None))
    for (t, arm), (td, r) in seen.items():
        a = audit[d].get((t, arm), [0, 0, 0, 0, 0])
        ae = (r or {}).get('agent_execution') or {}
        import datetime as dt
        iso = lambda s: dt.datetime.fromisoformat(s.replace('Z', '+00:00'))
        sec = (iso(ae['finished_at']) - iso(ae['started_at'])).total_seconds() if ae.get('finished_at') and ae.get('started_at') else 0
        rew = ((r or {}).get('verifier_result') or {}).get('rewards') or {}
        trials[(t, arm)] = dict(dir=td, src=d, solved=int((rew.get('reward') or 0) >= 1), sec=sec, calls=a[0],
                                cost=((a[1] - a[2]) * PRICE[0] + a[2] * PRICE[1] + a[3] * PRICE[2]) / 1e6, out=a[3],
                                void=validity(arm, td, r, a[0]))

tasks = sorted({t for t, _ in trials})
print('trials', len(trials), 'tasks', len(tasks))
voids = {t: [f'{a}:{trials[(t, a)]["void"] if (t, a) in trials else "missing"}' for a in ARMS
             if (t, a) not in trials or trials[(t, a)]['void']] for t in tasks}
for t, v in voids.items():
    if v:
        print('VOID', t, v)
valid = [t for t in tasks if not voids[t]]
print('valid tasks', len(valid), 'of', len(tasks))

# ---- reasoning gate
print('\nReasoning gate (mismatch=0, collisions=0, missing<=5% of checked replies)')
gate_ok = True
for a in ARMS:
    c = rc[a]; checked = c['match'] + c['mismatch'] + c['missing']
    miss = c['missing'] / checked if checked else 0
    ok = c['mismatch'] == 0 and coll[a] == 0 and miss <= 0.05
    gate_ok &= ok
    print(f'  {a:8} {dict(c)} collisions={coll[a]} missing={100 * miss:.2f}%  {"PASS" if ok else "FAIL"}')
print('  gate', 'PASS' if gate_ok else 'FAIL')


def boot(diffs):
    rng = random.Random(12); n = len(diffs)
    b = sorted(sum(rng.choices(diffs, k=n)) for _ in range(10000)) if n else [0] * 10000
    return b[249], b[9749]


def geo(x, y, key, floor):
    v = [math.log(max(trials[(t, x)][key], floor) / max(trials[(t, y)][key], floor)) for t in valid]
    m = sum(v) / len(v)
    rng = random.Random(12)
    b = sorted(sum(rng.choices(v, k=len(v))) / len(v) for _ in range(10000))
    return math.exp(m), math.exp(b[249]), math.exp(b[9749])


def compare(x, y, label):
    d = [trials[(t, x)]['solved'] - trials[(t, y)]['solved'] for t in valid]
    sx = sum(trials[(t, x)]['solved'] for t in valid); sy = sum(trials[(t, y)]['solved'] for t in valid)
    lo, hi = boot(d)
    verdict = f'{x} ahead' if lo > 0 else f'{y} ahead' if hi < 0 else 'tie'
    print(f'\n{label}: valid {len(valid)}; {x} {sx}, {y} {sy}; diff {sx - sy:+d}, 95% CI [{lo:+d}, {hi:+d}] -> {verdict}')
    print(f'  only {x}:', [t for t in valid if trials[(t, x)]['solved'] > trials[(t, y)]['solved']])
    print(f'  only {y}:', [t for t in valid if trials[(t, y)]['solved'] > trials[(t, x)]['solved']])
    for key, fl, name in (('sec', 10, 'agent time'), ('cost', 1e-4, 'cost'), ('calls', 1, 'calls'), ('out', 100, 'output tokens')):
        g, l, h = geo(x, y, key, fl)
        tx = sum(trials[(t, x)][key] for t in valid); ty = sum(trials[(t, y)][key] for t in valid)
        print(f'  {name:14} {x}/{y} geo-mean {g:.2f} [{l:.2f}, {h:.2f}]   totals {tx:.4g} vs {ty:.4g}')
    return dict(n=len(valid), x=sx, y=sy, ci=[lo, hi], verdict=verdict)


res = {'flag': compare('karox6', 'claude-code', 'karox6 vs claude-code (Haiku)')}

# ---- CPU / peak memory of the main container (cstats.log), latest trial per task+arm
cs = {}
for d in sys.argv[1:]:
    for root in glob.glob(d + '/trial-*'):
        for f in glob.glob(root + '/gw/cstats.log'):
            last = {}
            for line in open(f, encoding='utf8', errors='replace'):
                p = line.split()
                if len(p) == 6 and p[1].endswith('__env-main-1') and p[2].isdigit():
                    tr = p[1].removesuffix('__env-main-1'); o = last.get(tr, (0, 0))
                    last[tr] = (max(o[0], int(p[2]) / 1e6), max(o[1], int(p[4]) / 2 ** 20 if p[4].isdigit() else 0))
            for tr, v in last.items():
                if tr.lower() in TRIAL_ARM:
                    cs[(tr.rsplit('__', 1)[0], TRIAL_ARM[tr.lower()])] = v
print('\nCPU / peak memory of the main container (paired on valid tasks with stats)')
for x, y in (('karox6', 'claude-code'),):
    both = [t for t in valid if (t, x) in cs and (t, y) in cs]
    if not both:
        continue
    for i, name in ((0, 'CPU-s'), (1, 'peak MiB')):
        v = [math.log(max(cs[(t, x)][i], 1) / max(cs[(t, y)][i], 1)) for t in both]
        print(f'  {x}/{y} {name:8} n={len(both)} geo-mean {math.exp(sum(v) / len(v)):.2f}  totals {sum(cs[(t, x)][i] for t in both):.0f} vs {sum(cs[(t, y)][i] for t in both):.0f}')

json.dump({'valid': valid, 'voids': voids, 'gate': gate_ok, **res,
           'trials': {f'{t}|{a}': {k: v for k, v in r.items() if k != 'dir'} | {'dir': r['dir']} for (t, a), r in trials.items()}},
          open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'duel1012h_eval.json'), 'w'), indent=0)
