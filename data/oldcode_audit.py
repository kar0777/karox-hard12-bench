# $0: test runs on the ORIGINAL code: purpose, scope, cost, and the ceiling of re-running only what is needed there.
import sys,glob,json,os,re,math,collections,random,statistics as st,importlib.util
here=os.path.dirname(os.path.abspath(__file__));argv=sys.argv;sys.argv=['x']
sp=importlib.util.spec_from_file_location('tta',os.path.join(here,'test_time_audit.py'));m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);sys.argv=argv
s_=open(os.path.join(here,'broad_repeat_audit.py'),encoding='utf8').read();ns={'m':m,'re':re};exec(s_[s_.index('def segs'):s_.index('def paths')],ns);segs=ns['segs']
GO=re.compile(r'git stash(?! (?:pop|apply|list|drop|show))|git checkout (?:HEAD|-- )|git show HEAD:[^\n;&|]*>');BACK=re.compile(r'git stash (?:pop|apply)|cp /tmp/')
def split(cmd):
  """(runs on current code, runs on old code) as scope lists"""
  g=GO.search(cmd)
  if not g:return None
  rest=cmd[g.end():];b=BACK.search(rest);old=rest[:b.start()] if b else rest;return segs(cmd[:g.start()])+(segs(rest[b.end():]) if b else []),segs(old)
smp=[]
for spec in argv[1:]:
  run,_,arm=spec.partition(':')
  for rarm in ([arm] if arm else ['karox6','cc']):
    C=collections.Counter();rat=[];n=0
    for rp in glob.glob(run+'/*/jobs/*/*/result.json'):
      r=json.load(open(rp,encoding='utf8'));nm=r['agent_info']['name'].replace('-hard12','');h='cc' if 'claude' in nm else nm
      if h!=rarm:continue
      n+=1;ad=os.path.dirname(rp)+'/agent';x=r['agent_execution'];wall=m.T(x['finished_at'])-m.T(x['started_at']);sv=0;bg=False;any_=False
      for a,b,nn,cmd,o in sorted(m.cc(ad) if h=='cc' else m.kx(ad)):
        nn=nn.lower()
        if nn=='job_output' and bg:C['bgwait']+=b-a;continue
        if nn!='bash' or not segs(cmd):continue
        q=split(cmd)
        if not q or not q[1]:bg=False;continue
        cur,old=q;w=lambda l:sum(6 if z=='broad' else 1 for z in l);s=(b-a)*w(old)/(w(cur)+w(old));any_=True
        k='broad' if 'broad' in old else 'narrow';C['n_'+k]+=1;C['s_'+k]+=s;bg='background job' in o
        if s>=30:C['ge30_'+k]+=1
        sv+=max(0,s-10) if k=='broad' else 0
        if h!='cc':smp.append((k,round(s),run,cmd,o[-200:]))
      C['trials']+=any_;rat.append(math.log(max(1,wall-sv)/wall))
    print(f"{spec:16} {rarm:8} n={n} trials with old-code tests {C['trials']} | narrow {C['n_narrow']} runs {C['s_narrow']/3600:.2f}h | broad {C['n_broad']} runs {C['s_broad']/3600:.2f}h | bg wait {C['bgwait']/3600:.2f}h | geo wall if broad old-code runs cost 10 s: {math.exp(st.mean(rat)):.3f}")
random.seed(1);random.shuffle(smp)
for x in smp[:16]:print(x[0],x[1],x[2],'|',repr(x[3][:420]),'=>',repr(x[4]))
