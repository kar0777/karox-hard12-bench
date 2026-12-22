import json,collections,sys
o=collections.defaultdict(dict)
for l in open(sys.argv[1],encoding='utf8'):
    z=json.loads(l);o[z['arm']][z['case'],z['k']]=z
for a,v in sorted(o.items()):
    c=collections.Counter(z['got'] or ('END' if z['acts'] and z['acts'][-1]=='END' else 'none in 4 steps') for z in v.values());print(a,len(v),dict(c))
for case in sorted({k[0] for v in o.values() for k in v}):
    print(case[4:40].ljust(38),*[a+':'+' '.join((o[a][case,k]['got'] or '-')[:6] for k in range(8) if (case,k) in o[a]) for a in sorted(o)])
