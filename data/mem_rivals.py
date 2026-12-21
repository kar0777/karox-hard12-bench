# $0: container peak memory and CPU, KaroX vs every rival CLI on the same tasks of the same run
import statistics as st,glob,json,os,collections
from mem_audit import load
for r in sorted(glob.glob('*_run')):
  names=collections.Counter()
  for p in glob.glob(r+'/*/jobs/*/*/result.json'):
    names[json.load(open(p,encoding='utf8'))['agent_info']['name'].replace('-hard12','')]+=1
  if 'karox6' not in names:continue
  k=load(r,'karox6')
  for o in names:
    if o.startswith('karox'):continue
    c=load(r,o);s=[t for t in k if t in c and k[t][0] and c[t][0]]
    if len(s)<5:continue
    print(f"{r:14} {o:18} n={len(s):3} peak MB {st.median(k[t][0] for t in s):5.0f} vs {st.median(c[t][0] for t in s):5.0f} ratio {st.median(k[t][0]/c[t][0] for t in s):.2f} heavier in {sum(k[t][0]>c[t][0] for t in s):3} | anon ratio {st.median(k[t][1]/max(1,c[t][1]) for t in s):.2f} | CPU ratio {st.median(k[t][2]/max(1,c[t][2]) for t in s):.2f}")
