"""ts1: seconds spent in test commands (pytest/tox/unittest) and in job_output waits per arm, from KaroX logs.
python -I ts1_tests.py <run dir>"""
import glob,json,os,re,sys,collections
c=collections.Counter();n=collections.Counter()
for p in glob.glob(sys.argv[1]+'/trial-*/jobs/*/*/agent/karox6.jsonl'):
    td=os.path.dirname(os.path.dirname(p)); arm='B' if 'karox6b' in open(td+'/config.json',encoding='utf8').read().lower() and '"karox6b' in open(td+'/config.json',encoding='utf8').read().lower() else 'A'
    r0=json.load(open(td+'/result.json',encoding='utf8')); arm='B' if 'karox6b' in (r0.get('agent_info') or {}).get('name','').lower() else 'A'
    calls={}
    for l in open(p,encoding='utf8',errors='replace'):
        try: r=json.loads(l)
        except ValueError: continue
        if r.get('type')=='assistant_message':
            for tc in r.get('tool_calls') or []:
                try: calls[tc['id']]=(tc['name'],json.loads(tc['arguments']).get('command',''))
                except Exception: calls[tc['id']]=(tc['name'],'')
        if r.get('type')=='tool_finished':
            nm,cmd=calls.get(r.get('call_id'),('',''));d=(r.get('duration_ms') or 0)/1000
            k='test' if re.search(r'pytest|tox|unittest',cmd) else 'job_output' if nm=='job_output' else None
            if k: c[arm+':'+k]+=d; n[arm+':'+k]+=1
            if k=='test' and d>180: c[arm+':test>180']+=d; n[arm+':test>180']+=1
print({k:(round(v),n[k]) for k,v in sorted(c.items())})
