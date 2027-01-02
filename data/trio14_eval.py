"""trio14 (data/prereg/trio14.md): KaroX vs Claude Code and vs OpenCode on the InferDex lane.
    python -I trio14_eval.py <run dir> [<re-run dir> ...]   (a later dir replaces earlier trials of a task)

One validity rule for every arm. Agent time is net of the time the calls of that arm stood in the gateway's own
queue (the lane allows 20 requests a minute): the union of [start_epoch, start_epoch + queue_s]."""
import collections, datetime as dt, glob, json, math, os, random, sys

ARMS = ('karox6', 'claude_code', 'opencode_v2')
PAIRS = (('karox6', 'claude_code'), ('karox6', 'opencode_v2'))
PRICE = (0.3, 0.006, 1.2)  # USD per 1M uncached input / cached input / output: the lane's own list price
METRICS = (('net', 10, 'agent time, net'), ('sec', 10, 'agent time, raw'), ('cost', 1e-4, 'cost'), ('calls', 1, 'model calls'),
           ('out', 100, 'output tokens'), ('cpu', 1, 'CPU seconds'), ('mem', 1, 'peak MiB'))


def iso(s):
    return dt.datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp()


def union(spans, lo, hi):
    total, end = 0.0, lo
    for a, b in sorted(spans):
        a, b = max(a, end), min(b, hi)
        if b > a:
            total += b - a
            end = b
    return total


def load(root):
    calls, checks = collections.defaultdict(list), collections.defaultdict(collections.Counter)
    for f in glob.glob(root + '/audit*.jsonl'):
        for line in open(f, encoding='utf8'):
            r = json.loads(line)
            if r.get('task_id') in (None, 'preflight') or r.get('event') or r.get('harness') not in ARMS:
                continue
            calls[(r['task_id'], r['harness'])].append(r)
            checks[r['harness']].update({k: v for k, v in (r.get('reasoning_check') or {}).items()})
    stats = {}
    for f in glob.glob(root + '/gw/cstats.log'):
        for line in open(f, encoding='utf8', errors='replace'):
            p = line.split()
            if len(p) == 6 and p[1].endswith('__env-main-1') and p[2].isdigit():
                name = p[1].removesuffix('__env-main-1').lower()
                o = stats.get(name, (0, 0))
                stats[name] = (max(o[0], int(p[2]) / 1e6), max(o[1], int(p[4]) / 2 ** 20 if p[4].isdigit() else 0))
    out = {}
    for p in glob.glob(root + '/jobs/*/*/result.json'):
        r = json.load(open(p, encoding='utf8'))
        if 'task_name' not in r:
            continue
        arm = r['agent_info']['name'].replace('-hard12', '').replace('-', '_')
        task = r['task_name'].split('/')[-1]
        mine = sorted(calls.get((task, arm), []), key=lambda c: c.get('start_epoch') or 0)
        ok = [c for c in mine if c.get('status') == 'success']
        ae = r.get('agent_execution') or {}
        lo, hi = (iso(ae['started_at']), iso(ae['finished_at'])) if ae.get('started_at') and ae.get('finished_at') else (0, 0)
        wait = union([(c['start_epoch'], c['start_epoch'] + (c.get('queue_s') or 0)) for c in mine if c.get('start_epoch')], lo, hi)
        s = [sum(c.get(k) or 0 for c in ok) for k in ('input_tokens', 'cached_input_tokens', 'output_tokens')]
        reward = ((r.get('verifier_result') or {}).get('rewards') or {}).get('reward')
        exc = (r.get('exception_info') or {}).get('exception_type')
        why = ('never reached the model' if not ok else 'cancelled' if exc == 'CancelledError' else 'no verifier result' if reward is None
               else 'ended on a failed model call' if reward < 1 and mine[-1].get('status') != 'success' else None)
        cpu, mem = stats.get(os.path.basename(os.path.dirname(p)).lower(), (0, 0))
        out[(task, arm)] = dict(solved=int((reward or 0) >= 1), sec=hi - lo, net=hi - lo - wait, wait=wait, calls=len(ok), out=s[2],
                                cost=((s[0] - s[1]) * PRICE[0] + s[1] * PRICE[1] + s[2] * PRICE[2]) / 1e6, cpu=cpu, mem=mem,
                                failed=len(mine) - len(ok), limit=exc == 'AgentTimeoutError' or hi - lo >= 3590, void=why)
    return out, checks


def boot(v, f=lambda x: x):
    rng = random.Random(12)
    b = sorted(f(sum(rng.choices(v, k=len(v))) / len(v)) for _ in range(10000))
    return b[249], b[9749]


def main():
    trials, checks = {}, collections.defaultdict(collections.Counter)
    for d in sys.argv[1:]:
        for root in sorted(glob.glob(d + '/trial-*')):
            t, c = load(root)
            trials.update(t)
            for a, v in c.items():
                checks[a].update(v)
    tasks = sorted({t for t, _ in trials})
    for t in tasks:
        bad = [f"{a}: {trials[(t, a)]['void'] if (t, a) in trials else 'missing'}" for a in ARMS if (t, a) not in trials or trials[(t, a)]['void']]
        if bad:
            print('VOID', t, bad)
    for a in ARMS:
        c, x = checks[a], [v for (t, b), v in trials.items() if b == a]
        seen = c['match'] + c['mismatch'] + c['missing']
        good = not c['mismatch'] and not c['collisions'] and c['missing'] <= 0.05 * max(seen, 1)
        print(f"{a:12} thinking gate {'PASS' if good else 'FAIL'} {dict(c)}; failed calls {sum(v['failed'] for v in x)}; time limit hit {sum(v['limit'] for v in x)}; "
              f"queue {sum(v['wait'] for v in x):.0f} s")
    res = {}
    for x, y in PAIRS:
        ids = [t for t in tasks if all((t, a) in trials and not trials[(t, a)]['void'] for a in (x, y))]
        d = [trials[(t, x)]['solved'] - trials[(t, y)]['solved'] for t in ids]
        lo, hi = boot(d, lambda m: round(m * len(d)))
        n = [sum(trials[(t, a)]['solved'] for t in ids) for a in (x, y)]
        print(f'\n{x} vs {y}: pairs {len(ids)}; solved {n[0]} vs {n[1]}, {n[0] - n[1]:+d} [{lo:+d}, {hi:+d}]')
        print('  only', x, [t for t, v in zip(ids, d) if v > 0], '\n  only', y, [t for t, v in zip(ids, d) if v < 0])
        res[f'{x}/{y}'] = row = dict(pairs=len(ids), solved=n, ci=[lo, hi])
        for key, floor, name in METRICS:
            use = [t for t in ids if key not in ('cpu', 'mem') or all(trials[(t, a)][key] for a in (x, y))]
            if not use:
                continue
            v = [math.log(max(trials[(t, x)][key], floor) / max(trials[(t, y)][key], floor)) for t in use]
            a, b = boot(v, math.exp)
            total = [sum(trials[(t, z)][key] for t in use) for z in (x, y)]
            row[key] = [math.exp(sum(v) / len(v)), a, b, *total, math.exp(sorted(v)[len(v) // 2])]
            print(f'  {name:16} {row[key][0]:.2f} [{a:.2f}, {b:.2f}]  median {row[key][5]:.2f}  totals {total[0]:.4g} vs {total[1]:.4g}  (n={len(use)})')
    json.dump(dict(result=res, trials={f'{t}|{a}': v for (t, a), v in trials.items()}), open('trio14_eval.json', 'w'), indent=1)


main()
