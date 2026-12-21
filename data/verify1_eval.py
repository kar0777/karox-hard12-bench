# python -I verify1_eval.py RUN_DIR : applies prereg/verify1.md
import sys,glob,json,os,re,math,collections,statistics as st,importlib.util
here=os.path.dirname(os.path.abspath(__file__));d=sys.argv[1];sys.argv=['x']
R={}
for f in glob.glob(d+'/verify1-*/result.jsonl'):R[os.path.basename(os.path.dirname(f))[8:]]=[json.loads(l) for l in open(f,encoding='utf8') if l.strip()]
void={};par=[];con=[];mem=[];cpu=[];warm=[];sav=[];spare=[];wall=[];counted=0
for t,r in sorted(R.items()):
  S=[x for x in r if x['mode']=='serial' and 'wall' in x];P=[x for x in r if x['mode']=='parallel' and 'wall' in x];W=[x for x in r if x['mode']=='warm' and 'cold' in x]
  if len(S)<2 or not P or not W or any(124 in x['rc'] for x in S+P):
    void[t]=next((x['void'] for x in r if 'void' in x),'mode missing or time limit');continue
  counted+=1;p=P[0];w=W[0];s0=[st.mean(x['sec'][i] for x in S) for i in range(3)]
  con.append(max(p['sec'])/max(s0));wall.append(p['wall']/st.mean(x['wall'] for x in S));mem.append(p['peak_mb']/max(1,st.mean(x['peak_mb'] for x in S)));cpu.append(p['cpu']/st.mean(x['cpu'] for x in S))
  sav.append(1-st.median(w['warm'])/st.median(w['cold']));spare.append(w['spare_mb'])
  if S[0]['bad'][:2]==S[1]['bad'][:2]:
    ok=p['bad'][:2]==S[0]['bad'][:2] and p['n'][:2]==S[0]['n'][:2];par.append(ok)
    if not ok:print('PARALLEL DIFFERS',t,'serial',S[0]['n'],[x and x[:3] for x in S[0]['bad'][:2]],'parallel',p['n'],[x and x[:3] for x in p['bad'][:2]])
  if w['cold_stable']:
    warm.append(w['same'])
    if not w['same']:print('WARM DIFFERS',t,w['diff'])
q=lambda x:'median %.2f [min %.2f, max %.2f]'%(st.median(x),min(x),max(x))
print('tasks',len(R),'counted',counted,'void',void)
print('parallel equal',sum(par),'/',len(par),'| warm equal',sum(warm),'/',len(warm))
print('contention',q(con),'\nparallel/serial wall',q(wall),'\npeak memory',q(mem),'\nCPU',q(cpu),'\nwarm saving share',q(sav),'\nspare MB',q(spare))
s,c=st.median(sav),st.median(con)
def load(n):
  sp=importlib.util.spec_from_file_location(n,os.path.join(here,n+'.py'));m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):P=load('phase_audit');SU=load('startup_audit')
m,segs,srcedit,low,DUR=P.m,P.segs,P.srcedit,SU.low,SU.DUR;out=[]
def one(cost,k,o,lo,share,slow,merge=False):
  dd=[float(z) for z in DUR.findall(o)][:k];rest=max(0,cost-sum(dd));mis=k-len(dd);dd+=[rest/mis]*mis if mis else [];f=cost/max(sum(dd),1e-9)
  dd=[max(.2,z*f-lo*share) for z in dd];return dd
for run,arm in SU.A:
  for rp in glob.glob(os.path.join(here,run)+'/*/jobs/*/*/result.json'):
    r=json.load(open(rp,encoding='utf8'))
    if r['agent_info']['name'].replace('-hard12','')!=arm:continue
    ad=os.path.dirname(rp)+'/agent';x=r['agent_execution'];a0,b0=m.T(x['started_at']),m.T(x['finished_at']);w=b0-a0;ev=sorted(m.kx(ad));pa={round(t,3):p for t,p in P.paths(ad,'kx')};lo=low.get(r['task_name'].split('/')[-1],0)
    ed=[i for i,(a,b,n,cc,o) in enumerate(ev) if srcedit(n.lower(),cc,pa.get(round(b,3),''))];k0=ed[-1] if ed else 0
    L=[];last=None
    for i,(a,b,n,cc,o) in enumerate(ev):
      if n=='bash' and segs(cc):L.append([b-a,len(segs(cc)),o,i>=k0]);last=L[-1] if 'background job' in o else None
      elif n=='job_output' and last:last[0]+=b-a;last[2]+=o
    def cmdcost(z,slow):
      dd=one(z[0],z[1],z[2],lo,s,slow);return min(z[0],max(max(dd)*(slow if z[1]>1 else 1),sum(dd)/z[1]))
    w12=w-sum(z[0]-cmdcost(z,c) for z in L)
    C=[z for z in L if z[3]];tc=sum(cmdcost(z,c) for z in C);cl=w12-(ev[k0][0]-a0 if ev else 0);steps=len(ev)-k0;per=max(0,cl-tc)/max(1,steps+1)
    runs=[y for z in C for y in one(z[0],z[1],z[2],lo,s,c)];full=w12-tc-per*(steps+1-min(steps+1,4))+min(tc,max(runs or [0])*c)
    out.append((w,max(5,w12),max(5,full)))
g=lambda f:math.exp(st.mean(math.log(f(z)/z[0]) for z in out))
H=g(lambda z:(z[1]+z[2])/2);print(f'simulation n={len(out)} with saving {s:.2f}, contention {c:.2f}: parts 1+2 x{g(lambda z:z[1]):.3f} | package, half effect of part 3 x{H:.3f} | full x{g(lambda z:z[2]):.3f}')
A=counted>=15;B=sum(par)>=.9*len(par) and sum(warm)>=.9*len(warm);D=st.median(mem)<=1.5
print('(a)',A,'(b)',B,'(c)',H<=.85,'(d)',D,'=>','GO' if A and B and H<=.85 and D else 'NO-GO')
