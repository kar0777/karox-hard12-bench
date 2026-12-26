"""duel48h quality on tasks both solve (blind, Gemini Neon). python -I -X utf8 data/duel48h_unblind.py <review.jsonl> ..."""
import collections, json, random, statistics as S, sys
K = json.load(open('data/duel48h_blind_key.json')); E = json.load(open('data/duel48h_eval.json', encoding='utf8'))['trials']
d = []; w = collections.Counter(); px = collections.Counter(); rows = []
for f in sys.argv[1:]:
    for l in open(f, encoding='utf8'):
        if not l.strip(): continue
        r = json.loads(l); k = K[r['task']]; s = {k['X']: r['mergeable_X'], k['Y']: r['mergeable_Y']}; px[r['better']] += 1
        x = s['karox6'] - s['claude-code']; d.append(x); win = k[r['better']] if r['better'] in 'XY' else 'tie'; w[win] += 1
        rows.append((x, r['task'], k['task'][4:], win, 'X=' + k['X'], r['reason']))
rng = random.Random(12); b = sorted(S.mean(rng.choices(d, k=len(d))) for _ in range(10000))
print(f'n={len(d)} of {len(K)}, better {dict(w)}, positions {dict(px)}, KaroX - Claude Code {S.mean(d):+.2f} [{b[249]:+.2f}, {b[9749]:+.2f}]')
def diff(t, a): return open(E[t + '|' + a]['dir'].replace('\\', '/') + '/verifier/agent.diff', encoding='utf8', errors='replace').read()
for a in ('karox6', 'claude-code'):
    D = [diff(k['task'], a) for k in K.values()]
    print(a, 'with a test file', sum(any(l.startswith('+++ b/') and 'test' in l.lower() for l in x.splitlines()) for x in D), 'median added lines', S.median(sum(l.startswith('+') and not l.startswith('+++') for l in x.splitlines()) for x in D))
for r in sorted(rows): print(r)
