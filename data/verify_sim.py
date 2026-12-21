# $0 simulation: phase C (after the last source edit) if KaroX ran the model's checks in parallel / in fewer steps.
import sys,glob,json,os,re,math,random,collections,statistics as st,importlib.util
here=os.path.dirname(os.path.abspath(__file__));argv=sys.argv;sys.argv=['x']
sp=importlib.util.spec_from_file_location('pa',os.path.join(here,'phase_audit.py'));P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P);m,segs,srcedit=P.m,P.segs,P.srcedit
DUR=re.compile(r'\bin (\d+(?:\.\d+)?)s\b')
def sim(run,arm):
  out={}
  for rp in glob.glob(run+'/*/jobs/*/*/result.json'):
    r=json.load(open(rp,encoding='utf8'))
    if r['agent_info']['name'].replace('-hard12','')!=arm:continue
    ad=os.path.dirname(rp)+'/agent';x=r['agent_execution'];a0,b0=m.T(x['started_at']),m.T(x['finished_at']);ev=sorted(m.kx(ad));pa={round(t,3):p for t,p in P.paths(ad,'kx')}
    ed=[i for i,(a,b,n,c,o) in enumerate(ev) if srcedit(n.lower(),c,pa.get(round(b,3),''))];k=ed[-1] if ed else -1
    C=ev[k:] if k>=0 else ev;steps=len(C);cmds=[];runs=[]
    for a,b,n,c,o in C:
      if n=='bash' and segs(c):
        q=len(segs(c));d=[float(z) for z in DUR.findall(o)][:q];s=b-a;rest=max(0,s-sum(d));mis=q-len(d);d+=[rest/mis]*mis if mis else [];cmds.append([s,'background job' in o]);runs+=d
      elif n=='job_output' and cmds and cmds[-1][1]:cmds[-1][0]+=b-a;runs.append(cmds[-1][0])
    w=b0-a0;T=sum(c[0] for c in cmds);par_cmd=max([c[0] for c in cmds] or [0]);par_run=max(runs or [0]);cl=b0-ev[k][0] if k>=0 else w;oth=max(0,cl-T);per=oth/max(1,steps+1)
    keep=min(steps+1,4)
    out[r['task_name'].split('/')[-1]]=(w,dict(parallel_runs_same_steps=w-T+min(T,par_run*1.0),fewer_steps_only=w-per*(steps+1-keep),both=w-T-per*(steps+1-keep)+min(T,par_run),both_contended=w-T-per*(steps+1-keep)+min(T,par_run*1.5),no_tests_at_all=w-T))
  return out
S={};
for a in(('duel89h_run','karox6'),('rt1_run','karox6b'),('rt1r_run','karox6b'),('tc1h_run','karox6')):S.update({(a[0],k):v for k,v in sim(*a).items()})
print('trials',len(S))
for k in next(iter(S.values()))[1]:
  g=lambda f:math.exp(st.mean(math.log(max(5,f(v))/v[0]) for v in S.values()))
  print(f"{k:26} geo wall x{g(lambda v:v[1][k]):.3f} | at half effect x{g(lambda v:(v[0]+v[1][k])/2):.3f} | hours {sum(v[1][k] for v in S.values())/sum(v[0] for v in S.values()):.2f}")

# --- no model compliance needed: only the test runs INSIDE one command run side by side (whole trial, not just phase C)
def within(run,arm,fac=1.0):
  out=[]
  for rp in glob.glob(run+'/*/jobs/*/*/result.json'):
    r=json.load(open(rp,encoding='utf8'))
    if r['agent_info']['name'].replace('-hard12','')!=arm:continue
    x=r['agent_execution'];w=m.T(x['finished_at'])-m.T(x['started_at']);sv=0;multi=0;last=None;T=0
    L=[]
    for a,b,n,c,o in sorted(m.kx(os.path.dirname(rp)+'/agent')):
      if n=='bash' and segs(c):L.append([b-a,len(segs(c)),o,c]);last=L[-1] if 'background job' in o else None
      elif n=='job_output' and last:last[0]+=b-a;last[2]+=o
    for s,q,o,c in L:
      T+=s
      if q<2:continue
      multi+=1;d=[float(z) for z in DUR.findall(o)][:q];rest=max(0,s-sum(d));mis=q-len(d);d+=[rest/mis]*mis if mis else []
      sv+=max(0,s-max(max(d)*fac,s/q))      # never better than an even split
    out.append((w,sv,multi,T))
  return out
R=[z for a in(('duel89h_run','karox6'),('rt1_run','karox6b'),('rt1r_run','karox6b'),('tc1h_run','karox6')) for z in within(*a)]
R2=[z for a in(('duel89h_run','karox6'),('rt1_run','karox6b'),('rt1r_run','karox6b'),('tc1h_run','karox6')) for z in within(*a,1.3)]
for n,q in(('ideal',R),('runs 1.3x slower side by side',R2)):print(f"within one command, {n}: trials with a multi-run command {sum(z[2]>0 for z in q)}/{len(q)}, commands {sum(z[2] for z in q)}, geo wall x{math.exp(st.mean(math.log(max(5,w-s)/w) for w,s,_,_ in q)):.3f}, hours x{1-sum(z[1] for z in q)/sum(z[0] for z in q):.3f}")
