"""Gate of prereg codex12: python -I codex12_gate.py <run dir>. Expected replays at a request =
earlier replies of the same trial that reasoned (an upper bound: a reply without a tool call has no
call message). A trial starts at a request with no tool results."""
import json,glob,sys,collections
exp=got=n=0; b=collections.defaultdict(lambda:[0,0,0])
for f in sorted(glob.glob(sys.argv[1]+'/trial*codex*/audit*.jsonl')):
    prior=0; rows=[json.loads(l) for l in open(f,encoding='utf8')]
    for e in sorted((r for r in rows if r.get('status')=='success' and r.get('task_id')!='preflight' and not r.get('event')),key=lambda r:r['start_epoch']):
        s=e['sent']; t=s.get('tool_result_messages') or 0
        if t==0: prior=0
        exp+=prior; got+=min(prior,s.get('reasoning_messages',0)); n+=1
        r=e.get('reasoning_tokens') or 0
        k='0-9' if t<10 else '10-29' if t<30 else '30+'
        b[k][0]+=1; b[k][1]+=r>0; b[k][2]+=r
        prior+=r>0
print('calls',n,'replayed',got,'of',exp,round(got/max(exp,1),3))
for k,(c,r,t) in sorted(b.items()): print(k,'calls',c,'reasoned',round(r/c,2),'mean tok',round(t/c))
