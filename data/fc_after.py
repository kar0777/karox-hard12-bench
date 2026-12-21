# $0: what the model did after its last final_check (and between the last source edit and the first one)
import sys,glob,json
for p in sorted(glob.glob(sys.argv[1]+'/*/jobs/*/*/agent/karox6.jsonl')):
    c={};E=[]
    for l in open(p,encoding='utf8',errors='replace'):
        try:e=json.loads(l)
        except ValueError:continue
        if e.get('type')=='assistant_message':
            if (e.get('text')or e.get('content')or'') and E is not None:E.append((e.get('ts'),'SAY',str(e.get('text')or e.get('content'))[:260],0))
            for t in e.get('tool_calls')or[]:c[t['id']]=(t['name'],t['arguments'])
        if e.get('type')=='tool_finished':n,a=c.get(e['call_id'],('?',''));E.append((e.get('ts'),n,' '.join(a.split())[:330],round(e.get('duration_ms',0)/1000,1)))
    i=max([k for k,e in enumerate(E) if e[1]=='final_check'] or [len(E)])
    print('\n##',p.replace('\\','/').split('/')[3][:60],len(E),'events, final_check at',i)
    for e in E[i:]:print('  ',round(e[0]-E[i][0]) if e[0] and E[i][0] else '',e[1],e[3],e[2])
