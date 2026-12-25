"""desk9. get [NAME...] (one line per run, no maker's text) | sheets SET [TASK...] | neon SET-PASS TASK | score
SET b: the four final pages (KaroX 2, Claude Code 2); SET c: KaroX before and after the read and look. c is judged twice (c1, c2: letters mixed anew)."""
import collections,json,os,random,re,shutil,statistics as st,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R='51637713129';B=Path('D:/desk9');BD=Path('D:/проекты/bench-wt-codex/desktop');T=('calendar','seats','sequencer','carousel');K,CC='karox36','claude_code'
J=lambda p:json.loads(Path(p).read_text(encoding='utf-8'))
def before(n):
    l=[p for p in (B/'art'/n).glob('sessions/*/before-fresh-read/**/index.html')];return l[0] if l else None
def check(t,page,f):
    if not f.exists():
        r=subprocess.run([sys.executable,'-X','utf8',str(BD/'check.py'),t,str(page)],capture_output=True,text=True,encoding='utf-8',stdin=subprocess.DEVNULL);l=[x for x in r.stdout.splitlines() if x.startswith('{')]
        if not l:return dict(passed=0,of=0,failed=['CHECK STOPPED '+r.stderr[-300:]])
        f.write_text(l[-1],encoding='utf-8')
    return J(f)
def get(n):
    d=B/'art'/n
    if not d.exists():subprocess.run(['gh','run','download',R,'-R','kar0777/karox-hard12-bench','-n',n,'-D',str(d)],check=True)
    x=J(d/'info.json');t=x['task'];o=f"{n[8:]:24} {x['seconds']:5} s exit {x['exit']} page {x['page_bytes']}";p=d/'result.html';b=before(n)
    if t!='carousel':
        if p.exists():c=check(t,p,B/f'chk/{n[8:]}.json');o+=f"\n   checks {c['passed']}/{c['of']} {c['failed']}"
        if b:c=check(t,b,B/f'chk/{n[8:]}.before.json');o+=f"\n   before {c['passed']}/{c['of']} {c['failed']}"
    if K in n:
        k=collections.Counter();s=[]
        for f in d.glob('sessions/**/*.jsonl'):
            for l in f.read_text(encoding='utf-8',errors='replace').splitlines():
                try:e=json.loads(l)
                except ValueError:continue
                w=e.get('type') or e.get('kind')
                if w in('fresh_read','fresh_look','second_look'):s.append(f"{w}: {len(re.findall(r'(?m)^ *(?:[-*]|[0-9]+[.)]) ',e.get('claims') or ''))} claims, {len(e.get('claims') or '')} chars{' CUT' if e.get('cut') else ''}")
        o+=f"\n   {s} before-copy {bool(b)}"
        for l in (d/'events.jsonl').read_text(encoding='utf-8',errors='replace').splitlines():
            try:e=json.loads(l)
            except ValueError:continue
            if e.get('kind')=='fresh_read':o+='\n   - '+str(e.get('text'))[:160]
    return o
a=sys.argv[1:]
if a[0]=='get':
    have=subprocess.run(['gh','api',f'repos/kar0777/karox-hard12-bench/actions/runs/{R}/artifacts?per_page=50','--jq','.artifacts[].name'],capture_output=True,text=True).stdout.split()
    with ThreadPoolExecutor(3) as e:print('\n'.join(e.map(get,[n for n in sorted(have) if len(a)<2 or any(x in n for x in a[1:])])))
