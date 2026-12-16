"""What precedes KaroX's huge-reasoning steps (codex12 run): previous step's tools, output size, test failures, input size."""
import json,glob,collections,statistics as S
import eff_common as E
from firstgreen_def import green
rows=[]
for p in glob.glob(E.H+'/codex12_run/trial-*-karox6/jobs/*/*/agent/karox6.jsonl'):
    steps=[];cur=None;byid={}
    for l in open(p,encoding='utf8'):
        try:e=json.loads(l)
        except ValueError: continue
        y=e.get('type')
        if y=='usage': cur=dict(i=e['step'],r=e['usage'].get('reasoning_tokens') or 0,inp=e['usage']['input_tokens'],calls=[],text='');steps.append(cur)
        elif y=='assistant_message' and cur: cur['text']=e.get('text') or ''
        elif y=='tool_started': byid[e['call_id']]=e.get('arguments') or ''
        elif y=='tool_finished' and cur:
            a=byid.get(e['call_id'],'');o=e.get('output') or ''
            cur['calls'].append(dict(name=e['name'],kind=E.kind(e['name'],a),n=len(o),err=e.get('is_error'),out=o))
    for k in range(1,len(steps)):
        prev=steps[k-1];s=steps[k]
        kinds=[c['kind'] for c in prev['calls']]
        failtest=any(c['kind']=='test' and not green(c) for c in prev['calls'])
        rows.append(dict(r=s['r'],inp=s['inp'],ncalls=len(prev['calls']),outchars=sum(c['n'] for c in prev['calls']),kinds=kinds,failtest=failtest,
            err=any(c['err'] for c in prev['calls']),pos=k/len(steps),edit=any(x.startswith('edit') for x in kinds)))
def summ(name,R):
    print(f"{name:10s} n={len(R):4d} reason mean {S.mean(r['r'] for r in R):6.0f} | prev calls {S.mean(r['ncalls'] for r in R):.1f} | prev out chars med {S.median(r['outchars'] for r in R):6.0f} | failtest {sum(r['failtest'] for r in R)/len(R):.2f} | tool err {sum(r['err'] for r in R)/len(R):.2f} | prev edit {sum(r['edit'] for r in R)/len(R):.2f} | inp {S.mean(r['inp'] for r in R)/1e3:.0f}k | pos {S.mean(r['pos'] for r in R):.2f}")
    c=collections.Counter(k for r in R for k in set(r['kinds']));print('            prev kinds share:',{k:round(v/len(R),2) for k,v in c.most_common(7)})
summ('huge>=5k',[r for r in rows if r['r']>=5000]);summ('mid 1-5k',[r for r in rows if 1000<=r['r']<5000]);summ('small<1k',[r for r in rows if r['r']<1000])
# reasoning by preceding situation
for lab,f in [('after failing test',lambda r:r['failtest']),('after tool error',lambda r:r['err']),('after edit only',lambda r:r['edit'] and not r['failtest']),('after look only',lambda r:set(r['kinds'])<= {'look'})]:
    R=[r for r in rows if f(r)];print(f"{lab:20s} n={len(R):4d} mean reasoning {S.mean(r['r'] for r in R):5.0f}  share of all reasoning {sum(r['r'] for r in R)/sum(r['r'] for r in rows):.2f}")
