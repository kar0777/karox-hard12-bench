# $0: where the time goes per phase: start -> first source edit -> last source edit -> end. Shipped prompt vs Claude Code.
import sys,glob,json,os,re,math,collections,statistics as st,importlib.util
here=os.path.dirname(os.path.abspath(__file__));argv=sys.argv;sys.argv=['x']
sp=importlib.util.spec_from_file_location('tta',os.path.join(here,'test_time_audit.py'));m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);sys.argv=argv
s_=open(os.path.join(here,'broad_repeat_audit.py'),encoding='utf8').read();ns={'m':m,'re':re};exec(s_[s_.index('def segs'):s_.index('def paths')],ns);segs,srcedit=ns['segs'],ns['srcedit']
def paths(ad,h):
  """tool call end time -> edited path, for edit tools"""
  o={}
  if h=='cc':
    for f in glob.glob(ad+'/claude-home/projects/**/*.jsonl',recursive=True):
      p={}
      for l in open(f,encoding='utf8',errors='replace'):
        try:e=json.loads(l)
        except ValueError:continue
        c=(e.get('message')or{}).get('content')
        if isinstance(c,list) and e.get('timestamp'):
          for x in c:
            if x.get('type')=='tool_use':p[x['id']]=(x.get('input')or{}).get('file_path','')
            if x.get('type')=='tool_result' and x.get('tool_use_id') in p:o[m.T(e['timestamp']),p[x['tool_use_id']]]=p[x['tool_use_id']]
  else:
    c={}
    for l in open(ad+'/karox6.jsonl',encoding='utf8',errors='replace'):
      try:e=json.loads(l)
      except ValueError:continue
      if e.get('type')=='assistant_message':
        for t in e.get('tool_calls')or[]:
          try:c[t['id']]=json.loads(t['arguments']).get('path') or json.loads(t['arguments']).get('file_path') or ''
          except Exception:pass
      if e.get('type')=='tool_finished':o[e['ts'],c.get(e['call_id'],'')]=c.get(e['call_id'],'')
  return o
MISS=collections.Counter()
def load(run,arm):
  out={}
  for rp in glob.glob(run+'/*/jobs/*/*/result.json'):
    r=json.load(open(rp,encoding='utf8'));nm=r['agent_info']['name'].replace('-hard12','')
    if nm!=arm:continue
    h='cc' if 'claude' in nm else 'kx';ad=os.path.dirname(rp)+'/agent';x=r['agent_execution'];a0,b0=m.T(x['started_at']),m.T(x['finished_at'])
    ev=sorted(m.cc(ad) if h=='cc' else m.kx(ad));pa=collections.defaultdict(str)
    for (t,p) in paths(ad,h):pa[round(t,3)]=pa[round(t,3)] or p
    ed=[(a,b) for a,b,n,cmd,o in ev if srcedit(n.lower(),cmd,pa[round(b,3)])]
    
    if not ed:MISS[run,arm]+=1;continue
    f,l=ed[0][0],ed[-1][0];d=collections.Counter(wall=b0-a0,A=f-a0,B=l-f,C=b0-l,edits=len(ed));
    for a,b,n,cmd,o in ev:
      ph='A' if a<f else('B' if a<l else 'C');d['n'+ph]+=1;g=segs(cmd) if n.lower()=='bash' else []
      if g:d['t'+ph]+=b-a;d['tn'+ph]+=1;d['runs'+ph]+=len(g)
      d['gap']+=0
    d['reward']=float(((r.get('verifier_result')or{}).get('rewards')or{}).get('reward',0));out[r['task_name'].split('/')[-1]]=d
  return out
if __name__=='__main__':
  K={};C={}
  for run,arm in(('rt1_run','karox6b'),('rt1r_run','karox6b'),('tc1h_run','karox6')):K.update(load(run,arm))
  for run in('duel89h_run','duel1012h_run','duel13h_run'):C.update(load(run,'claude-code'))
  D=load('duel89h_run','karox6');O={**load('rt1_run','karox6'),**load('rt1r_run','karox6')}
  print('no source edit found',dict(MISS))
  for name,A,B in(('dev8 / CC same run',D,C),('dev8 / CC all',K,C),('dev8 / old prompt',K,O)):
    ks=[k for k in A if k in B];print('\n##',name,len(ks))
    for sub,sel in(('all',ks),('both walls <=180',[k for k in ks if (A[k]['wall']*B[k]['wall'])**.5<=180]),('geo wall >180',[k for k in ks if (A[k]['wall']*B[k]['wall'])**.5>180])):
      g=lambda f:math.exp(st.mean(math.log(max(1,f(A[k]))/max(1,f(B[k]))) for k in sel));md=lambda f:'%.0f/%.0f'%(st.median(f(A[k]) for k in sel),st.median(f(B[k]) for k in sel));mn=lambda f:'%.1f/%.1f'%(st.mean(f(A[k]) for k in sel),st.mean(f(B[k]) for k in sel))
      print(sub,len(sel),'geo %.2f'%g(lambda d:d['wall']),'| median s: wall',md(lambda d:d['wall']),*[f"| {p} s {md(lambda d:d[p])} tests-s {md(lambda d:d['t'+p])} steps {mn(lambda d:d['n'+p])} testruns {mn(lambda d:d['runs'+p])}" for p in 'ABC'],'| geo w/o C %.2f'%g(lambda d:d['wall']-d['C']),'src edits',mn(lambda d:d['edits']))
