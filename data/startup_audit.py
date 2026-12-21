# $0 ceiling: what if every pytest run skipped its start-up (interpreter + pytest + library imports)? No model compliance needed.
# Start-up of a task is bounded by its CHEAPEST run seen in any arm of any run (an upper bound: that run also ran tests).
import sys,glob,json,os,re,math,collections,statistics as st,importlib.util
here=os.path.dirname(os.path.abspath(__file__));sys.argv=['x']
sp=importlib.util.spec_from_file_location('pa',os.path.join(here,'phase_audit.py'));P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P);m,segs=P.m,P.segs
NPASS=re.compile(r'(\d+) (?:passed|failed)');low={};tr=[]
A=[('duel89h_run','karox6'),('rt1_run','karox6b'),('rt1r_run','karox6b'),('tc1h_run','karox6')]
for run in('duel1012h_run','duel13h_run','duel89h_run','rt1_run','rt1r_run','tc1h_run'):
  for rp in glob.glob(run+'/*/jobs/*/*/result.json'):
    r=json.load(open(rp,encoding='utf8'));nm=r['agent_info']['name'].replace('-hard12','')
    if nm=='claude-code':continue
    t=r['task_name'].split('/')[-1];x=r['agent_execution'];w=m.T(x['finished_at'])-m.T(x['started_at']);cs=[];last=None
    for a,b,n,c,o in sorted(m.kx(os.path.dirname(rp)+'/agent')):
      if n=='bash' and segs(c):cs.append([b-a,len(segs(c))]);last=cs[-1] if 'background job' in o else None
      elif n=='job_output' and last:last[0]+=b-a
      if n=='bash' and len(segs(c))==1 and NPASS.search(o) and not re.search(r'error',o[-300:],re.I):low[t]=min(low.get(t,1e9),b-a)
    if (run,nm) in A:tr.append((t,w,cs))
tr=[z for z in tr if z[0] in low]
print('trials',len(tr),'tasks',len({z[0] for z in tr}),'cheapest run per task: median %.1fs p75 %.1fs p90 %.1fs'%tuple(st.quantiles([low[t] for t in {z[0] for z in tr}],n=20)[i] for i in(9,14,17)))
rn=[min(s/q,1e9) for _,_,cs in tr for s,q in cs for _ in range(q)];print('test runs',len(rn),'per trial %.1f'%(len(rn)/len(tr)),'median run %.1fs'%st.median(rn))
for share in(1,.7,.5):
  sv=lambda z:sum(q*min(s/q,low[z[0]]*share) for s,q in z[2])
  print(f"start-up share of the cheapest run {share}: geo wall x{math.exp(st.mean(math.log(max(5,z[1]-sv(z))/z[1]) for z in tr)):.3f} hours x{1-sum(map(sv,tr))/sum(z[1] for z in tr):.3f}")

# both compliance-free levers together: warm start + side-by-side runs inside one command
DUR=re.compile(r'\bin (\d+(?:\.\d+)?)s\b');Q=[]
for run,arm in A:
  for rp in glob.glob(run+'/*/jobs/*/*/result.json'):
    r=json.load(open(rp,encoding='utf8'));t=r['task_name'].split('/')[-1]
    if r['agent_info']['name'].replace('-hard12','')!=arm:continue
    x=r['agent_execution'];w=m.T(x['finished_at'])-m.T(x['started_at']);L=[];last=None
    for a,b,n,c,o in sorted(m.kx(os.path.dirname(rp)+'/agent')):
      if n=='bash' and segs(c):L.append([b-a,len(segs(c)),o]);last=L[-1] if 'background job' in o else None
      elif n=='job_output' and last:last[0]+=b-a;last[2]+=o
    Q.append((w,low.get(t,0),L))
def new(w,lo,L,share,slow,par=True):
  sv=0
  for s,q,o in L:
    d=[float(z) for z in DUR.findall(o)][:q];rest=max(0,s-sum(d));mis=q-len(d);d+=[rest/mis]*mis if mis else []
    k=s/max(sum(d),1e-9);d=[max(.2,z*k-lo*share) for z in d]          # shell overhead spread over the runs
    sv+=max(0,s-(max(max(d)*(slow if q>1 else 1),sum(d)/q) if par else sum(d)))
  return max(5,w-sv)
for nm,sh,sl in(('ideal',1,1),('realistic: 70% of start-up, 1.3x contention',.7,1.3),('cautious: 50%, 1.5x',.5,1.5)):
  g=lambda par:math.exp(st.mean(math.log(new(w,lo,L,sh,sl,par)/w) for w,lo,L in Q));print(f'{nm}: warm only x{g(False):.3f}, warm + side by side x{g(True):.3f}')
