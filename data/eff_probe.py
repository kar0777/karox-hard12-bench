"""Same KaroX moments, one factor changed. A = as shipped; B = Codex's base prompt instead of KaroX's;
C = KaroX prompt, each past reasoning cut to 300 chars; D = both. Key from env only."""
import sys,os,json,glob,time,random,urllib.request,urllib.error
sys.path[:0]=['D:/проекты/karox6-wt-mech/src','.']
os.environ['KAROX_BROWSER']='0';os.environ['KAROX_DESKTOP']='0'
from karox6.tools.registry import build_tools,tool_specs
from karox6.tools.shell import ShellInfo
from karox6.core import prompt as P
import inspect
from eff_common import *
KEY=os.environ['FI_KEY'];OUT='eff_probe.jsonl'
sh=ShellInfo('bash','/bin/bash') if 'flavor' not in inspect.signature(ShellInfo).parameters else ShellInfo('bash','/bin/bash',flavor='bash')
TOOLS=[{'type':'function','function':{'name':t.name,'description':t.description,'parameters':t.parameters}} for t in tool_specs(build_tools(sh))]
ENV="Environment:\n- Working directory: /testbed\n- Platform: Linux 6.11; shell tool: bash\n- Date: 2026-12-13\n- Git: repository on branch main, clean working tree\n- Python project files: pyproject.toml; pytest configured"
SYS={'K':P.BASE_PROMPT+'\n\n'+ENV,'X':open('codex_base.txt',encoding='utf8').read()+'\n\n'+ENV}
def wire(m,cut):
    if m['role']=='tool': return {'role':'tool','tool_call_id':m['tool_call_id'],'content':m['content']}
    if m['role']=='assistant':
        o={'role':'assistant','content':m.get('content') or (None if m.get('tool_calls') else '')}
        if m.get('tool_calls'): o['tool_calls']=[{'id':c['id'],'type':'function','function':{'name':c['name'],'arguments':c['arguments'] or '{}'}} for c in m['tool_calls']]
        r=m.get('reasoning')
        if r: o['reasoning_content']=r[:300] if cut else r
        return o
    return {'role':m['role'],'content':m['content']}
def call(sysp,msgs):
    b=json.dumps({'model':'glm-5.3-flash','temperature':1.0,'top_p':.95,'max_tokens':32768,'reasoning_effort':'max','tools':TOOLS,'messages':[{'role':'system','content':sysp}]+msgs}).encode()
    for a in range(6):
        try:
            t=time.time();r=json.load(urllib.request.urlopen(urllib.request.Request('https://freeinference.org/v1/chat/completions',data=b,headers={'Authorization':'Bearer '+KEY,'Content-Type':'application/json','User-Agent':'probe/1'}),timeout=600))
            return r,time.time()-t
        except urllib.error.HTTPError as e:
            s=e.read()[:200];print('HTTP',e.code,s)
            if e.code not in(429,500,502,503,504) or b'quota' in s: raise SystemExit(1)
        except Exception as e: print(type(e).__name__)
        time.sleep(10*(a+1))
def main():
    K=karox(H+'/codex12_run');tasks=sorted(K);random.Random(7).shuffle(tasks);done=set()
    if os.path.exists(OUT): done={tuple(json.loads(l)['k']) for l in open(OUT,encoding='utf8')}
    for t in tasks[:12]:
        ms=[json.loads(l)['message'] for l in open(glob.glob(K[t]['dir']+'/agent/karox6/sessions/*/session.jsonl')[0],encoding='utf8') if '"kind": "message"' in l[:30]]
        at=[i for i,m in enumerate(ms) if m['role']=='assistant']
        for pos in(.25,.6):
            i=at[int(len(at)*pos)]
            for s in(0,1):
                for c in'ABCD':
                    k=(t,pos,s,c)
                    if k in done: continue
                    r=call(SYS['X' if c in'BD' else 'K'],[wire(m,c in'CD') for m in ms[:i]])
                    if not r: print('lost',k);continue
                    r,sec=r;u=r['usage'];m=r['choices'][0]['message'];d=u.get('completion_tokens_details') or {}
                    rt=d.get('reasoning_tokens')
                    open(OUT,'a',encoding='utf8').write(json.dumps({'k':k,'reason':rt if rt is not None else len(m.get('reasoning_content') or '')//4,'out':u['completion_tokens'],'sec':round(sec,1),'ncalls':len(m.get('tool_calls') or []),'text':len(m.get('content') or ''),'inp':u['prompt_tokens']})+'\n')
main()
