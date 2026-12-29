"""Random answers through the chat's markdown and wrapping: no exception, no letter lost, no row too wide."""
import random,re,sys,time,collections,traceback
from karox6.tui_markdown import Markdown
from karox6.tui_text import Palette,cell_width,clip_cells,_plain_text,_glyphs
from karox6.tui_wrap import wrap_plain,wrap_runs_detailed
W=["слово","word","**bold**","*it","`code`","`","|","| a | b |","|---|---|","|:-:|","# H","- ","  * ","1. ","> ","```","```py","~~~","[x](http://a.b/c_d_e)","https://x.y/a_b_c?d=1&e=2","👋🏽","漢字漢字","\t","  ","\\*","$x_1$","<b>","&amp;","***","---","x"*140,"é́","\u200b","a\u2028b","\x1b[31mred","\\|","__init__","snake_case_name","_u_","\r"]
def text(r): return "\n".join(r.choice([""," "]).join(r.choices(W,k=r.randint(0,8))) for _ in range(r.randint(1,9)))+r.choice(["","\n"])
ansi=re.compile(r"\x1b\[[0-9;]*m"); letters=lambda s: collections.Counter(c for c in ansi.sub("",s) if c.isalnum())
C=collections.Counter(); ex={}; t=time.time(); s=int(sys.argv[1]); n=0
def bad(k,*v): C[k]+=1; ex.setdefault(k,(s,)+v)
while time.time()-t<35:
    s+=1; n+=1; r=random.Random(s); x=text(r); w=r.choice([40,80,120])
    try:
        g=_glyphs(r.choice(["utf-8","cp1251"])); p=Palette(True); whole=Markdown(p,g,lambda: w); a=whole.feed(x)+whole.flush()
        m=Markdown(p,g,lambda: w); b=""; q=x
        while q: k=r.randint(1,12); b+=m.feed(q[:k]); m.partial(); q=q[k:]
        b+=m.flush()
        if a!=b: bad("streamed differs from whole",x,a[-200:],b[-200:])
        lost=letters(x.replace("\x1b[31m",""))-letters(a)
        fence=re.sub(r"(?m)^\s*(```|~~~).*$","",x); lost=letters(fence.replace("\x1b[31m",""))-letters(a)
        if lost and "&amp;" not in x: bad("letters lost",x,a,dict(lost))
        line=x.split("\n")[0].replace("\x1b[31m","").replace("\r","")
        rows=wrap_plain(line,w); 
        if letters("".join(rows))!=letters(line): bad("wrap lost letters",line,w,rows)
        if w>2 and any(cell_width(row)>w for row in rows): bad("row too wide",line,w,[row for row in rows if cell_width(row)>w])
        rows,j=wrap_runs_detailed([("",line)],w)
        if "".join(b+"".join(q for _,q in a) for a,b in zip(rows,j)).rstrip()!=line.rstrip(): bad("rows and joins do not give the line back",line,w,rows,j)
        if cell_width(clip_cells(line,w))>w: bad("clip too wide",line,w)
    except Exception as e: bad("raised "+repr(e)[:80],x,w,traceback.format_exc()[-400:])
print(n,"texts")
for k,c in C.most_common(): print(c,k); print("    ",repr(ex[k])[:900])
