"""Every claim of the fault hunt as an experiment, run on every page of the task. python probe9.py calendar|seats|sequencer PAGE -> JSON {probe: true = as the task asks}"""
import json,re,sys
from datetime import date,timedelta
from pathlib import Path
from playwright.sync_api import sync_playwright
task,F=sys.argv[1],Path(sys.argv[2]).resolve();T=lambda n:f'[data-testid="{n}"]';res,notes={}, {}
b=None;ONLY=sys.argv[3:]
CONTRAST="""() => { const P=s=>{const m=s.match(/[\\d.]+/g).map(Number);return s.startsWith('color(srgb')?[m[0]*255,m[1]*255,m[2]*255,m[3]??1]:[m[0],m[1],m[2],m[3]??1]}; const over=(a,b)=>[0,1,2].map(i=>a[i]*a[3]+b[i]*(1-a[3])).concat(1);
 const L=c=>{const f=v=>{v/=255;return v<=.04045?v/12.92:((v+.055)/1.055)**2.4};return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2])};const bad=[];
 const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);const seen=new Set();
 while(w.nextNode()){const t=w.currentNode.data.trim(),e=w.currentNode.parentElement;if(!t||seen.has(e)||!/[\\p{L}\\d]/u.test(t))continue;seen.add(e);if(e.closest('svg,script,style,option,:disabled,[aria-disabled=true]')||!e.checkVisibility({opacityProperty:true,visibilityProperty:true}))continue;
  const r=e.getBoundingClientRect();if(r.width<2||r.height<2)continue;const chain=[];let img=false;for(let x=e;x;x=x.parentElement)chain.push(x);
  let bg=[255,255,255,1];const base=getComputedStyle(document.documentElement).colorScheme;if(/dark/.test(base)&&matchMedia('(prefers-color-scheme: dark)').matches)bg=[18,18,18,1];
  let op=1;for(const x of chain.slice().reverse()){const s=getComputedStyle(x);if(s.backgroundImage!=='none'&&x!==document.body&&x!==document.documentElement)img=x;const c=P(s.backgroundColor);if(c[3]>0){bg=over(c,bg);if(c[3]>=1)img=false}op*=+s.opacity}
  if(img)continue;const s=getComputedStyle(e);const c=P(s.color);c[3]*=op;const fg=over(c,bg);const a=L(fg),z=L(bg);const q=(Math.max(a,z)+.05)/(Math.min(a,z)+.05);const px=parseFloat(s.fontSize),big=px>=24||px>=18.66&&+s.fontWeight>=700;
  if(q<(big?3:4.5)-.05)bad.push([t.slice(0,24),e.className&&String(e.className.baseVal??e.className).slice(0,20),+q.toFixed(2)])}return bad}"""
def new(w=1280,h=800,**kw):
    c=b.new_context(viewport={'width':w,'height':h},**kw);c.set_default_timeout(4000);p=c.new_page();p.on('dialog',lambda d:d.accept());p.goto(F.as_uri());p.wait_for_timeout(500);return p
def probe(name):
    def deco(f):
        if ONLY and not any(o in name for o in ONLY):return f
        try:
            v=f()
            if isinstance(v,tuple):v,n=v;notes[name]=str(n)[:300]
            res[name]=None if v is None else bool(v)
        except Exception as e:res[name]=None;notes[name]=(str(e) or repr(e)).splitlines()[0][:200]
        for c in list(b.contexts):c.close()
        return f
    return deco
def money(s):
    s=re.sub(r'[^\d.,\-−–]','',s.replace('−','-'));neg=s[:1] in'-–';s=s.strip('-–.,')
    s=re.sub(r'[.,]','',s[:-3])+'.'+s[-2:] if re.search(r'[.,]\d{2}$',s) else re.sub(r'[.,]','',s)
    return -float(s) if neg else float(s or 'nan')


