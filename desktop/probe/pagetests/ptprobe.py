"""Free probe: does a page test written by the model catch the faults the bench's checks found?
python ptprobe.py ask NAME... | run NAME...   (pages in D:/pt/probe/NAME/index.html; one request at a time)"""
import asyncio,json,re,subprocess,sys,tempfile,time,httpx
from pathlib import Path
sys.path.insert(0,'D:/проекты/karox6-wt-batch/src')
from karox6.tools.web import BrowserTool
P=Path('D:/pt/probe');TASKS=Path('D:/проекты/bench-wt-codex/desktop/tasks')
RULE=Path('D:/pt/rule.txt').read_text('utf-8').strip()
def ask(name,first=False):
    key=subprocess.run(['powershell','-NoProfile','-Command',"[Environment]::GetEnvironmentVariable('FREEINFERENCE_API_KEY','User')"],capture_output=True,text=True,stdin=subprocess.DEVNULL).stdout.strip()
    d=P/name;desc=BrowserTool('chrome',Path('.'),page_tests=True).description
    q=f"The task:\n{(TASKS/(name.split('.')[0]+'.md')).read_text('utf-8')}\n\nYou have just written the first version, index.html:\n```html\n{(d/'index.html').read_text('utf-8')}\n```\n\nNow you call the browser tool with action=test. Answer with nothing but the value of its code argument, in one ```js block."
    if first:q=f"The task:\n{(TASKS/(name.split('.')[0]+'.md')).read_text('utf-8')}\n\nYou have not written the page yet: its page tests come first, from the task alone, with the data-testid values it names. When the page is written you will run them. The page starts with an example, so a test first brings the page into a state it knows. Answer with nothing but the value of the code argument of action=test, in one ```js block."
    system='You are a coding agent. You build what the task asks for and check it yourself.\n'+RULE+'\n\nThe browser tool: '+desc
    s0=time.time();text='';think=0;err='';u={}
    try:
        with httpx.stream('POST','https://freeinference.org/v1/chat/completions',json=dict(model='glm-5.3-flash',stream=True,stream_options=dict(include_usage=True),reasoning_effort='high',max_tokens=64000,messages=[dict(role='system',content=system),dict(role='user',content=q)]),headers={'authorization':'Bearer '+key},timeout=httpx.Timeout(300,connect=30)) as s:
            if s.status_code!=200:err=f'HTTP {s.status_code} '+s.read().decode()[:300].replace(key,'***')
            else:
                for l in s.iter_lines():
                    if not l.startswith('data: ') or l=='data: [DONE]':continue
                    e=json.loads(l[6:]);u=e.get('usage') or u
                    for c in e.get('choices') or []:x=c.get('delta') or {};text+=x.get('content') or '';think+=len(x.get('reasoning_content') or x.get('reasoning') or '')
    except Exception as x:err=repr(x)[:300].replace(key,'***')
    m=re.search(r'```(?:js|javascript|ts|typescript)?\n(.*?)(?:```|\Z)',text,re.S);code=m.group(1) if m else text
    print(name,'first' if first else '',round(time.time()-s0),'s think',think,'out',u.get('completion_tokens'),'code',len(code),'tests',len(re.findall(r'\btest\(',code)),'expects',code.count('expect'),err,flush=True)
    if first:
        d=P/(name+'-first');d.mkdir(exist_ok=True);(d/'index.html').write_bytes((P/name/'index.html').read_bytes())
    if code and not err:(d/'page.test.js').write_text(code,'utf-8')
async def run(name):
    from karox6.browser.chrome import Chrome
    from karox6.browser.page_tests import PageTests
    from karox6.tools.browser import find_browser
    d=P/name
    with tempfile.TemporaryDirectory(dir='D:/pt',ignore_cleanup_errors=True) as t:
        c=Chrome(find_browser(),Path(t)/'p')
        try:r=await PageTests(c,(d/'index.html').as_uri(),(d/'page.test.js').read_text('utf-8'),lambda u:u.startswith('file:')).run()
        finally:await c.stop()
    print('=',name,r.text());(d/'report.txt').write_text(r.text(),'utf-8')
if sys.argv[1] in('ask','first'):[ask(n,sys.argv[1]=='first') for n in sys.argv[2:]]
else:
    for n in sys.argv[2:]:
        try:asyncio.run(run(n))
        except Exception as x:print('=',n,'ERROR',x)
