"""The pack exactly as the product makes it: python pack4.py DIR (issue.md, prior.diff, src)."""
import subprocess as sp, sys, time, pathlib, shutil
from karox6.core import review as R
from karox6.tools.baseline import Baseline
d=pathlib.Path(sys.argv[1]).resolve(); w=d/'repo'; shutil.rmtree(w,ignore_errors=True); w.mkdir()
url,rev=(d/'src').read_text().split()
def g(*a): sp.run(['git',*a],cwd=w,check=True,capture_output=True)
g('init','-q'); g('fetch','-q','--depth=1',url,rev); g('checkout','-q','-B','b','FETCH_HEAD')
g('apply','--whitespace=nowarn','--exclude=*package-lock.json',str(d/'prior.diff'))
class B: pass
b=B(); b.root=w; b.rev=rev; b.untracked=()
t=time.time(); text=R._pack(b,{},time.monotonic()+30,set()); s=time.time()-t
(d/'request.md').write_text(R._task([(d/'issue.md').read_text('utf8')])+'\n\n# The code\n\n'+text,'utf8')
print(d.name,len(text),round(s,2),'EMPTY' if not text else ''); shutil.rmtree(w)