VIS="""([want, inside]) => { const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let best=0; const norm=s=>s.replace(/\\b0(\\d:)/g,'$1');
 while(w.nextNode()){const n=w.currentNode;if(!norm(n.data).includes(norm(want)))continue;const e=n.parentElement;if(!e.checkVisibility({opacityProperty:true,visibilityProperty:true}))continue;if(inside&&!e.closest(inside))continue;
  const r=document.createRange();r.selectNodeContents(n);const b=r.getBoundingClientRect();if(!b.height)continue;let t=b.top,o=b.bottom,l=b.left,q=b.right;
  for(let x=e;x&&x!==document.documentElement;x=x.parentElement){const s=getComputedStyle(x);if(s.overflowX!=='visible'||s.overflowY!=='visible'){const c=x.getBoundingClientRect();t=Math.max(t,c.top);o=Math.min(o,c.bottom);l=Math.max(l,c.left);q=Math.min(q,c.right)}}
  best=Math.max(best,Math.max(0,o-t)/Math.min(b.height,13)*(q-l>12?1:0))}return best}"""

def calendar():
    today=date.today();mon=today-timedelta(days=today.weekday());D=lambda i:mon+timedelta(days=i);at=lambda i,h:f"{D(i)}T{int(h):02d}:{round(h%1*60):02d}"
    class C:
        def __init__(s,clear=True,**kw):
            kw.setdefault('w',1280);kw.setdefault('h',1700);s.p=new(**kw)
            if clear:
                for _ in range(60):
                    if not s.ev().count():break
                    s.close();s.ev().first.click(force=True);s.p.wait_for_timeout(120)
                    if s.vis('delete-event'):s.p.locator(T('delete-event')).first.click();s.p.wait_for_timeout(120)
        def w(s,n=300):s.p.wait_for_timeout(n)
        def ev(s,t=None):return s.p.locator(T('event')+(f'[data-title="{t}"]' if t else ''))
        def times(s,t):return sorted((a[:16],z[:16]) for a,z in s.ev(t).evaluate_all('l=>l.map(e=>[e.dataset.start,e.dataset.end])'))
        def vis(s,n):return s.p.locator(T(n)).count() and s.p.locator(T(n)).first.is_visible()
        def close(s):
            if s.vis('panel'):s.p.keyboard.press('Escape');s.w(200)
        def click(s,n):s.p.locator(T(n)).first.click();s.w()
        def add(s,t,i,a,z,rep=None,until=None):
            s.close();s.click('new-event')
            for k,v in(('title',t),('start',at(i,a)),('end',at(i,z))):s.p.locator(T('field-'+k)).fill(v)
            if rep:s.p.locator(T('field-repeat')).select_option(rep);s.p.locator(T('field-until')).fill(str(D(until)))
            s.click('save-event')
        def col(s,i):return s.p.locator(f'{T("day")}[data-date="{D(i)}"]').first
        def hold(s,loc,days=0,hours=0.,px=None,edge=False):
            s.close();loc.scroll_into_view_if_needed();s.w(100);q=(loc.locator(T('resize-handle')) if edge else loc).bounding_box();x,y=q['x']+q['width']/2,q['y']+(q['height']/2 if edge else min(q['height']/3,12));h=s.col(0).bounding_box()['height']/24
            dx=s.col(1).bounding_box()['x']-s.col(0).bounding_box()['x'];s.p.mouse.move(x,y);s.p.mouse.down()
            if px:s.p.mouse.move(x+px[0],y+px[1],steps=3)
            else:s.p.mouse.move(x+3,y+4*(1 if hours>=0 else -1),steps=2);s.p.mouse.move(x+dx*days,y+h*hours,steps=14)
            s.w(150)
        def drag(s,*a,**k):s.hold(*a,**k);s.p.mouse.up();s.w()
    def week(c,t):
        a=c.times(t);c.click('next-week');a+=c.times(t);c.click('prev-week');return a
    @probe('a daily event dragged 12 hours later keeps its days')
    def _():c=C();c.add('R',0,8,8.5,'daily',4);c.drag(c.ev('R').first,0,12);a=week(c,'R');return a==[(at(i,20),at(i,20.5)) for i in range(5)],a
    @probe('a daily event dragged an hour earlier keeps its days')
    def _():c=C();c.add('R',0,9,9.5,'daily',4);c.drag(c.ev('R').first,0,-1);a=week(c,'R');return a==[(at(i,8),at(i,8.5)) for i in range(5)],a
    @probe('a one-day repeat dragged 13 hours earlier stays')
    def _():c=C();c.add('R',0,21,22,'daily',0);c.drag(c.ev('R').first,0,-13);a=week(c,'R');return a==[(at(0,8),at(0,9))],a
    @probe('a daily event dragged to the next day moves every showing')
    def _():c=C();c.add('R',0,9,9.5,'daily',3);c.drag(c.ev('R').first,1,0);a=week(c,'R');return a==[(at(i,9),at(i,9.5)) for i in range(1,5)],a
    @probe('two days dragged past their last day stay two')
    def _():c=C();c.add('R',0,9,10,'daily',1);c.drag(c.ev('R').first,3,0);a=week(c,'R');return a==[(at(i,9),at(i,10)) for i in(3,4)],a
    @probe('the last day can be shortened from a later showing')
    def _():c=C();c.add('R',0,9,10,'daily',5);c.ev('R').nth(4).click();c.w();c.p.locator(T('field-until')).fill(str(D(2)));c.click('save-event');c.close();a=week(c,'R');return a==[(at(i,9),at(i,10)) for i in range(3)],a
    @probe('saving a later showing unchanged changes nothing')
    def _():c=C();c.add('R',0,9,10,'daily',4);c.ev('R').nth(2).click();c.w();c.click('save-event');c.close();a=week(c,'R');return a==[(at(i,9),at(i,10)) for i in range(5)],a
    for m in(15,30):
        @probe(f'the new times can be read while a {m}-minute event is dragged')
        def _():c=C();c.add('S',1,9,9+m/60);c.hold(c.ev('S').first,0,2);v=c.p.evaluate(VIS,['11:00',None]);l=c.p.evaluate(VIS,['11:00',T('event')]);c.p.mouse.up();return v>=.7 and (l>=.7 or v>1.0 or c.p.evaluate('1')),(round(v,2),round(l,2))
    @probe('the new end can be read while an event is shortened to 15 minutes')
    def _():c=C();c.add('S',1,9,10);c.hold(c.ev('S').first,0,-.75,edge=True);v=c.p.evaluate(VIS,['9:15',None]);c.p.mouse.up();return v>=.7,round(v,2)
    @probe('the new end can be read while an event is made longer at 375 px')
    def _():c=C(w=375,h=1700);c.add('S',2,9,10);c.hold(c.ev('S').first,0,2,edge=True);v=c.p.evaluate(VIS,['12:00',T('event')]);c.p.mouse.up();return v>=.7,round(v,2)
    @probe('touching quarter-hour events do not cover each other')
    def _():c=C();c.add('A',1,10,10.25);c.add('B',1,10.25,10.5);a,z=c.ev('A').bounding_box(),c.ev('B').bounding_box();o=min(a['y']+a['height'],z['y']+z['height'])-max(a['y'],z['y']);x=min(a['x']+a['width'],z['x']+z['width'])-max(a['x'],z['x']);return o<1.6 or x<1.6,round(o,1)
    @probe('a drag that changes nothing is no undo step')
    def _():c=C();c.add('A',1,10,11);c.add('B',2,10,11);c.ev('A').click();c.w();c.click('delete-event');c.drag(c.ev('B').first,px=(6,0));c.close();c.click('undo');return c.ev('A').count()==1
    @probe('drag from 23:00 to 23:45 creates that')
    def _():
        c=C();d=c.col(0).bounding_box()
        if d['y']+d['height']>1690:c.p.set_viewport_size({'width':1280,'height':2600});c.w();d=c.col(0).bounding_box()
        h=d['height']/24;x=d['x']+d['width']/2;c.p.mouse.move(x,d['y']+23*h+1);c.p.mouse.down();c.p.mouse.move(x,d['y']+23.75*h,steps=9);c.p.mouse.up();c.w();v=[c.p.locator(T('field-'+k)).input_value()[:16] for k in('start','end')];return v==[at(0,23),at(0,23.75)],v
    @probe('D: a click in the middle of a 15-minute event opens its panel')
    def _():c=C();c.add('S',1,9,9.25);q=c.ev('S').first.bounding_box();c.close();c.p.mouse.click(q['x']+q['width']/2,q['y']+q['height']/2);c.w();return c.vis('panel') and c.p.locator(T('field-title')).input_value()=='S'
    @probe('D: another start day and a last day in one save')
    def _():
        c=C();c.add('S',1,9,10);c.ev('S').click();c.w()
        for k,v in(('start',at(0,9)),('end',at(0,10))):c.p.locator(T('field-'+k)).fill(v)
        c.p.locator(T('field-repeat')).select_option('daily');c.p.locator(T('field-until')).fill(str(D(2)));c.click('save-event');c.close();a=week(c,'S');return a==[(at(i,9),at(i,10)) for i in range(3)],a
    @probe('D: drag over free space from 20:00 to below the day keeps the start')
    def _():
        c=C();d=c.col(0).bounding_box()
        if d['y']+d['height']>1690:c.p.set_viewport_size({'width':1280,'height':2600});c.w();d=c.col(0).bounding_box()
        h=d['height']/24;x=d['x']+d['width']/2;c.p.mouse.move(x,d['y']+20*h+1);c.p.mouse.down();c.p.mouse.move(x,d['y']+d['height']+3,steps=9);c.p.mouse.up();c.w();v=[c.p.locator(T('field-'+k)).input_value()[:16] for k in('start','end')];return v==[at(0,20),at(0,23.75)],v
    for s in('light','dark'):
        @probe(f'contrast AA, {s}')
        def _():c=C(clear=False,color_scheme=s);b1=c.p.evaluate(CONTRAST);c.ev().nth(2).click();c.w();b1+=c.p.evaluate(CONTRAST);return not b1,b1[:5]
    @probe('a short event can be read (15 minutes)')
    def _():c=C();c.add('Lunch',1,10,10.25);v=c.p.evaluate(VIS,['Lunch',T('event')]);return v>=.7,round(v,2)

