# every state of the page during a KaroX run, replayed from the event log; compared with the files kept by the run
import json
from pathlib import Path
A=Path('D:/desk9/art');V=Path('D:/early/ver')
for d in sorted(A.glob('*karox36*')):
    n=d.name[8:];t0=None;cur=None;args={};S=[];bad=0;read=None
    for l in (d/'events.jsonl').read_text(encoding='utf-8',errors='replace').splitlines():
        try:e=json.loads(l)
        except ValueError:continue
        t=e.get('ts');t0=t0 or t
        if e['type']=='tool_started':args[e['call_id']]=e
        if e['type']=='notice' and 'a fresh read of' in str(e.get('text')) and read is None:
            read=round(t-t0);b=next(d.glob('sessions/*/before-fresh-read/**/index.html')).read_text(encoding='utf-8');same=b.strip()==(cur or '').strip()
            if not same:cur=b
        if e['type']!='tool_finished' or e['is_error']:continue
        s=args[e['call_id']];a=s['arguments'];a=json.loads(a) if isinstance(a,str) else a
        if s['name'] in('write','edit') and not str(a.get('file_path','')).endswith('index.html'):continue
        if s['name']=='write':new=a['content']
        elif s['name']=='edit' and cur is not None:
            o,w=a.get('old_string',''),a.get('new_string','')
            if o not in cur:bad+=1;continue
            new=cur.replace(o,w) if a.get('replace_all') else cur.replace(o,w,1)
        else:continue
        if new!=cur:cur=new;S.append((round(t-t0),cur))
    f=(d/'result.html').read_text(encoding='utf-8').strip()==cur.strip()
    o=V/n;o.mkdir(exist_ok=True)
    for i,(t,c) in enumerate(S):(o/f'{i:03d}-{t}.html').write_text(c,encoding='utf-8')
    print(n.ljust(22),len(S),'versions, not replayed',bad,'| same at the read',same,'| same at the end',f,'| read at',read,'end',round(e['ts']-t0))
