import json,glob,sys,re,collections,os,datetime as D
def t(s):return D.datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
TEST=re.compile(r'pytest|unittest|tox\b|nox\b|make test')
rows={}
def cat(nm,cmd):
    if nm in('job_output','BashOutput','TaskOutput') or (nm in('bash','Bash') and re.search(r'^\s*sleep\s+\d',cmd)):return 'wait'
    if nm in('bash','Bash') and TEST.search(cmd):return 'test'
    if nm in('bash','Bash'):return 'bash'
    return 'fs'
for run in sys.argv[1:]:
  for rp in glob.glob(run+'/*/jobs/*/*/result.json'):
    r=json.load(open(rp,encoding='utf8'));nm0=(r.get('agent_info') or {}).get('name','');h='cc' if 'claude' in nm0 else 'kx'
    ae=r.get('agent_execution') or {}
    if not ae.get('finished_at'):continue
    task=r['task_name'];rew=((r.get('verifier_result') or {}).get('rewards') or {}).get('reward')
    row=collections.Counter(exec=t(ae['finished_at'])-t(ae['started_at']));row['solved']=1 if rew==1 else 0
    ad=os.path.dirname(rp)+'/agent'
    if h=='kx':
      for p in glob.glob(ad+'/karox6.jsonl'):
        calls={}
        for l in open(p,encoding='utf8',errors='replace'):
          try:e=json.loads(l)
          except ValueError:continue
          if e.get('type')=='assistant_message':
            row['turns']+=1
            for tc in e.get('tool_calls') or []:
              try:a=json.loads(tc['arguments'])
              except Exception:a={}
              calls[tc['id']]=(tc['name'],a.get('command','') if isinstance(a,dict) else '')
          if e.get('type')=='tool_finished':
            nm,cmd=calls.get(e.get('call_id'),('',''));s=(e.get('duration_ms') or 0)/1000;k=cat(nm,cmd);row[k]+=s;row['n_'+k]+=1
    else:
      for f in glob.glob(ad+'/claude-home/projects/*/*.jsonl'):
        pend={}
        for l in open(f,encoding='utf8',errors='replace'):
          try:e=json.loads(l)
          except ValueError:continue
          ts=e.get('timestamp');m=e.get('message') or {}
          if not ts or not isinstance(m.get('content'),list):continue
          if e.get('type')=='assistant':row['turns']+=1
          for c in m['content']:
            if c.get('type')=='tool_use':pend[c['id']]=(t(ts),c.get('name'),(c.get('input') or {}).get('command','') if isinstance(c.get('input'),dict) else '')
            if c.get('type')=='tool_result' and c.get('tool_use_id') in pend:
              t0,nm,cmd=pend.pop(c['tool_use_id']);s=max(0,t(ts)-t0);k=cat(nm,cmd);row[k]+=s;row['n_'+k]+=1
    row['model']=row['exec']-row['test']-row['wait']-row['bash']-row['fs']
    rows[(run,task,h)]=row
pairs=[(k[0],k[1]) for k in rows if k[2]=='kx' and (k[0],k[1],'cc') in rows]
print('pairs',len(pairs))
for h in('kx','cc'):
  S=collections.Counter()
  for p in pairs:S.update(rows[p+(h,)])
  print(h,' '.join(f'{k}={S[k]/3600:.2f}h' for k in('exec','model','test','wait','bash','fs')),' '.join(f'{k}={S[k]}' for k in('turns','n_test','n_wait','n_bash','n_fs','solved')))
# gap concentration
d=sorted(((rows[p+('kx',)]['exec']-rows[p+('cc',)]['exec'],p) for p in pairs),reverse=True)
tot=sum(x for x,_ in d);print('total gap h',round(tot/3600,2),'top10 gap h',round(sum(x for x,_ in d[:10])/3600,2),'kx slower in',sum(1 for x,_ in d if x>0),'of',len(d))
for x,p in d[:12]:
  a,b=rows[p+('kx',)],rows[p+('cc',)]
  print(f'{x/60:6.1f}m {p[1][4:40]:36} kx exec {a["exec"]/60:5.1f} test {a["test"]/60:5.1f} wait {a["wait"]/60:5.1f} model {a["model"]/60:5.1f} turns {a["turns"]:3} s{a["solved"]} | cc exec {b["exec"]/60:5.1f} test {b["test"]/60:5.1f} wait {b["wait"]/60:5.1f} model {b["model"]/60:5.1f} turns {b["turns"]:3} s{b["solved"]}')
json.dump({'|'.join(k):v for k,v in rows.items()},open(sys.argv[1]+'/../gap_rows.json','w'))