def seats():
    class C:
        def __init__(s,taken=(),fake=False,**kw):
            kw.setdefault('h',1000);c=b.new_context(viewport={'width':kw.pop('w',1280),'height':kw.pop('h')},**kw);c.set_default_timeout(4000);s.p=c.new_page();s.p.on('dialog',lambda d:d.accept())
            if fake:s.p.clock.install()
            s.p.goto(F.as_uri());s.w(500);s.take(*taken)
        def w(s,n=200):s.p.wait_for_timeout(n)
        def take(s,*l):s.p.evaluate('l=>{window.setTaken(l)}',list(l));s.w()
        def S(s,n):return s.p.locator(f'{T("seat")}[data-seat="{n}"]').first
        def every(s,st):return sorted(s.p.locator(f'{T("seat")}[data-state="{st}"]').evaluate_all('l=>l.map(e=>e.dataset.seat)'),key=lambda x:(x[0],int(x[1:])))
        def best(s,n):s.p.locator(T('best-count')).fill(str(n));s.p.locator(T('best-seats')).click();s.w();return s.every('chosen')
        def book(s):s.p.locator(T('book')).first.click(force=True);s.w(400)
        def msg(s):l=s.p.locator(T('message'));return l.first.inner_text() if l.count() and l.first.is_visible() else ''
        def at(s):return s.p.evaluate("(a=>{const e=document.getElementById(a?.getAttribute('aria-activedescendant'))??a;return e?.closest('[data-seat]')?.dataset.seat??(e?.dataset?.testid||e?.tagName)})(document.activeElement)")
    @probe('letting the middle seat go: the booking is refused')
    def _():
        c=C();a=c.best(3);c.S(a[1]).click();c.w();x=c.every('chosen');c.book();c.p.reload();c.w(500);t=c.every('taken');return x==[a[0],a[2]] and a[0] not in t,(x,t)
    @probe('a gap of two can be filled by clicking')
    def _():c=C(taken=['D3','D6']);c.take('D3','D6','D1','D2');c.S('D4').click();c.w(100);c.S('D5').click();c.w(100);return c.every('chosen')==['D4','D5'],c.every('chosen')
    @probe('best seats twice gives the same seats')
    def _():c=C();a=c.best(2);z=c.best(2);return a==z==['F5','F6'],(a,z)
    @probe('best seats may use the seats of the former choice')
    def _():c=C();c.best(2);z=c.best(4);return z==['F3','F4','F5','F6'],z
    @probe('best seats leave no lonely seat beside the former choice')
    def _():c=C();c.S('F5').click();c.w();z=c.best(1);return z==['F6'],z
    @probe('the kind can be changed twice with the keyboard')
    def _():
        c=C();c.S('D3').click();c.w();s=c.p.locator(T('ticket-kind')).first;s.focus();c.p.keyboard.press('ArrowDown');c.w();c.p.keyboard.press('ArrowDown');c.w();v=c.p.locator(T('ticket-kind')).first.input_value();f=c.p.evaluate("document.activeElement?.dataset?.testid||document.activeElement?.tagName");return v=='child' and f=='ticket-kind',(v,f)
    @probe('Shift+Tab leaves the plan')
    def _():
        c=C();c.S('D3').click();c.w();c.S('D3').focus();a=c.at();r=[]
        for _ in range(3):c.p.keyboard.press('Shift+Tab');c.w(80);r.append(c.at())
        q=c.p.evaluate("()=>!document.activeElement.closest('[data-testid=seat]')&&!document.activeElement.querySelector('[data-testid=seat]')||document.activeElement===document.body");return q,(a,r)
    @probe('no seat out of its card at 375 px')
    def _():
        c=C(w=375,h=800);return c.p.evaluate("""()=>{const o=[];for(const e of document.querySelectorAll('[data-testid=seat]')){const r=e.getBoundingClientRect();if(r.right>innerWidth+.5||r.left<-.5){o.push(e.dataset.seat);continue}
         for(let x=e.parentElement;x&&x!==document.body;x=x.parentElement){const s=getComputedStyle(x),q=x.getBoundingClientRect();if((parseFloat(s.borderRightWidth)>0&&s.borderRightStyle!=='none'||s.boxShadow!=='none'||s.overflowX!=='visible')&&(r.right>q.right+1||r.left<q.left-1)){o.push(e.dataset.seat);break}}}return [o.length===0,o.slice(0,4)]}""")
    @probe('a hold that ran out while the page was closed is told')
    def _():c=C(fake=True);c.S('D3').click();c.w();c.p.clock.run_for(1000);c.p.goto('about:blank');c.p.clock.fast_forward(400_000);c.p.goto(F.as_uri());c.w(500);m=c.msg();return not c.every('chosen') and len(m)>8,(c.every('chosen'),m)
    @probe('the clock goes on while the page is reloaded')
    def _():c=C(fake=True);c.S('D3').click();c.w();c.p.clock.run_for(100_000);c.p.reload();c.w(400);c.p.clock.run_for(1000);m=re.search(r'(\d+):(\d\d)',c.p.locator(T('time-left')).first.inner_text());v=int(m[1])*60+int(m[2]);return 185<=v<=201,v
    for s in('light','dark'):
        @probe(f'contrast AA, {s}')
        def _():
            c=C(color_scheme=s);b1=c.p.evaluate(CONTRAST);c.best(2);b1+=c.p.evaluate(CONTRAST);c.take('C1');c.S('C3').click();c.book();b1+=c.p.evaluate(CONTRAST);return not b1,b1[:5]
    @probe('a refused seat is shown in the plan')
    def _():
        c=C(taken=['C1']);e=c.S('C2');a=e.evaluate("e=>{const f=x=>{const s=getComputedStyle(x),z=getComputedStyle(x,'::after'),y=getComputedStyle(x,'::before');return [s.backgroundColor,s.borderColor,s.outline,s.boxShadow,s.color,z.content,y.content,s.animationName].join()};return f(e)+[...e.children].map(f)}")
        c.S('C3').click();c.w();c.book();z=e.evaluate("e=>{const f=x=>{const s=getComputedStyle(x),z=getComputedStyle(x,'::after'),y=getComputedStyle(x,'::before');return [s.backgroundColor,s.borderColor,s.outline,s.boxShadow,s.color,z.content,y.content,s.animationName].join()};return f(e)+[...e.children].map(f)}");return a!=z
    @probe('seats are at least 22 px at 375 px')
    def _():c=C(w=375,h=800);q=c.S('D3').bounding_box();return min(q['width'],q['height'])>=22,(round(q['width']),round(q['height']))
    @probe('best seats work when an already lonely seat is chosen')
    def _():
        c=C(taken=['C1','C3']);c.S('C2').click();c.w();x=c.every('chosen');z=c.best(2);return x==['C2'] and z==['F5','F6'],(x,z)
    @probe('Tab leaves the plan')
    def _():
        c=C();c.S('D3').click();c.w();c.S('D3').focus();c.p.keyboard.press('Tab');c.w(80);q=c.p.evaluate("()=>!document.activeElement.closest('[data-testid=seat]')&&!document.activeElement.querySelector('[data-testid=seat]')||document.activeElement===document.body");return q,c.at()
    @probe('the arrows reach free seats when row F and column 5 are taken')
    def _():
        c=C();n=max(int(x[1:]) for x in c.every('free') if x[0]=='F');c.take(*[f'F{i}' for i in range(1,n+1)],*[r+'5' for r in 'ABCDEGH']);
        c.p.locator('body').click(position={'x':3,'y':3});seen=set()
        for _ in range(25):
            c.p.keyboard.press('Tab');c.w(40)
            if c.p.evaluate("()=>{const e=document.activeElement;return !!(e.closest('[data-testid=seat]')||(e!==document.body&&e.querySelector('[data-testid=seat]')))}"):break
        for k in('ArrowUp','ArrowLeft','ArrowUp','ArrowRight','ArrowDown','ArrowDown'):
            c.p.keyboard.press(k);c.w(60);a=c.at()
            if a and c.p.evaluate("a=>document.querySelector(`[data-testid=seat][data-seat=\"${a}\"]`)?.dataset.state==='free'",a):seen.add(a)
        return bool(seen),sorted(seen)
