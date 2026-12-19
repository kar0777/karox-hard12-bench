"""Tasks where a KaroX run spent >=300 s in test runs over 180 s or in job_output waits. python -I tail_pool.py <run dir>..."""
import glob,json,os,re,sys,collections
hit=collections.defaultdict(list)
for d in sys.argv[1:]:
  for p in glob.glob(d+'/trial-*/jobs/*/*/agent/karox6.jsonl'):
    td=os.path.dirname(os.path.dirname(p)); task=os.path.basename(td).split('__')[0]
    calls={};slow=0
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
        if nm=='job_output' or (nm=='bash' and s>180): slow+=s
    hit[task].append((d.split('_')[0],round(slow)))
tail={t:v for t,v in hit.items() if any(s>=300 for _,s in v)}
print(len(hit),'tasks,',len(tail),'tail');
for t,v in sorted(tail.items()): print(t,v)
