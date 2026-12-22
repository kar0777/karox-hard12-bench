# python -I verify2_eval.py RUN_DIR : applies prereg/verify2.md
import sys,glob,json,os,re,statistics as st,importlib.util
here=os.path.dirname(os.path.abspath(__file__));d=sys.argv[1];sys.argv=['x'];os.chdir(here)
sp=importlib.util.spec_from_file_location('mem_audit','mem_audit.py');M=importlib.util.module_from_spec(sp);sp.loader.exec_module(M)
K={};C={};NEW=lambda f:'verify4-' in f or 'verify5-' in f or 'verify6-' in f or 'verify7-' in f
same=lambda t,s:t==s or t is not None and s is not None and len(t)==len(s) and all(sum(i==j or i.endswith('.'+j) for i in t)==1 for j in s)  # JUnit names start at pytest's rootdir
flat=lambda b:None if b is None else sorted(re.sub(r'\.py(?=::|$)','',i).replace('::','.').replace('/','.').strip('.') for i in b)  # dev13 names tests by path
for r in('duel1012h_run','duel13h_run','duel89h_run'):K.update(M.load(r,'karox6'));C.update(M.load(r,'claude-code'))
eq=[];ratio=[];wr=[];flips=[];clean=[];void={};cpu=[];tog=[];n=0
for f in sorted(glob.glob(d+'/verify[2-7]-*/result.jsonl')):
  t=os.path.basename(os.path.dirname(f))[8:];R=[json.loads(l) for l in open(f,encoding='utf8') if l.strip()]
  S=[x for x in R if x['mode']=='serial' and 'wall' in x];T=[x for x in R if x['mode']=='tool' and 'wall' in x]
  if len(S)<2 or len(T)<2 or any(124 in x['rc'] for x in S) or any(z['code'] is None and not z['stopped'] for x in T for z in x['runs']):
    void[t]=next((x['void'] for x in R if 'void' in x),f'serial {len(S)} tool {len(T)} or time limit');continue
  n+=1;clean+= [x['tree_clean'] for x in T];s=[st.mean(x['sec'][i] for x in S) for i in range(3)]
  tw=st.median(x['wall'] for x in T);ratio.append(tw/max(s));wr.append(tw/st.mean(x['wall'] for x in S));cpu.append(st.median(x['cpu'] for x in T)/st.mean(x['cpu'] for x in S))
  tog.append(any(z['together'] and not z['stopped'] for z in T[0]['runs']))
  if t in K and t in C:
    add=max(0,max(x['peak_mb'] for x in T)-min(x['peak_mb'] for x in S))
    if K[t][0]<=C[t][0]<K[t][0]+add:flips.append((t,round(K[t][0]),add,round(C[t][0])))
  if S[0]['bad']==S[1]['bad']:
    sb=[None if b is None else sorted(b) for b in S[0]['bad']]
    def view(x):
      if NEW(f):  # all tests on the change share one run
        now=[z for z in x['runs'] if z['where']=='now'][0]['bad'];return [sb[0],flat(x.get('old_bad')),flat(now)]
      r=x['runs'];a=r[0]['bad'];old=[z for z in r if z['where']=='old' and not z['stopped']];now=[z for z in r[1:] if z['where']=='now']
      return [a,x.get('old_bad',old[0]['bad'] if old else None),now[0]['bad'] if now else None]
    # a failing first run ends the tool's check: only that part is comparable
    ok=all((v:=view(x))[0]==sb[0] and (bool(sb[0]) or (v[1]==sb[1] and v[2]==sb[2])) for x in T) if not NEW(f) else all(same(p,q_) for x in T for p,q_ in zip(view(x)[1:],[flat(sb[1]),flat(set(sb[0])|set(sb[2]))]));eq.append(ok)
    if not ok:print('DIFFERS',t,'serial',[b and (len(b),b[:2]) for b in sb],'tool',[[b if b is None else (len(b),b[:2]) for b in view(x)] for x in T])
q=lambda x:'median %.2f [%.2f, %.2f]'%(st.median(x),min(x),max(x))
print('counted',n,'void',void);print('equal',sum(eq),'/',len(eq),'| tree clean',sum(clean),'/',len(clean),'| side by side in',sum(tog));print('tool wall / longest serial run',q(ratio),'\ntool wall / serial wall',q(wr),'\nCPU',q(cpu),'\nmemory flips above CC',flips)
s=open('verify1_eval.py',encoding='utf8').read()
s=s[s.index('def load(n):'):s.index("H=g(")].replace("w12=w-sum(z[0]-cmdcost(z,c) for z in L)","w12=w").replace("tc=sum(cmdcost(z,c) for z in C)","tc=sum(z[0] for z in C)")
g_={'s':0,'c':st.median(ratio),'os':os,'here':here,'sys':sys,'json':json,'glob':glob,'re':re,'st':st,'importlib':importlib,'math':__import__('math')}
exec(s,g_);full=g_['g'](lambda z:z[2]);need=(1-.85)/(1-full)
print(f"simulation n={len(g_['out'])}: geo wall at full use x{full:.3f}; use rate needed for 0.85: {need:.2f}")
A=[n>=15,sum(eq)>=.9*len(eq),all(clean),len(flips)<=1,full<=.75];print(dict(zip('abcde',A)),'GO' if all(A) else 'NO-GO')
