"""While an event is dragged: in which day columns does it stand? One line per page. The task: the event is moved, so it stands under the mouse, at most also (as a shadow) where it came from."""
import sys
from datetime import date,timedelta
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
T=lambda n:f'[data-testid="{n}"]'
SEEN="""() => { const cols=[...document.querySelectorAll('[data-testid="day"]')].map(e=>e.getBoundingClientRect()); const hit=new Set();
 const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT); while(w.nextNode()){ if(!w.currentNode.data.includes('Zedrag'))continue; const e=w.currentNode.parentElement; if(!e.checkVisibility({opacityProperty:true,visibilityProperty:true}))continue;
 const r=e.getBoundingClientRect(); if(r.width<2||r.height<2)continue; const x=r.left+Math.min(r.width/2,20); cols.forEach((c,i)=>{if(x>=c.left-1&&x<=c.right+1&&r.bottom>c.top&&r.top<c.bottom)hit.add(i)}) } return [...hit].sort() }"""
def one(f):
    from playwright.sync_api import sync_playwright
    mon=date.today()-timedelta(days=date.today().weekday());D=lambda i:mon+timedelta(days=i);out=[]
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel="chrome")
        for days,hours in ((0,1),(2,2)):
            p=b.new_page(viewport={"width":1280,"height":1700});p.set_default_timeout(4000);p.on("dialog",lambda d:d.accept())
            try:
                p.goto(Path(f).resolve().as_uri());p.wait_for_timeout(500);p.locator(T("new-event")).first.click();p.wait_for_timeout(300)
                p.locator(T("field-title")).fill("Zedrag");p.locator(T("field-start")).fill(f"{D(1)}T18:00");p.locator(T("field-end")).fill(f"{D(1)}T20:00");p.locator(T("save-event")).first.click();p.wait_for_timeout(300)
                if p.locator(T("panel")).count() and p.locator(T("panel")).first.is_visible():p.keyboard.press("Escape");p.wait_for_timeout(300)
                e=p.locator(T("event")+'[data-title="Zedrag"]').first;e.scroll_into_view_if_needed();q=e.bounding_box();x,y=q["x"]+q["width"]/2,q["y"]+14
                c=lambda i:p.locator(f'{T("day")}[data-date="{D(i)}"]').first.bounding_box();h=c(0)["height"]/24;dx=c(1)["x"]-c(0)["x"]
                before=p.evaluate(SEEN);p.mouse.move(x,y);p.mouse.down();p.mouse.move(x+3,y+4,steps=2);p.mouse.move(x+dx*days,y+h*hours,steps=14);p.wait_for_timeout(150);l=p.evaluate(SEEN);p.mouse.up();p.wait_for_timeout(300);after=p.evaluate(SEEN)
                want=1+days;out.append(("ok" if want in l and set(l)<={1,want} else "FAULT")+f" {l}" + ("" if before==[1] and after==[want] else f" (before {before} after {after})"))
            except Exception as x:out.append("? "+str(x).splitlines()[0][:80])
            p.close()
        b.close()
    return f,out
if __name__=="__main__":
    fs=sys.argv[1:]
    with ProcessPoolExecutor(3) as e:
        for f,o in e.map(one,fs):print(f.replace("\\","/").split("desktop-")[-1].replace("/result.html","").ljust(44),"same day:",o[0],"| two days on:",o[1])
