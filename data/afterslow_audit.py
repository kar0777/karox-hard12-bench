"""Upper bound for a slow-suite guard: per arm, seconds of slow events (bash >180 s, job_output, sleep>=60) that come
after the first slow test event of the trial, vs total agent tool seconds. python -I afterslow_audit.py A|B|'' <run dir>..."""
import glob,json,os,re,sys,collections
want=sys.argv[1];tot=collections.Counter()
for d in sys.argv[2:]:
  for p in glob.glob(d+'/trial-*/jobs/*/*/agent/karox6.jsonl'):
    td=os.path.dirname(os.path.dirname(p))
    name=(json.load(open(td+'/result.json',encoding='utf8')).get('agent_info') or {}).get('name','').lower()
    if (want=='A' and 'karox6b' in name) or (want=='B' and 'karox6b' not in name): continue
    calls={};seen=False;tot['trials']+=1
    for l in open(p,encoding='utf8',errors='replace'):
        try: r=json.loads(l)
        except ValueError: continue
        if r.get('type')=='assistant_message':
            for tc in r.get('tool_calls') or []:
                try: a=json.loads(tc['arguments'])
                except Exception: a={}
                calls[tc['id']]=(tc['name'],a.get('command','') if isinstance(a,dict) else '')
        if r.get('type')!='tool_finished': continue
        nm,cmd=calls.get(r.get('call_id'),('',''));s=(r.get('duration_ms') or 0)/1000
        tot['tool']+=s
        istest=nm=='bash' and re.search(r'pytest|unittest|tox',cmd)
        slow=(nm=='job_output' and s>=60) or (nm=='bash' and s>180) or (nm=='bash' and re.search(r'\bsleep\s+\d{2,}',cmd) and s>=60)
        if slow:
            tot['slow']+=s
            if seen: tot['slow_after_first']+=s
        if istest and s>180: seen=True
print({k:round(v) for k,v in tot.items()})
