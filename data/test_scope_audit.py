import json,glob,sys,re,collections,os,datetime as D
def t(s):return D.datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
def scope(cmd):
    for part in re.split(r'&&|;|\n|\|\|',cmd):
        m=re.search(r'(pytest|unittest|tox)\b(.*)',part)
        if not m:continue
        args=m.group(2).split('|')[0].split('2>')[0]
        if '::' in args or re.search(r'\s-k\s',args):return 'narrow'
        if re.search(r'\.py\b',args) or re.search(r'tests?\.[\w.]+',args):return 'file'
        if re.search(r'\s(\S*tests?/\S+)',args):return 'dir'
        return 'whole'
    return None
S=collections.Counter()
for run in sys.argv[1:]:
  for rp in glob.glob(run+'/*/jobs/*/*/result.json'):
    r=json.load(open(rp,encoding='utf8'));h='cc' if 'claude' in (r.get('agent_info') or {}).get('name','') else 'kx';ad=os.path.dirname(rp)+'/agent'
    if h=='kx':
      for p in glob.glob(ad+'/karox6.jsonl'):
        calls={}
        for l in open(p,encoding='utf8',errors='replace'):
          try:e=json.loads(l)
          except ValueError:continue
          if e.get('type')=='assistant_message':
            for tc in e.get('tool_calls') or []:
              try:a=json.loads(tc['arguments'])
              except Exception:a={}
              calls[tc['id']]=(tc['name'],a.get('command','') if isinstance(a,dict) else '')
          if e.get('type')=='tool_finished':
            nm,cmd=calls.get(e.get('call_id'),('',''));s=(e.get('duration_ms') or 0)/1000
            if nm=='bash' and (k:=scope(cmd)):S[h,k]+=s;S[h,'n',k]+=1
    else:
      for f in glob.glob(ad+'/claude-home/projects/*/*.jsonl'):
        pend={}
        for l in open(f,encoding='utf8',errors='replace'):
          try:e=json.loads(l)
          except ValueError:continue
          ts=e.get('timestamp');m=e.get('message') or {}
          if not ts or not isinstance(m.get('content'),list):continue
          for c in m['content']:
            if c.get('type')=='tool_use':pend[c['id']]=(t(ts),c.get('name'),(c.get('input') or {}).get('command','') if isinstance(c.get('input'),dict) else '')
            if c.get('type')=='tool_result' and c.get('tool_use_id') in pend:
              t0,nm,cmd=pend.pop(c['tool_use_id']);s=max(0,t(ts)-t0)
              if nm=='Bash' and (k:=scope(cmd)):S[h,k]+=s;S[h,'n',k]+=1
for h in('kx','cc'):
  print(h,' '.join(f"{k}: n={S[h,'n',k]} {S[h,k]/3600:.2f}h" for k in('narrow','file','dir','whole')))
