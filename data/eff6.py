"""eff6 (prereg/eff6.md): states before KaroX's huge reasoning calls. A = as shipped; B = Codex base prompt;
C = KaroX prompt without the callers / every-affected-input lines. 2 samples each. Key from env only."""
import sys,os,json,glob,time,random,urllib.request,urllib.error
sys.path[:0]=['D:/проекты/karox6-wt-mech/src','.']
os.environ['KAROX_BROWSER']='0';os.environ['KAROX_DESKTOP']='0'
from karox6.tools.registry import build_tools,tool_specs
from karox6.tools.shell import ShellInfo
from karox6.core import prompt as P
import inspect
from eff_common import *
KEY=os.environ['FI_KEY'];OUT='eff6.jsonl'
sh=ShellInfo('bash','/bin/bash') if 'flavor' not in inspect.signature(ShellInfo).parameters else ShellInfo('bash','/bin/bash',flavor='bash')
TOOLS=[{'type':'function','function':{'name':t.name,'description':t.description,'parameters':t.parameters}} for t in tool_specs(build_tools(sh))]
ENV="Environment:\n- Working directory: /testbed\n- Platform: Linux 6.11; shell tool: bash\n- Date: 2026-12-16\n- Git: repository on branch main, clean working tree\n- Python project files: pyproject.toml; pytest configured"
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

def drop(p):
    out=[l for l in p.split('\n') if not (l.startswith('- Read the relevant code') or l.startswith('- Fix the cause, not only'))]
    assert len(out)==len(p.split('\n'))-2, 'prompt lines for C not found'
    return '\n'.join(out)
SYS['C']=drop(P.BASE_PROMPT)+'\n\n'+ENV
def states():
    K=karox(H+'/codex12_run');S=[]
    for t in sorted(K):
        f=glob.glob(K[t]['dir']+'/agent/karox6/sessions/*/session.jsonl')
        if not f: continue
        ms=[json.loads(l)['message'] for l in open(f[0],encoding='utf8') if '"kind": "message"' in l[:30]]
        S+=[(t,i,ms) for i,m in enumerate(ms) if m['role']=='assistant' and len(m.get('reasoning') or '')>=15000]
    rng=random.Random(16);rng.shuffle(S);out=[];per={}
    for t,i,ms in S:
        if per.get(t,0)>=2: continue
        per[t]=per.get(t,0)+1;out.append((t,i,ms))
        if len(out)==20: break
    return out
def main():
    done=set()
    if os.path.exists(OUT): done={tuple(json.loads(l)['k']) for l in open(OUT,encoding='utf8')}
    if '--dump' in sys.argv:
        import gzip
        st=[dict(id=f'{t}@{i}',messages=[wire(m,False) for m in ms[:i]],recorded_chars=len(ms[i].get('reasoning') or '')) for t,i,ms in states()]
        d=dict(system={'A':SYS['K'],'B':SYS['X'],'C':SYS['C']},tools=TOOLS,states=st)
        with gzip.open(sys.argv[sys.argv.index('--dump')+1],'wt',encoding='utf8') as f: json.dump(d,f)
        print('dumped',len(st));return
    if '--list' in sys.argv:
        for t,i,ms in states(): print(t,i,len(ms[i].get('reasoning') or ''))
        return
    for s in(0,1):
        for t,i,ms in states():
            for c in'ABC':
                k=(t,i,s,c)
                if k in done: continue
                sysp=SYS['X'] if c=='B' else SYS['C'] if c=='C' else SYS['K']
                r=call(sysp,[wire(m,False) for m in ms[:i]])
                if not r: print('lost',k);continue
                r,sec=r;u=r['usage'];m=r['choices'][0]['message'];d=u.get('completion_tokens_details') or {}
                rt=d.get('reasoning_tokens')
                open(OUT,'a',encoding='utf8').write(json.dumps({'k':k,'reason':rt if rt is not None else len(m.get('reasoning_content') or '')//4,'out':u['completion_tokens'],'sec':round(sec,1),'ncalls':len(m.get('tool_calls') or []),'text':len(m.get('content') or ''),'inp':u['prompt_tokens'],'finish':r['choices'][0].get('finish_reason')})+'\n')
                print(k,rt,round(sec))
main()
