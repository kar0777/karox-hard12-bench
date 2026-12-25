# the page right after its first complete writing, from the event log, and how much changed before the fresh read
import json,difflib,sys
from pathlib import Path
A=Path('D:/desk9/art');O=Path('D:/early/first')
for d in sorted(A.glob('*karox36*')):
    n=d.name[8:];t0=None;first=None;cur=None;ed=0;steps=0;args={};read=None;names={}
    for l in (d/'events.jsonl').read_text(encoding='utf-8',errors='replace').splitlines():
        try:e=json.loads(l)
        except ValueError:continue
        t=e.get('ts');t0=t0 or t
        if e['type']=='tool_started':args[e['call_id']]=e;names[e['name']]=names.get(e['name'],0)+1
        if e['type']=='assistant_message' and first and not read:steps+=1
        if e['type']=='tool_finished' and not e['is_error']:
            s=args[e['call_id']];a=s['arguments'];a=json.loads(a) if isinstance(a,str) else a
            c=a.get('content')
            if first is None and isinstance(c,str) and '</html>' in c.lower():first=(round(t-t0),c);(O/f'{n}.html').write_text(c,encoding='utf-8')
            elif first and s['name'] in('edit','edit_file','write','write_file','multi_edit','apply_patch') and not read:ed+=1
        if e['type']=='notice' and 'a fresh read of' in str(e.get('text')) and not read:read=round(t-t0)
    b=list(d.glob('sessions/*/before-fresh-read/**/index.html'))
    if not first:print(n,'no first',names);continue
    x=first[1].splitlines();z=b[0].read_text(encoding='utf-8').splitlines() if b else [];k=sum(m.size for m in difflib.SequenceMatcher(None,x,z,False).get_matching_blocks())
    print(n.ljust(22),'first at',first[0],'s',len(x),'lines | read at',read,'| steps between',steps,'edits',ed,'| lines kept',k,'of',len(z))
