# $0: wall decomposition per CLI and run: tests (incl. waits on background test jobs), other tools, model/rest.
# Runs are kept apart: duel1012h = dev6, duel89h = dev8. Outcome is read from test output, not the (piped) exit code.
import json,glob,sys,re,os,collections,statistics as st,math,datetime as D
def T(s):return D.datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
RUN=re.compile(r'(?:^|[;&|\n(]|\btimeout\s+(?:-\S+\s+)*\S+|\buv run|\bpoetry run|\bhatch run|-m)\s*(?:\w+=\S+\s+)*(?:\S*/)?(?:pytest|py\.test|tox|nox|unittest)\b',re.M)
def text(c):
  if isinstance(c,list):return '\n'.join(x.get('text','') for x in c if isinstance(x,dict))
  return c if isinstance(c,str) else ''
def outcome(o):
  if re.search(r'\b\d+ (failed|errors?)\b|FAILED|^ERROR',o,re.M):return 'red'
  if re.search(r'\b\d+ passed\b|^OK\b',o,re.M):return 'green'
  return 'unknown'
def kx(ad):
  calls={};out=[]
  for l in open(ad+'/karox6.jsonl',encoding='utf8',errors='replace'):
    try:e=json.loads(l)
    except ValueError:continue
    if e.get('type')=='assistant_message':
      for c in e.get('tool_calls') or []:
        try:a=json.loads(c['arguments'])
        except Exception:a={}
        calls[c['id']]=a if isinstance(a,dict) else {}
    elif e.get('type')=='tool_finished':
      s=(e.get('duration_ms') or 0)/1000
      out.append((e['ts']-s,e['ts'],e['name'],calls.get(e['call_id'],{}).get('command','') or '',str(e.get('output') or '')))
  return out
def cc(ad):
  out=[];seen=set()
  for f in glob.glob(ad+'/claude-home/projects/**/*.jsonl',recursive=True):
    pend={}
    for l in open(f,encoding='utf8',errors='replace'):
      try:e=json.loads(l)
      except ValueError:continue
      m=e.get('message') or {};ts=e.get('timestamp')
      if not ts or not isinstance(m.get('content'),list):continue
      for c in m['content']:
        if c.get('type')=='tool_use':pend[c['id']]=(T(ts),c['name'],(c.get('input') or {}).get('command','') or '')
        elif c.get('type')=='tool_result' and c.get('tool_use_id') in pend and c['tool_use_id'] not in seen:
          seen.add(c['tool_use_id']);a,n,cmd=pend[c['tool_use_id']];out.append((a,T(ts),n,cmd,text(c.get('content'))))
  return out
def union(iv):
  t=0;end=-1e18
  for a,b in sorted(iv):
    t+=max(0,b-max(a,end));end=max(end,b)
  return t
for run in sys.argv[1:]:
  per=collections.defaultdict(dict);tools=collections.Counter()
  for rp in glob.glob(run+'/*/jobs/*/*/result.json'):
    r=json.load(open(rp,encoding='utf8'));ad=os.path.dirname(rp)+'/agent';nm=(r.get('agent_info') or {}).get('name','')
    h='cc' if 'claude' in nm else nm.split('-')[0]
    ev=sorted(cc(ad) if h=='cc' else kx(ad));x=r['agent_execution'];d=collections.Counter(wall=T(x['finished_at'])-T(x['started_at']))
    ti=[];oi=[];bg=False
    for a,b,n,cmd,o in ev:
      if h=='cc':tools[n]+=1
      n=n.lower();test=n=='bash' and bool(RUN.search(cmd))
      wait=n in('job_output','taskoutput','bashoutput','monitor') or (n=='bash' and re.search(r'\bsleep\s+\d|until |tail -f',cmd) is not None)
      if test:
        ti.append((a,b));d['n']+=1;d['stash_n']+='git stash' in cmd or 0;d['stash_s']+=(b-a) if 'git stash' in cmd else 0
        d[outcome(o)]+=1
        if re.search('background',o[-600:]+o[:300]):bg=True
      elif wait and bg:ti.append((a,b));d['wait_s']+=b-a
      else:oi.append((a,b))
    d['test']=union(ti);d['tools']=union(ti+oi);d['other']=d['tools']-d['test'];d['rest']=d['wall']-d['tools'];d['events']=len(ev)
    per[r['task_name']][h]=d
  hs=sorted({h for v in per.values() for h in v});ok=[v for v in per.values() if len(v)==2]
  print('\n==',run,'pairs',len(ok),'cc tools',dict(tools))
  for h in hs:
    s=collections.Counter()
    for v in ok:s.update(v[h])
    print(f"{h:8} wall {s['wall']/3600:.2f}h = test {s['test']/3600:.2f} (bg wait {s['wait_s']/3600:.2f}) + other tools {s['other']/3600:.2f} + model/rest {s['rest']/3600:.2f} | median wall {st.median(v[h]['wall'] for v in ok):.0f}s test {st.median(v[h]['test'] for v in ok):.0f}s rest {st.median(v[h]['rest'] for v in ok):.0f}s | test cmds {s['n']} stash {s['stash_n']} {s['stash_s']/3600:.2f}h | green {s['green']} red {s['red']} unk {s['unknown']} | empty {sum(v[h]['events']==0 for v in ok)}")
  if 'cc' in hs:
    k=[h for h in hs if h!='cc'][0]
    g=lambda f:math.exp(st.mean(math.log(max(1,f(v[k]))/max(1,f(v['cc']))) for v in ok))
    print('geo wall %.2f | without tests %.2f | rest %.2f'%(g(lambda d:d['wall']),g(lambda d:d['wall']-d['test']),g(lambda d:d['rest'])))
    dif=sorted(((v[k]['test']-v['cc']['test'],t) for t,v in per.items() if len(v)==2),reverse=True)
    print('test excess total %.2fh; top5 share %.2fh:'%(sum(x for x,_ in dif)/3600,sum(x for x,_ in dif[:5])/3600),[(round(x),t.split('/')[-1]) for x,t in dif[:5]],'bottom',[(round(x),t.split('/')[-1]) for x,t in dif[-5:]])
