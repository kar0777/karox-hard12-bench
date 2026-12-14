import json,glob,os,re,sys
D=sys.argv[1]
for f in sorted(glob.glob(D+'/trial-*/jobs/**/result.json',recursive=True)):
    j=json.load(open(f,encoding='utf8'))
    if 'task_name' not in j: continue
    r=(j.get('verifier_result') or {}).get('rewards')
    e=(j.get('exception_info') or {}).get('exception_type')
    a=j.get('agent_execution') or {}
    print(f.split(os.sep)[-5 if 0 else 0][-60:] if 0 else re.search(r'trial-(c\d+-\w+)',f).group(1), j['task_name'], r, e, (a.get('started_at')or'')[11:19],(a.get('finished_at')or'')[11:19], json.dumps({k:v for k,v in (j.get('agent_result') or {}).items() if k.startswith('n_')}))