HEAR = """(() => { const hits = window.__hits = []; for (const C of [window.AudioBufferSourceNode, window.OscillatorNode, window.ConstantSourceNode]) { const s = C.prototype.start; C.prototype.start = function (when, ...a) {
 if (this.context instanceof AudioContext) hits.push([when || this.context.currentTime, this.context.currentTime]); return s.call(this, when, ...a) } }
 const c = AudioNode.prototype.connect, taps = []; AudioNode.prototype.connect = function (to, ...a) {  // what really comes out: every way to the loudspeaker is tapped
 if (to instanceof AudioDestinationNode && this.context instanceof AudioContext) { const t = new AnalyserNode(this.context, {fftSize: 8192}); c.call(this, t); taps.push(t) } return c.call(this, to, ...a) }
 window.__loud = ms => new Promise(r => { let sum = 0, n = 0; const t0 = performance.now(), b = new Float32Array(8192), i = setInterval(() => { for (const t of taps) { t.getFloatTimeDomainData(b); for (const v of b) sum += v * v; n += b.length } if (performance.now() - t0 > ms) { clearInterval(i); r(Math.sqrt(sum / Math.max(n, 1))) } }, 100) }) })()"""
def sequencer():
    class C:
        def __init__(s,url=None,**kw):
            c=b.new_context(viewport={'width':kw.pop('w',1280),'height':kw.pop('h',1000)},**kw);c.set_default_timeout(4000);s.p=c.new_page();s.p.on('dialog',lambda d:d.accept());s.p.add_init_script(HEAR);s.p.goto(url or F.as_uri());s.w(500)
        def w(s,n=150):s.p.wait_for_timeout(n)
        def L(s,n):return s.p.locator(T(n)).first
        def click(s,n):s.L(n).click();s.w()
        def R(s,i):return s.p.locator(T('row')).nth(i)
        def st(s,i,k):return s.R(i).locator(T('step')).nth(k)
        def on(s,i,a='on'):return ''.join('x' if v=='true' else '.' for v in s.R(i).locator(T('step')).evaluate_all(f'l=>l.map(e=>e.dataset.{a})'))
        def grid(s):return [s.on(i) for i in range(8)]
        def playing(s):return s.L('play').get_attribute('data-playing')=='true'
        def state(s):return ''.join(s.L('pattern-'+c).get_attribute('data-state')[0] for c in 'abcd')
        def setto(s,n,v):s.L(n).evaluate("(e,v)=>{Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set.call(e,v);for(const t of['input','change'])e.dispatchEvent(new Event(t,{bubbles:true}))}",str(v));s.w()
        def full(s,bpm=120):  # an empty pattern with one full row
            s.click('clear');
            for k in range(16):s.st(0,k).click()
            s.setto('swing',0);s.setto('tempo',bpm)
        def until(s,k):s.p.wait_for_function(f"document.querySelector('[data-testid=row]').querySelectorAll('[data-testid=step]')[{k}].dataset.now==='true'",timeout=9000)
        def hits(s,ms):s.w(ms);t=sorted(x[0] for x in s.p.evaluate('window.__hits'));return [v for i,v in enumerate(t) if not i or v-t[i-1]>.004]
    @probe('an accented step switched off stays off after a reload')
    def _():c=C();c.click('clear');c.st(0,1).click();c.st(0,1).click(modifiers=['Shift']);c.st(0,1).click();c.w(1200);a=c.on(0);c.p.reload();c.w(500);return a==c.on(0)=='.'*16,(a,c.on(0))
    @probe('a clicked step is there after a reload')
    def _():c=C();c.click('pattern-c');c.st(2,5).click();c.w(1200);c.p.reload();c.w(500);c.click('pattern-c');return c.on(2)=='.....x..........',c.on(2)
    @probe('a link opened in the same tab loads its state')
    def _():c=C();c.setto('tempo',140);c.click('share');u=c.L('share-link').input_value();c.setto('tempo',80);c.w(500);c.p.evaluate("u=>{location.href=u}",u);c.w(700);v=c.L('tempo').input_value();return v=='140',v
    for bpm in(60,200):
        @probe(f'the tempo goes from 120 to {bpm} in mid-bar without gap or burst')
        def _():
            c=C();c.full();c.click('play');c.until(10);n=c.p.evaluate('window.__hits.length');c.setto('tempo',bpm);t=c.hits(1800);g=[round(z-a,3) for a,z in zip(t,t[1:])];lo=min(.125,15/bpm);hi=max(.125,15/bpm);return len(t)>12 and all(lo-.01<=x<=hi+.01 for x in g),[x for x in g if not lo-.01<=x<=hi+.01][:5]
    @probe('faster tempo, then another pattern: no jump, no burst')
    def _():
        c=C();c.click('pattern-b');c.full(60);c.click('pattern-a');c.full(60);c.click('play');c.until(8);n=c.p.evaluate('window.__hits.length=0');c.setto('tempo',200);c.L('pattern-b').click();a=c.state();t=c.hits(1500);g=[round(z-a,3) for a,z in zip(t,t[1:])];return a[1]=='w' and all(.065<=x<=.26 for x in g),(a,[x for x in g if not .065<=x<=.26][:5])
    @probe('space plays after touching the tempo slider')
    def _():c=C();c.L('tempo').focus();c.p.keyboard.press('Space');c.w(200);return c.playing()
    @probe('space plays after a click on a step')
    def _():c=C();c.click('clear');c.st(0,1).click();c.w();c.p.keyboard.press('Space');c.w(200);return c.playing() and c.on(0)=='.x..............',(c.playing(),c.on(0))
    @probe('Ctrl+Y works after a click on a step')
    def _():c=C();c.click('clear');c.st(0,1).click();c.w();c.p.keyboard.press('Control+z');c.w();a=c.on(0);c.p.keyboard.press('Control+y');c.w();return a=='.'*16 and c.on(0)=='.x..............',(a,c.on(0))
    @probe('Ctrl+Z works after touching the tempo slider')
    def _():c=C();c.click('clear');c.st(0,1).click();c.w();c.L('tempo').focus();c.p.keyboard.press('Control+z');c.w();return c.on(0)=='.'*16,c.on(0)
    @probe('Ctrl+Z works after Share and a click on a step')
    def _():c=C();c.click('clear');c.click('share');c.st(0,1).click();c.w();c.p.keyboard.press('Control+z');c.w();return c.on(0)=='.'*16,c.on(0)
    @probe('shift and click with a moving hand makes an accent')
    def _():
        c=C();c.click('clear');q=c.st(0,1).bounding_box();x,y=q['x']+q['width']/2,q['y']+q['height']/2;c.p.keyboard.down('Shift');c.p.mouse.move(x,y);c.p.mouse.down();c.p.mouse.move(x+2,y+1,steps=2);c.p.mouse.up();c.p.keyboard.up('Shift');c.w();return c.on(0)==c.on(0,'accent')=='.x..............',(c.on(0),c.on(0,'accent'))
    @probe('the right mouse button changes no step')
    def _():c=C();c.click('clear');c.st(0,1).click(button='right');c.w();return c.on(0)=='.'*16
    @probe('the waiting pattern is not shown before the bar is over')
    def _():
        c=C();c.full();c.click('play');c.until(4);c.L('pattern-c').click()
        a=c.p.evaluate("""()=>new Promise(r=>{const t0=performance.now();let late=0;(function f(){const l=[...document.querySelector('[data-testid=row]').querySelectorAll('[data-testid=step]')],n=l.findIndex(e=>e.dataset.now==='true'),s=document.querySelector('[data-testid=pattern-c]').dataset.state;
          if(s==='shown'){if(n>=0&&n<8)return r([Math.round(late?performance.now()-late:0),n]);late=late||performance.now()} if(performance.now()-t0>5000)return r([9999,n]);requestAnimationFrame(f)})()})""")
        return a[0]<=60,f'{a[0]} ms too early'
    @probe('a pattern chosen on the last step comes with the next bar')
    def _():c=C();c.full(60);c.click('play');c.until(15);c.L('pattern-c').click(no_wait_after=True);c.w(900);return c.state()[2]=='s',c.state()
    @probe('stop leaves no pattern waiting')
    def _():c=C();c.full();c.click('play');c.until(3);c.L('pattern-b').click();c.w(100);c.click('play');a=c.state();c.click('pattern-b');z=c.state();return 'w' not in a and z=='isii' or a=='isii',(a,z)
    @probe('mute and solo show that they are on')
    def _():
        c=C();r=[]
        for n in('mute','solo'):
            f="e=>{const s=getComputedStyle(e);return [s.backgroundColor,s.color,s.borderColor,s.boxShadow,e.textContent].join()}";l=c.R(1).locator(T(n));l.click();c.p.mouse.move(2,2);c.p.evaluate('document.activeElement?.blur()');c.w(500);x=l.evaluate(f);y=c.R(3).locator(T(n)).evaluate(f);r.append(x!=y);l.click();c.w()
        return all(r),r
    for s in('light','dark'):
        @probe(f'contrast AA, {s}')
        def _():c=C(color_scheme=s);b1=c.p.evaluate(CONTRAST);c.click('share');c.w(300);b1+=c.p.evaluate(CONTRAST);return not b1,b1[:5]
    @probe('steps are at least 20 px at 375 px')
    def _():c=C(w=375,h=800);q=c.st(1,1).bounding_box();return min(q['width'],q['height'])>=20,(round(q['width'],1),round(q['height'],1))
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome');globals()[task]();b.close()
print(json.dumps(dict(res=res,notes=notes),ensure_ascii=False))
