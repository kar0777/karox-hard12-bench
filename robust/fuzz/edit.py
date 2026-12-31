"""Random edits against an oracle: nothing outside the edited block may change, in any encoding or line ending."""
import asyncio,random,sys,tempfile,shutil,collections,time
from pathlib import Path
from karox6.tools.edit import EditTool
from karox6.tools.fs import ReadTool,WriteTool
from karox6.tools.base import ToolContext
from karox6.tools.shell import detect_shell
from karox6.tools.files import FileTracker
from karox6.tools.jobs import JobManager
def make(tmp):
    ws=tmp/"ws"; ws.mkdir(); return ToolContext(workspace=ws,session_dir=tmp/"session",files=FileTracker(ws),jobs=JobManager(),shell=detect_shell())
W=["x = 1","return a","def f(a, b):","    pass","","  ","if a:","\tb()","# комментарий","s = 'é'","    x = 1","print(“q”)","a\u2028b","}","{","1\tx","foo  ","\x0c","    1→ y"]
async def one(seed,root):
    r=random.Random(seed); bad=[]; ctx=make(root); p=ctx.workspace/"f.py"
    lines=[r.choice(W)+(f" #{i}" if r.random()<.7 else "") for i in range(r.randint(1,14))]
    text="\n".join(lines)+r.choice(["","\n","\n\n"]); style=r.choice(["lf","crlf","mixed"]); enc=r.choice(["utf-8","utf-8","utf-8-sig","utf-16"])
    parts=text.split("\n"); ends=[{"lf":"\n","crlf":"\r\n"}.get(style) or r.choice(["\n","\r\n"]) for _ in parts[:-1]]
    raw="".join(a+b for a,b in zip(parts,ends+[""])); p.write_bytes(raw.encode(enc))
    if r.random()<.8: await ReadTool().run({"file_path":"f.py"},ctx)
    i=r.randrange(len(parts)); j=min(len(parts),i+r.randint(1,5)); old="\n".join(parts[i:j])
    new="\n".join(r.choice(W)+f" n{k}" for k in range(r.randint(0,4)))
    if r.random()<.5 and j<len(parts): old+="\n"; new+="\n" if new or r.random()<.5 else ""
    kind=r.choice(["exact"]*3+["trail","indent","numbers"]); asked,wanted=old,new
    if kind=="trail": asked="\n".join(l+" " if l.strip() else l for l in old.split("\n"))
    if kind=="indent": asked="\n".join("    "+l if l.strip() else l for l in old.split("\n")); wanted="\n".join("    "+l if l.strip() else l for l in new.split("\n"))
    if kind=="numbers": asked="\n".join(f"{i+1+k}: {l}" for k,l in enumerate(old.split("\n")))
    if not old.strip() or old==new or asked==wanted: return kind+" skipped",[]
    before=p.read_bytes(); res=await EditTool().run({"file_path":"f.py","old_string":asked,"new_string":wanted},ctx); after=p.read_bytes()
    if res.is_error:
        if after!=before: bad.append("error, but the file changed")
        if kind=="exact" and text.count(old)==1: bad.append("exact and unique, refused")
        return kind+" refused",[(b,seed,kind,style,enc,res.content[:200],old,new,raw) for b in bad]
    dec=lambda b: b.decode(enc); norm=lambda s: s.replace("\r\n","\n")
    if before[:2]!=after[:2] and enc in("utf-16","utf-8-sig"): bad.append("BOM lost")
    got=dec(after)
    if text.count(old)==1:
        want=text.replace(old,new); a=text.index(old)
        if norm(got)!=want:
            loose=lambda s:"\n".join(x.rstrip(" ") for x in s.split("\n"))
            bad.append(kind+(": other whitespace" if loose(norm(got))==loose(want) else ": one newline more (meant)" if norm(got).replace("\n","")==want.replace("\n","") else ": wrong text"))
        head=raw[:len("".join(x+y for x,y in zip(parts[:i],ends[:i])))]
        if not got.startswith(head): bad.append("text or line endings before the block changed")
        tail="".join(x+y for x,y in zip(parts[j:],(ends+[""])[j:]))
        if not got.endswith(tail): bad.append("text or line endings behind the block changed")
        if "\r\n" in raw and style=="crlf" and "\n" in got.replace("\r\n",""): bad.append("LF in a CRLF file")
        if style=="lf" and "\r" in got: bad.append("CR in an LF file")
    return kind+" done",[(b,seed,kind,style,enc,res.content[:120],old,new,raw,got) for b in bad]
def main():
    T=collections.Counter(); K=collections.Counter(); ex={}; t=time.time(); s=int(sys.argv[1]); n=0
    while time.time()-t<45:
        root=Path(tempfile.mkdtemp(prefix="fe")); s+=1; n+=1
        try: k,b=asyncio.run(one(s,root))
        except Exception as e:
            import traceback; k,b="raised",[(repr(e)[:80],s,traceback.format_exc()[-300:])]
        finally: shutil.rmtree(root,ignore_errors=True)
        K[k]+=1
        for x in b: T[x[0]]+=1; ex.setdefault(x[0],x)
    print(n,dict(K))
    for k,c in T.most_common(): print(c,k); [print("     ",repr(v)[:260]) for v in ex[k][1:]]
main()
