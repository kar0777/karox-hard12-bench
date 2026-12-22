# $0: verdicts of final_check on recorded KaroX patches (verify probes) against the hidden tests: false alarms and caught regressions
import json,glob,os,re,collections
R={}
for run,arm in(('duel89h_run','karox6'),('rt1r_run','karox6b'),('tc1h_run','karox6')):
    for p in glob.glob(f'{run}/*/jobs/*/*/result.json'):
        r=json.load(open(p,encoding='utf8'))
        if r['agent_info']['name'].replace('-hard12','')==arm and os.path.exists(os.path.dirname(p)+'/verifier/agent.diff'):
            R[r['task_name'].split('/')[-1]]=((r.get('verifier_result')or{}).get('rewards')or{}).get('reward')
last={}
import sys
for v in ([int(x) for x in sys.argv[1:]] or range(2,10)):
    for f in glob.glob(f'verify{v}_run/*/result.jsonl'):
        T=[json.loads(l) for l in open(f,encoding='utf8') if l.strip()];T=[x for x in T if x['mode']=='tool' and 'text' in x]
        if T:last[re.sub(r'^verify\d+-','',os.path.basename(os.path.dirname(f)))]=(v,[re.search(r'\[final_check: ([^,.:]*)',x['text']) and re.search(r'\[final_check: ([^,.:\]]*)',x['text'])[1] or ('cut text' if not x['passed'] else 'passed') for x in T],T[-1])
C=collections.Counter()
for t,(v,vs,x) in sorted(last.items()):
    k=vs[-1];
    if k=='cut text':k='FAILED' if re.search('so your change (?:probably )?broke them|fail now|New tests on your change: .*failed|exit code',x['text']) else 'incomplete'
    C[R.get(t),k]+=1
    if k!='passed':print(f'verify{v}',t[4:44],k,round(x['wall']),'s','solved' if R.get(t) else 'NOT solved',vs,'|',' / '.join(l.strip()[:150] for l in x['text'].splitlines() if re.search('broke them|fail now|unknown|exit code|stopped at|No such|New tests on your change',l))[:420])
print(dict(C))
