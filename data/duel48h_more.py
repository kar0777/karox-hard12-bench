"""duel48h: the sensitivity checks fixed in the prereg, list price per arm, use of final_check."""
import collections, datetime as dt, glob, json, math, random, statistics as st
iso = lambda s: dt.datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp()
T = collections.defaultdict(dict); fc = collections.Counter(); long = collections.Counter()
for d in glob.glob('data/duel48h_run/trial-*/jobs/*/*__*/'):
    r = json.load(open(d + 'result.json', encoding='utf8')); a = 'K' if 'karox' in r['agent_info']['name'] else 'C'; e = r['agent_execution']
    t = r['task_name'].split('/')[-1]; T[t][a] = iso(e['finished_at']) - iso(e['started_at']); T[t]['part'] = d.replace('\\', '/').split('trial-')[1][0]
    T[t]['s' + a] = r['verifier_result']['rewards']['reward'] >= 1
    if a == 'K':
        n = 0; start = {}
        for l in open(d + 'agent/karox6.jsonl', encoding='utf8'):
            o = json.loads(l)
            if o['type'] == 'tool_started': start[o['call_id']] = (o['ts'], o['name'])
            elif o['type'] == 'tool_finished':
                s, name = start[o['call_id']]; n += name == 'final_check'; long['K ' + name] += (o['ts'] - s) if o['ts'] - s > 100 else 0
        fc['trials'] += 1; fc['used'] += n > 0; fc['calls'] += n
def geo(ts, name):
    v = [math.log(max(T[t]['K'], 10) / max(T[t]['C'], 10)) for t in ts]; rng = random.Random(12)
    b = sorted(sum(rng.choices(v, k=len(v))) / len(v) for _ in range(10000))
    print(f'{name:44} n={len(ts)} {math.exp(sum(v)/len(v)):.2f} [{math.exp(b[249]):.2f}, {math.exp(b[9749]):.2f}]  median {math.exp(st.median(v)):.2f}  total {sum(T[t]["K"] for t in ts):.0f} vs {sum(T[t]["C"] for t in ts):.0f} s, KaroX faster in {sum(x < 0 for x in v)}')
A = sorted(T); H = ('graphistry-pygraphistry-2386', 'crossgl-crosstl-3771', 'apache-iceberg-python-4280')
geo(A, 'all'); geo([t for t in A if 'graphistry-2255' not in t], 'without graphistry-2255'); geo([t for t in A if not t.endswith(H)], 'without the three longest')
geo([t for t in A if T[t]['part'] == 'a'], 'part A'); geo([t for t in A if T[t]['part'] == 'b'], 'part B')
geo([t for t in A if T[t]['C'] <= 300], 'descriptive: Claude Code at most 300 s'); geo([t for t in A if T[t]['C'] <= 120], 'descriptive: Claude Code at most 120 s'); geo([t for t in A if T[t]['sK'] and T[t]['sC']], 'descriptive: both solve')
usd = collections.Counter()
for f in glob.glob('data/duel48h_run/trial-*/audit*.jsonl'):
    for l in open(f, encoding='utf8'):
        r = json.loads(l)
        if r.get('event') or r.get('status') != 'success': continue
        i, k, o = (r.get(x) or 0 for x in ('input_tokens', 'cached_input_tokens', 'output_tokens'))
        a = 'preflight' if r.get('task_id') in (None, 'preflight') else 'K' if 'karox' in r['requested_alias'] else 'C'
        usd[a] += (5 if i > 100000 else 1) * ((i - k) * .125 + k * .01 + o * .5) / 1e6
print('list price $', {a: round(v, 3) for a, v in usd.items()}, 'total', round(sum(usd.values()), 2)); print('final_check', dict(fc), 'seconds in calls over 100 s', {k: round(v) for k, v in long.items() if v})
print('solves both', sum(T[t]['sK'] and T[t]['sC'] for t in A), 'neither', sum(not T[t]['sK'] and not T[t]['sC'] for t in A))