elif a[0]=='sheets':
    q=a[1];src=B/f'src-{q[0]}'
    for t in a[2:] or T:
        for i in '12':
            for arm,p in ([(K,B/f'art/desktop-{t}.{K}-{i}/result.html'),(CC,B/f'art/desktop-{t}.{CC}-{i}/result.html')] if q=='b' else [('after',B/f'art/desktop-{t}.{K}-{i}/result.html'),('before',before(f'desktop-{t}.{K}-{i}'))]):
                d=src/f'desktop-{t}.{arm}-{i}';d.mkdir(parents=True,exist_ok=True)
                if p and p.exists():shutil.copyfile(p,d/'result.html')
        out=B/f'blind/{q}'
        if q in('b','c1'):subprocess.run([sys.executable,'-X','utf8',str(BD/'blind.py'),str(src),str(out),t],stdin=subprocess.DEVNULL)
        else:
            k=J(B/f'blind/c1/key-{t}.json');L=list(k);random.SystemRandom().shuffle(L);(out/t).mkdir(parents=True,exist_ok=True);n={}
            for new,o in zip('ABCD',L):
                if (B/f'blind/c1/{t}/{o}.png').exists():shutil.copyfile(B/f'blind/c1/{t}/{o}.png',out/t/f'{new}.png')
                n[new]=k[o]
            (out/f'key-{t}.json').write_text(json.dumps(n))
elif a[0]=='neon':
    q,t=a[1:3];w=B/f'judge/{q}-{t}';w.mkdir(parents=True,exist_ok=True)
    for p in (B/f'blind/{q}/{t}').glob('[A-D].png'):shutil.copyfile(p,w/p.name)
    shutil.copyfile(BD/f'tasks/{t}.md',w/'TASK.md')
    subprocess.run([sys.executable,os.path.expanduser('~/.claude/skills/delegate/scripts/delegate.py'),'run','--cli','agy','--model','Gemini Neon','--effort','high','--cwd',str(w),'--prompt-file','D:/desk9/judge_prompt.txt','--out',str(B/f'scores/{q}-{t}.md'),'--label',f'desk9 blind {q} {t}','--timeout','560','--readonly'],stdin=subprocess.DEVNULL)
else:
    last=lambda f:json.loads([l for l in f.read_text(encoding='utf-8').splitlines() if l.startswith('{')][-1]);look={};C=collections.defaultdict(list)
    for t in T:
        f=B/f'scores/b-{t}.md';k=B/f'blind/b/key-{t}.json';c=B/f'scores/claude-{t}.json'
        if f.exists() and c.exists():n,m,k=last(f),J(c),J(k);look|={r[8:]:(m[l],n[l]) for l,r in k.items() if l in n}
        for q in('c1','c2'):
            f=B/f'scores/{q}-{t}.md'
            if f.exists():n=last(f);[C[r[8:]].append(n[l]) for l,r in J(B/f'blind/{q}/key-{t}.json').items() if l in n]
    S={x:dict(chk=0,of=0,rule=[],raw=[],sec=[]) for x in(K,CC)}
    for t in T:
        for i in '12':
            for x in(K,CC):
                r=f'{t}.{x}-{i}';p=B/f'art/desktop-{r}/info.json'
                if not p.exists():print(r,'missing');continue
                y=J(p);s=S[x];lim=y['exit']=='time limit';s['sec'].append(y['seconds']);q=B/f'chk/{r}.json';o=f"{r:24} {y['seconds']:5} s{' LIMIT' if lim else ''}"
                if q.exists():c=J(q);s['chk']+=0 if lim else c['passed'];s['of']+=c['of'];o+=f" checks {c['passed']}/{c['of']}"
                if r in look:m=st.mean(look[r]);s['raw'].append(m);s['rule'].append(0 if lim else m);o+=f' looks {look[r]}'
                print(o)
    for x,s in S.items():print(x,'checks',s['chk'],'/',s['of'],'looks by rule',s['rule'] and round(st.mean(s['rule']),2),'by page',s['raw'] and round(st.mean(s['raw']),2),'mean s',s['sec'] and round(st.mean(s['sec'])))
    G=[];b=z=0
    for t in T:
        for i in '12':
            u,v=C.get(f'{t}.before-{i}'),C.get(f'{t}.after-{i}')
            if u and v:G.append(st.mean(v)-st.mean(u));print('inside',t,i,u,'->',v,round(G[-1],2))
            p,q=B/f'chk/{t}.{K}-{i}.before.json',B/f'chk/{t}.{K}-{i}.json'
            if p.exists() and q.exists():b+=J(p)['passed'];z+=J(q)['passed']
    if G:print('mean gain',round(st.mean(G),2),'worse by more than 0.5:',sum(g<-.5 for g in G),'of',len(G),'| checks',b,'->',z)
