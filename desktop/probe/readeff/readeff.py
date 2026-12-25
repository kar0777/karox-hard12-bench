"""Free probe: the fresh read asked with less effort on pages from before their read. Does it find the same true faults in less time? One request at a time.
python readeff.py LEVEL... ; the answers of the runs themselves (effort high) are the comparison"""
import json,subprocess,sys,time,httpx
from pathlib import Path
B=Path('D:/mem1');OUT=B/'readeff.jsonl';TASKS=Path(__file__).resolve().parents[2]/'tasks'
sys.path.insert(0,'D:/проекты/karox6-wt-batch/src');from karox6.core import freshread
key=subprocess.run(['powershell','-NoProfile','-Command',"[Environment]::GetEnvironmentVariable('FREEINFERENCE_API_KEY','User')"],capture_output=True,text=True,stdin=subprocess.DEVNULL).stdout.strip()
done={(r['page'],r['level']) for r in map(json.loads,OUT.open(encoding='utf-8'))} if OUT.exists() else set()
for d in sorted((B/'before').glob('*')):
    for level in sys.argv[1:]:
        if (d.name,level) in done:continue
        q=freshread.prompt([(TASKS/(d.name.split('.')[0]+'.md')).read_text(encoding='utf-8')],{'index.html':freshread.cut_data((d/'index.html').read_text(encoding='utf-8'))});s0=time.time();text='';think=0;err='';u={}
        try:
            with httpx.stream('POST','https://freeinference.org/v1/chat/completions',json=dict(model='glm-5.3-flash',stream=True,stream_options=dict(include_usage=True),reasoning_effort=level,max_tokens=32000,messages=[dict(role='system',content=freshread.SYSTEM),dict(role='user',content=q)]),headers={'authorization':'Bearer '+key},timeout=httpx.Timeout(300,connect=30)) as s:
                if s.status_code!=200:err=f'HTTP {s.status_code} '+s.read().decode()[:300].replace(key,'***')
                else:
                    for l in s.iter_lines():
                        if not l.startswith('data: ') or l=='data: [DONE]':continue
                        e=json.loads(l[6:]);u=e.get('usage') or u
                        for c in e.get('choices') or []:x=c.get('delta') or {};text+=x.get('content') or '';think+=len(x.get('reasoning_content') or x.get('reasoning') or '')
        except Exception as x:err=repr(x)[:300].replace(key,'***')
        r=dict(page=d.name,level=level,sec=round(time.time()-s0),think=think,out=u.get('completion_tokens'),err=err,text=text);print(d.name,level,r['sec'],'s think',think,'out',r['out'],err,flush=True)
        if text and not err:OUT.open('a',encoding='utf-8').write(json.dumps(r,ensure_ascii=False)+'\n')
