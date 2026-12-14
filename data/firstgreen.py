"""Read-out of prereg firstgreen12: python firstgreen.py <dir with snap artifacts>"""
import sys,glob,json,re;sys.path.insert(0,'.')
from eff_common import *
K=karox(H+'/codex12_run');rows=[json.loads(l) for f in glob.glob(sys.argv[1]+'/**/prefix.jsonl',recursive=True) for l in open(f,encoding='utf8')]
print('trials',len(rows),'faithful',sum(bool(r.get('faithful')) for r in rows))
def green(c): return c['kind']=='test' and re.search(r'\d+ passed|^OK\b|\nOK\b',c['out']) and not re.search(r'[1-9]\d* (failed|errors?)\b|FAILED|\nERROR',c['out'])
tm=lambda ss:sum(s['model_s']+sum(c['dur'] for c in s['calls']) for s in ss)
POL={'first green':lambda st,e,g:g[0],'second green':lambda st,e,g:g[1] if len(g)>1 else None,'first green + 1 more src edit-free green':None}
tab=[]
for r in sorted(rows,key=lambda r:r['task']):
    st=K[r['task']]['steps'];S=r.get('states') or [];rw=r.get('rewards') or {}
    if not S: print('SKIP',r['task'],r.get('note'),r.get('notes'));continue
    rep=rw.get(S[-1][1]);gi=[s['i'] for s in st if s['i']>=S[0][0] and any(green(c) for c in s['calls'])]
    def at(step):
        k=[k for s,k in S if s<=step];return rw.get(k[-1]) if k else None
    first=next((s for s,k in S if rw.get(k) in('1','1.0')),None)
    total=tm(st);row=dict(task=r['task'],ok=r['faithful'],final=r['final_reward'],replay_final=rep,steps=len(st),nstates=len(S),green1=gi[0] if gi else None,at_green1=at(gi[0]) if gi else None,first_pass=first,after=tm([s for s in st if s['i']>(gi[0] if gi else 1e9)])/total,t=total,after_pass=tm([s for s in st if first and s['i']>first])/total)
    tab.append(row);print({k:(round(v,2) if isinstance(v,float) else v) for k,v in row.items()},'' if r['faithful'] else ('UNFAITHFUL',r.get('src_len'),r.get('notes')))
F=[t for t in tab if t['ok'] and t['green1'] is not None]
p=lambda v:v is not None and str(v) in('1','1.0')
print('\nfaithful with green',len(F),'| solved at first green',sum(p(t['at_green1']) for t in F),'| at end',sum(p(t['final']) for t in F),'| gained',[t['task'] for t in F if p(t['final']) and not p(t['at_green1'])],'| lost',[t['task'] for t in F if not p(t['final']) and p(t['at_green1'])])
print('replay vs recorded reward mismatch',[(t['task'],t['final'],t['replay_final']) for t in tab if t['ok'] and p(t['final'])!=p(t['replay_final'])])
print('time after first green %.0f%%'%(100*sum(t['after']*t['t'] for t in F)/sum(t['t'] for t in F)),'| time after first passing state %.0f%%'%(100*sum(t['after_pass']*t['t'] for t in F if t['first_pass'])/sum(t['t'] for t in F if t['first_pass'])))
