"""the repair after the read, split: model seconds, thinking, steps, what kind of tool"""
import json
from pathlib import Path
for d in sorted(Path('D:/mem1/art').glob('*karox39*')):
    t0=None;m={};ph='own';S={};last=None;args={}
    for l in (d/'events.jsonl').open(encoding='utf-8',errors='replace'):
        try:e=json.loads(l)
        except ValueError:continue
        if not e.get('ts'):continue
        t0=t0 or e['ts'];s=e['ts']-t0;x=str(e.get('text'))
        if last is not None:S.setdefault(ph,dict(sec=0,tools=0,steps=0,think=0));S[ph]['sec']+=s-last
        last=s
        q=S.setdefault(ph,dict(sec=0,tools=0,steps=0,think=0))
        if e['type']=='tool_started':q['tools']+=1;q[e['name']]=q.get(e['name'],0)+1
        if e['type']=='assistant_message':
            q['steps']+=1;q['think']+=len(str(e.get('reasoning') or e.get('thinking') or ''))
        if e['type']=='notice':
            if x.startswith('a fresh read of'):ph='read'
            elif x.startswith('Before you finish'):ph='repair'
            elif x.startswith('a second look'):ph='look2'
            elif x.startswith('Your last changes'):ph='repair2'
    print(d.name[8:],{k:{a:round(b) for a,b in v.items()} for k,v in S.items()})
