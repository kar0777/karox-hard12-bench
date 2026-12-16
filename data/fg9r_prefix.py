"""fag9r prefix_grade, both arms: lost passing states, source edits after first green own tests, B stopping on a failing state."""
import glob,json,os,collections
import eff_common as E
from firstgreen_def import green
arm_of={};dir_of={}
for f in glob.glob(E.H+'/fag9r_run/trial-*/jobs/*/*/result.json'):
    j=json.load(open(f,encoding='utf8'));d=os.path.dirname(f);n=os.path.basename(d)
    arm_of[n]=j['agent_info']['name'].replace('-hard12','');dir_of[n]=d
def steps(d):
    K={}
    # reuse eff_common's parser on a single trial dir
    import types
    return E_steps(d)
def E_steps(d):
    steps=[];cur=None;byid={}
    for l in open(d+'/agent/karox6.jsonl',encoding='utf8'):
        try:e=json.loads(l)
        except ValueError: continue
        y=e.get('type')
        if y=='usage': cur=dict(i=e['step'],calls=[]);steps.append(cur)
        elif y=='tool_started': byid[e['call_id']]=e.get('arguments') or ''
        elif y=='tool_finished' and cur:
            a=byid.get(e['call_id'],'');cur['calls'].append(dict(kind=E.kind(e['name'],a),out=e.get('output') or ''))
    return steps
rows=[json.loads(l) for f in glob.glob(E.H+'/fg9r/**/prefix.jsonl',recursive=True) for l in open(f,encoding='utf8')]
VOID={'h12-pyjanitor-devs-pyjanitor-1661','h12-kubeflow-pipelines-13780'}
for arm in('karox6','karox6b'):
    R=[r for r in rows if arm_of.get(r['trial'])==arm];c=collections.Counter();lost=[];stopbad=[];helped=[]
    c['rows']=len(R);c['faithful']=sum(bool(r['faithful']) for r in R)
    for r in R:
        if not r['faithful'] or not r['states']: continue
        rw=[r['rewards'].get(h)=='1' for _,h in r['states']]
        if any(rw) and not rw[-1]: lost.append(r['task'])
        if any(a and not b for a,b in zip(rw,rw[1:])): c['temp 1->0 drop']+=1
        st=E_steps(dir_of[r['trial']]);S=r['states']
        g=next((s['i'] for s in st if s['i']>=S[0][0] and any(green(q) for q in s['calls'])),None)
        if g is None: c['never green']+=1;continue
        c['green']+=1
        pre=[r['rewards'].get(h) for s,h in S if s<=g][-1:]
        if any(s>g for s,_ in S):
            c['src edited after green']+=1
            if pre and pre[0]=='0' and rw[-1]: helped.append(r['task'])
        if arm=='karox6b' and not rw[-1]: stopbad.append(r['task'])
    print(arm,dict(c));print('  passing state lost for good:',lost);print('  fail->pass after green:',helped)
    if arm=='karox6b': print('  B ended on failing state (green own tests seen):',len(stopbad),stopbad)
