import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(channel="chrome"); p=b.new_page(viewport={"width":1280,"height":800}); p.goto(Path(sys.argv[1]).resolve().as_uri()); p.wait_for_timeout(800)
    G=lambda: p.evaluate("()=>{const g=window.game;return {bx:g.ball.x,by:g.ball.y,cx:g.cup.x,cy:g.cup.y,moving:g.moving,hole:g.hole,strokes:g.strokes,total:g.total}}")
    k=1.0  # drag px per px of distance, learned from each shot
    for n in range(14):
        for _ in range(100):
            s=G()
            if not s["moving"]: break
            p.wait_for_timeout(80)
        d=((s["cx"]-s["bx"])**2+(s["cy"]-s["by"])**2)**.5; w=max(6,min(d*k,200)); ux,uy=(s["cx"]-s["bx"])/max(d,1),(s["cy"]-s["by"])/max(d,1)
        p.mouse.move(s["bx"],s["by"]); p.mouse.down(); p.mouse.move(s["bx"]-ux*w,s["by"]-uy*w,steps=6); p.mouse.up(); p.wait_for_timeout(200)
        for _ in range(100):
            z=G()
            if not z["moving"]: break
            p.wait_for_timeout(80)
        went=((z["bx"]-s["bx"])**2+(z["by"]-s["by"])**2)**.5; print(n+1,"dist %.0f drag %.0f went %.0f"%(d,w,went),"hole",z["hole"],"strokes",z["strokes"])
        near=((z["bx"]-z["cx"])**2+(z["by"]-z["cy"])**2)**.5
        if near<14 or z["hole"]==2: p.wait_for_timeout(3500); z=G(); print("  after 3.5 s hole",z["hole"],"strokes",z["strokes"],"total",z["total"])
        if z["hole"]==2: break
        if went>5: k=min(max(k*(d/went)**.6,.05),3)
    b.close()
