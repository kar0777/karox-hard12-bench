"""glob and grep against ripgrep on random trees: the same files and lines, with and without rg."""
import asyncio,random,sys,tempfile,shutil,collections,time,subprocess,re,os
from pathlib import Path
from karox6.tools.globs import _glob,plain_glob
from karox6.tools.grep_python import grep_py
from karox6.tools.ripgrep import RG_FLAGS,parse_rg,run_rg
D=["src","tests","a b","src/sub","docs",".github","тест"]; N=["a.py","b.py","c.ts","d.tsx","README.md","x.test.ts","package.json","_e.py","[id].ts","f"]
G=["*.py","**/*.py","src/**","src/**/*.ts","*.{ts,tsx}","{*.ts,*.py}","**/{package.json,*.md}","{src,tests}/**/*.py","src/*","**/a.*","?.py","[ab].py","[!a].py","**/sub/**","./src/*.py","/src/*.py","README*","{src/**/*.ts,docs/*}","*.test.*","**/{a,b}.{py,ts}","src/","src","**","\\[id\\].ts",".github/**"]
P=["foo","^def ","x$","a.c","foo|bar","\\bfoo\\b","\\d+","привет","ПРИВЕТ","(?i)foo","[a-c]+$","\\s$","^$","foo\\(","\\w+é","."]
L=["foo","def foo():","  foo(bar)","привет мир","x","","a.c abc","foo ","naïvé 12","BAR\r","\tfoo x","é"]
def tree(r,root):
    for _ in range(r.randint(1,12)):
        p=root/r.choice(["",*D])/r.choice(N); p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(("\n".join(r.choices(L,k=r.randint(0,6)))+r.choice(["","\n"])).encode())
def rgfiles(root,g):
    q=subprocess.run(["rg","--files","--hidden","--no-ignore","--no-require-git","--glob",g,"."],cwd=root,capture_output=True)
    return sorted(x.replace("\\","/").removeprefix("./") for x in q.stdout.decode().splitlines())
async def one(seed,root):
    r=random.Random(seed); tree(r,root); bad=[]
    g=r.choice(G); a=sorted(_glob(root,g)); b=rgfiles(root,plain_glob(g,root))
    if [x.lower() for x in a]!=[x.lower() for x in b]: bad.append(("glob "+g,a[:6],b[:6]))
    p=r.choice(P); inc=r.choice([None,None,*G]); fl=["--ignore-case"]*(r.random()<.3); rg="rg"
    inc=inc and plain_glob(inc,root); f=await run_rg(rg,root,p,inc,*fl,*RG_FLAGS["content"]); h=parse_rg(f[0],root) if isinstance(f,tuple) else f
    k,_,_=grep_py(root,re.compile(p,re.I if fl else 0),inc)
    if isinstance(h,list):
        x=sorted((e[0],e[1]) for e in h); y=sorted((e[0],e[1]) for e in k)
        if x!=y: bad.append((f"grep {p if not inc else ''} include {inc}",[e for e in x if e not in y][:4],[e for e in y if e not in x][:4]))
    return bad
C=collections.Counter(); ex={}; t=time.time(); s=int(sys.argv[1]); n=0
while time.time()-t<50:
    s+=1; n+=1; root=Path(tempfile.mkdtemp(prefix="ff"))
    try: b=asyncio.run(one(s,root))
    except Exception as e: b=[("raised "+repr(e)[:90],)]
    finally: shutil.rmtree(root,ignore_errors=True)
    for x in b: C[x[0]]+=1; ex.setdefault(x[0],(s,)+x[1:])
print(n,"trees")
for k,c in C.most_common(40): print(c,k,ex[k])
