"""the page as it stood when the second look was asked: the edits of the run replayed on the page from before the read"""
import json,sys
from pathlib import Path
sys.path.insert(0,'.')
def ev(d):
    for l in (d/'events.jsonl').read_text(encoding='utf-8',errors='replace').splitlines():
        try:e=json.loads(l)
        except ValueError:continue
        if e.get('ts'):yield e
RUNS=[('desk9',n) for n in('calendar.karox36-1','calendar.karox36-2','carousel.karox36-1','seats.karox36-2')]+[('early',n) for n in('calendar.karox36-3','carousel.karox36-3','seats.karox36-3')]+[('mem1',n) for n in('calendar.karox39-2','carousel.karox39-1','seats.karox39-1','calendar.karox39-1')]
if __name__=='__main__':
    shown=0
    for b,n in RUNS:
        d=Path(f'D:/{b}/art/desktop-{n}');s=next((d/'sessions').iterdir());cur=(s/'before-fresh-read/index.html').read_text(encoding='utf-8')
        t0=None;read=None;look=None;args={};mid=None;miss=0;k=0
        for e in ev(d):
            t0=t0 or e['ts'];x=str(e.get('text') or '')
            if e['type']=='notice':
                if 'a fresh read of' in x and read is None:read=e['ts']
                elif read and ('second look' in x or 'BEFORE' in x or 'before and after' in x) and mid is None:look=e['ts'];mid=cur
            if e['type']=='tool_started':args[e['call_id']]=e
            if e['type']=='tool_finished' and read and not e['is_error']:
                a=args[e['call_id']]
                if a['name'] in('edit','write','multi_edit') and 'index.html' in str(a['arguments']):
                    q=a['arguments'];q=json.loads(q) if isinstance(q,str) else q
                    if shown<1:print({i:str(v)[:80] for i,v in q.items()});shown+=1
                    k+=1
                    if 'content' in q:cur=q['content']
                    else:
                        for r in q.get('edits') or [q]:
                            o=r.get('old_text',r.get('old_string',r.get('old')));w=r.get('new_text',r.get('new_string',r.get('new','')))
                            if o and o in cur:cur=cur.replace(o,w,-1 if r.get('replace_all') else 1)
                            else:miss+=1
        fin=(d/'workspace/index.html').read_text(encoding='utf-8')
        o=Path(f'D:/mem1/two/{n}');o.mkdir(parents=True,exist_ok=True)
        (o/'before.html').write_text((s/'before-fresh-read/index.html').read_text(encoding='utf-8'),encoding='utf-8',newline='\n')
        if mid:(o/'after.html').write_text(mid,encoding='utf-8',newline='\n')
        (o/'final.html').write_text(fin,encoding='utf-8',newline='\n')
        print(n,'edits',k,'missed',miss,'replay==final',cur==fin,'mid found',mid is not None,'mid==final',mid==fin)
