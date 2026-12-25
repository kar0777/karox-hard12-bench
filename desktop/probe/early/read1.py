"""Free probe: the fresh read of KaroX dev36, asked on the page right after its first writing (first/) instead of at the end."""
import json,subprocess,sys,time,httpx
from pathlib import Path
B=Path('D:/early');OUT=B/'read1.jsonl';TASKS=Path('D:/проекты/bench-wt-codex/desktop/tasks')
sys.path.insert(0,'D:/проекты/karox6-wt-batch/src');from karox6.core import freshread
key=subprocess.run(['powershell','-NoProfile','-Command',"[Environment]::GetEnvironmentVariable('FREEINFERENCE_API_KEY','User')"],capture_output=True,text=True,stdin=subprocess.DEVNULL).stdout.strip()
done={json.loads(l)['page'] for l in OUT.open(encoding='utf-8')} if OUT.exists() else set()
for f in sorted((B/'first').glob('*.html')):
    if f.stem in done:continue
    q=freshread.prompt([(TASKS/(f.name.split('.')[0]+'.md')).read_text(encoding='utf-8')],{'index.html':freshread.cut_data(f.read_text(encoding='utf-8'))});s0=time.time();text='';think=0;err=''
    try:
        with httpx.stream('POST','https://freeinference.org/v1/chat/completions',json=dict(model='glm-5.3-flash',stream=True,reasoning_effort='high',max_tokens=32000,messages=[dict(role='system',content=freshread.SYSTEM),dict(role='user',content=q)]),headers={'authorization':'Bearer '+key},timeout=httpx.Timeout(300,connect=30)) as s:
            if s.status_code!=200:err=f'HTTP {s.status_code} '+s.read().decode()[:300].replace(key,'***')
            else:
                for l in s.iter_lines():
                    if not l.startswith('data: ') or l=='data: [DONE]':continue
                    for c in json.loads(l[6:]).get('choices') or []:d=c.get('delta') or {};text+=d.get('content') or '';think+=len(d.get('reasoning_content') or d.get('reasoning') or '')
    except Exception as x:err=repr(x)[:300].replace(key,'***')
    r=dict(page=f.stem,sec=round(time.time()-s0),think=think,err=err,text=text);print('=====',f.stem,r['sec'],'s',think,err,'\n'+text,flush=True)
    if text and not err:OUT.open('a',encoding='utf-8').write(json.dumps(r,ensure_ascii=False)+'\n')
