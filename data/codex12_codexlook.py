import json,glob,re,collections,sys
D='data/codex12_run'
for f in sorted(glob.glob(D+'/trial-*codex/jobs/**/codex.jsonl',recursive=True)):
    c=collections.Counter(); last='';errs=[];usage=None;fails=0
    for l in open(f,encoding='utf8',errors='replace'):
        try:e=json.loads(l)
        except: c['nonjson']+=1; errs.append(l[:150]); continue
        t=e.get('type'); it=e.get('item') or {}
        if t=='item.completed':
            c[it.get('type')]+=1
            if it.get('type')=='agent_message': last=it.get('text','')
            if it.get('type')=='error': errs.append(str(it)[:250])
            if it.get('type')=='command_execution' and it.get('exit_code'): fails+=1
            if it.get('type')=='file_change' and it.get('status')!='completed': c['fc_failed']+=1
        elif t in('error','turn.failed'): errs.append(json.dumps(e)[:250]); c[t]+=1
        elif t=='turn.completed': usage=e.get('usage'); c[t]+=1
    import os
    td=os.path.dirname(os.path.dirname(f)); p=td+'/verifier/reward.txt'
    r=open(p).read().strip() if os.path.exists(p) else None
    d=td+'/verifier/agent.diff'; ds=os.path.getsize(d) if os.path.exists(d) else None
    print('##',os.path.basename(td),'R',r,'diff',ds,dict(c),'cmdfail',fails,usage)
    for e in errs[:3]+errs[-1:]: print('   ERR',e)
    print('   LAST',repr(last[-350:]))
