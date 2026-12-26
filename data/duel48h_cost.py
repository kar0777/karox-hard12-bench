"""Spend and lane errors only (prereg duel48h: nothing else of part A is read before part B)."""
import collections, glob, json, sys
c = collections.Counter(); err = collections.Counter(); big = 0
for d in sys.argv[1:]:
    for f in glob.glob(d + '/**/audit*.jsonl', recursive=True):
        for l in open(f, encoding='utf8'):
            r = json.loads(l)
            if r.get('event'): continue
            if r.get('status') != 'success': err[str(r.get('error') or r.get('error_type') or r.get('status'))[:120]] += 1; continue
            i, k, o = (r.get(x) or 0 for x in ('input_tokens', 'cached_input_tokens', 'output_tokens'))
            c['calls'] += 1; c['in'] += i; c['cached'] += k; c['out'] += o; big += i > 100000
usd = ((c['in'] - c['cached']) * .15 + c['cached'] * .03 + c['out'] * .5) / 1e6
print(dict(c), 'calls over 100k tokens', big, '\neval price $%.2f, x2.3 = $%.2f' % (usd, usd * 2.3), '\nerrors', dict(err))
