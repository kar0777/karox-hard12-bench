# $0: wall = foreground tools + model requests (gateway audit) + idle. Claude Code waits for background tests OUTSIDE
# tools (Monitor / ScheduleWakeup end the turn), so that wait shows up as idle, not as tool time.
import sys,glob,json,os,collections,math,statistics as st
import importlib.util
argv=sys.argv;sys.argv=['x'];sp=importlib.util.spec_from_file_location('tta',os.path.join(os.path.dirname(os.path.abspath(__file__)),'test_time_audit.py'));m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);sys.argv=argv
def clip(iv,a,b):return [(max(x,a),min(y,b)) for x,y in iv if y>a and x<b]
import re
for run in sys.argv[1:]:
  M=collections.defaultdict(list)
  for f in glob.glob(run+'/*/audit-*.jsonl'):
    for l in open(f,encoding='utf8',errors='replace'):
      try:e=json.loads(l)
      except ValueError:continue
      if e.get('start_epoch') and e.get('task_id'):M[os.path.basename(os.path.dirname(f)),e['task_id'].split('/')[-1],e['harness']].append((e['start_epoch'],e['start_epoch']+(e.get('latency_s') or 0)))
  per=collections.defaultdict(dict);miss=0
  for rp in glob.glob(run+'/*/jobs/*/*/result.json'):
    r=json.load(open(rp,encoding='utf8'));ad=os.path.dirname(rp)+'/agent';nm=r['agent_info']['name'];h=nm.replace('-hard12','');c='claude' in h
    t=r['task_name'].split('/')[-1];x=r['agent_execution'];a,b=m.T(x['started_at']),m.T(x['finished_at'])
    root=rp.replace('\\','/').split('/')[1]
    mk=[k for k in M if k[0]==root and k[1]==t and (k[2]==h or (c and 'claude' in k[2]))]
    mi=clip([i for k in mk for i in M[k]],a,b);miss+=not mi
    ev=m.cc(ad) if c else m.kx(ad)
    te=[];wa=[];ot=[]
    for p,q,n,cmd,o in ev:
      n=n.lower()
      if n=='bash' and m.RUN.search(cmd):te.append((p,q))
      elif n in('job_output','taskoutput','bashoutput') or (n=='bash' and re.search(r'\bsleep\s+\d|until ',cmd)):wa.append((p,q))
      else:ot.append((p,q))
    te,wa,ot=(clip(i,a,b) for i in(te,wa,ot));u=m.union
    d=dict(wall=b-a,test=u(te));d['wait']=u(te+wa)-u(te);d['other']=u(te+wa+ot)-u(te+wa);d['model']=u(te+wa+ot+mi)-u(te+wa+ot);d['idle']=b-a-u(te+wa+ot+mi)
    d['testwait']=d['test']+d['wait']+d['idle'];per[t][h]=d
  ok=[(t,v) for t,v in per.items() if len(v)==2];hs=sorted(ok[0][1]);print('\n==',run,'pairs',len(ok),'trials without model audit',miss)
  for h in hs:print(f'{h:12}',' '.join(f"{k} {sum(v[h][k] for _,v in ok)/3600:.2f}h" for k in d),'| median testwait %.0fs, idle %.0fs, model %.0fs'%tuple(st.median(v[h][k] for _,v in ok) for k in('testwait','idle','model')))
  if 'claude-code' in hs:
    k=[h for h in hs if h!='claude-code'][0];g=lambda f:math.exp(st.mean(math.log(max(1,f(v[k]))/max(1,f(v['claude-code']))) for _,v in ok))
    print('geo wall %.2f | minus test+wait %.2f'%(g(lambda d:d['wall']),g(lambda d:d['wall']-d['testwait'])))
    x=sorted(((v[k]['testwait']-v['claude-code']['testwait'],v[k]['wall']-v['claude-code']['wall'],t) for t,v in ok),reverse=True)
    print('excess %.2fh; top8'%(sum(i[0] for i in x)/3600),[(round(i),round(j),t[4:]) for i,j,t in x[:8]],'| sum of top5 %.2fh'%(sum(i[0] for i in x[:5])/3600))
    for lo,hi in((0,180),(180,480),(480,1e9)):
      s=[v for _,v in ok if lo<=v['claude-code']['wall']<hi]
      if s:print(f'  CC {lo}-{hi:.0f}s n={len(s)} geo {math.exp(st.mean(math.log(v[k]["wall"]/v["claude-code"]["wall"]) for v in s)):.2f} testwait h {sum(v[k]["testwait"] for v in s)/3600:.2f} vs {sum(v["claude-code"]["testwait"] for v in s)/3600:.2f}')
