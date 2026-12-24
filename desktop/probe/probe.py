"""Every claim of the fault hunt as an experiment, run on every page of the task. python probe.py invoice|gantt PAGE -> JSON {probe: true = as the task asks}"""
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

def invoice():
    L=lambda p:p.locator(T('line'));f=lambda p,i,n:L(p).nth(i).locator(T('line-'+n));g=lambda p,n:p.locator(T(n)).first
    def put(p,loc,v):loc.fill(str(v));loc.press('Tab');p.wait_for_timeout(120)
    amt=lambda p,n:money(g(p,n).inner_text())
    def one(p,q,pr,vat='19'):
        while L(p).count()>1:f(p,L(p).count()-1,'remove').click();p.wait_for_timeout(100)
        put(p,f(p,0,'qty'),q);put(p,f(p,0,'price'),pr);f(p,0,'vat').select_option(vat);p.wait_for_timeout(120)
    def marked(p,loc):  # words near the field that were not there before
        return loc.evaluate("""e=>{const v=x=>x&&x.checkVisibility({opacityProperty:true,visibilityProperty:true});const ids=(e.getAttribute('aria-describedby')||'')+' '+(e.getAttribute('aria-errormessage')||'');for(const i of ids.split(' '))if(i&&v(document.getElementById(i))&&/\\p{L}{3}/u.test(document.getElementById(i).textContent))return document.getElementById(i).textContent;
          let x=e;for(let k=0;k<3&&x;k++){x=x.parentElement;if(!x)break;for(const c of x.querySelectorAll('[class*=err],[class*=msg],[class*=inval],[class*=hint],[role=alert]'))if(c!==e&&!c.contains(e)&&!c.matches('input,label')&&v(c)&&/zahl|number|gültig|ungültig|eingabe/i.test(c.textContent))return c.textContent.slice(0,80)}return ''}""")
    @probe('line totals shown at the start')
    def _():p=new();return all(re.search(r'\d',f(p,i,'total').inner_text()) for i in range(4)),[f(p,i,'total').inner_text() for i in range(4)]
    @probe('line totals stay after adding a line')
    def _():p=new();g(p,'add-line').click();p.wait_for_timeout(300);return all(re.search(r'\d',f(p,i,'total').inner_text()) for i in range(4))
    @probe('new invoice empties the discount field')
    def _():p=new();put(p,g(p,'discount'),'10');g(p,'new-invoice').click();p.wait_for_timeout(500);v=g(p,'discount').input_value();return v in('','0','0,00','0,0'),v
    @probe('new invoice empties the customer fields')
    def _():
        p=new();vals=lambda:p.evaluate("()=>[...document.querySelectorAll('input,textarea')].filter(e=>e.checkVisibility()&&!e.closest('[data-testid=line]')&&!e.dataset.testid).map(e=>[e.id||e.name||e.dataset.bind||'',e.value])")
        a=vals();g(p,'new-invoice').click();p.wait_for_timeout(500);z=vals();same=[x for x,y in zip(a,z) if x[1]==y[1] and x[1]];cust=[x for x in same if re.search(r'kund|cust|client|recip|empf|bill|buyer|to-|^to',x[0],re.I)];return not cust,dict(kept=same)
    @probe('undo at once after a discount')
    def _():
        p=new();a=amt(p,'total');v=g(p,'discount').input_value();g(p,'discount').fill('10');p.wait_for_timeout(100)
        if g(p,'undo').is_disabled():return False,'undo disabled 0.1 s after the change'
        g(p,'undo').click();p.wait_for_timeout(300);return amt(p,'total')==a and g(p,'discount').input_value()==v,(amt(p,'total'),a,g(p,'discount').input_value(),v)
    @probe('undo 1.6 s after a discount')
    def _():
        p=new();a=amt(p,'total');v=g(p,'discount').input_value();g(p,'discount').fill('10');p.wait_for_timeout(1600)
        if g(p,'undo').is_disabled():return False,'undo disabled'
        g(p,'undo').click();p.wait_for_timeout(300);return amt(p,'total')==a and g(p,'discount').input_value()==v,(amt(p,'total'),a,g(p,'discount').input_value(),v)
    @probe('two quick new lines are two steps')
    def _():p=new();g(p,'add-line').click();g(p,'add-line').click();p.wait_for_timeout(100);n=L(p).count();g(p,'undo').click();p.wait_for_timeout(300);return n==6 and L(p).count()==5,(n,L(p).count())
    @probe('two quick VAT changes are two steps')
    def _():p=new();v=f(p,0,'vat');v.select_option('7');v.select_option('0');p.wait_for_timeout(100);g(p,'undo').click();p.wait_for_timeout(300);return f(p,0,'vat').input_value()=='7',f(p,0,'vat').input_value()
    @probe('undo and redo give typed text back whole')
    def _():
        p=new();g(p,'add-line').click();p.wait_for_timeout(900);f(p,4,'text').click();p.keyboard.type('Lampe',delay=90);p.wait_for_timeout(900)
        for _ in range(8):
            if L(p).count()<5 or f(p,4,'text').input_value()=='':break
            g(p,'undo').click();p.wait_for_timeout(120)
        for _ in range(12):
            if g(p,'redo').is_disabled():break
            g(p,'redo').click();p.wait_for_timeout(120)
        v=f(p,4,'text').input_value() if L(p).count()>4 else None;return v=='Lampe',v
    for how in('add a line','reload'):
        @probe(f'the mark at a bad number stays: {how}')
        def _():
            p=new();put(p,f(p,0,'qty'),'abc');p.wait_for_timeout(200);m=marked(p,f(p,0,'qty'))
            if not m:return None,'no mark found before'
            if how=='reload':p.wait_for_timeout(700);p.reload();p.wait_for_timeout(700)
            else:g(p,'add-line').click();p.wait_for_timeout(300)
            v=f(p,0,'qty').input_value();return v!='abc' or bool(marked(p,f(p,0,'qty'))),(m,v,marked(p,f(p,0,'qty')))
    @probe('no old cash-discount amount left on the page')
    def _():
        p=new();old=g(p,'skonto-amount').inner_text().strip();old=re.search(r'[\d.,]+',old).group();put(p,f(p,0,'price'),'777,77');p.wait_for_timeout(300);t=p.evaluate('document.body.innerText');return old not in t,old
    for v in('.','1.2.3','10,,50','12..34,50'):
        @probe(f'"{v}" is marked as no number')
        def _():p=new();put(p,f(p,0,'price'),v);p.wait_for_timeout(200);t=money(f(p,0,'total').inner_text() or '0');m=marked(p,f(p,0,'price'));return bool(m) and t==0,(m,t)
    @probe('cash discount "abc" is marked')
    def _():p=new();put(p,g(p,'skonto-percent'),'abc');p.wait_for_timeout(200);m=marked(p,g(p,'skonto-percent'));return bool(m),m
    @probe('1,234,567 and 1234.500 are read')
    def _():p=new();one(p,'1','1,234,567');a=money(f(p,0,'total').inner_text());put(p,f(p,0,'price'),'1234.500');z=money(f(p,0,'total').inner_text());return a==1234567 and z==1234.5,(a,z)
    @probe('a discount on a credit has one sign')
    def _():p=new();one(p,'1','-100');put(p,g(p,'discount'),'10');t=p.evaluate('document.body.innerText');return not re.search(r'[-−–]\s*[-−–]\s*\d',t),g(p,'sum-discount').inner_text()
    @probe('discount of 0,125 percent')
    def _():p=new();one(p,'1','1000');put(p,g(p,'discount'),'0,125');return abs(amt(p,'net-19')-998.75)<.004,(amt(p,'net-19'),marked(p,g(p,'discount')))
    @probe('cash discount of 150 percent makes no negative amount')
    def _():p=new();put(p,g(p,'skonto-percent'),'150');p.wait_for_timeout(200);e=p.locator(T('skonto-amount'));ok=not e.count() or not e.first.is_visible() or money(e.first.inner_text() or '0')>=0 or e.first.inner_text().strip()=='';return ok,e.count() and e.first.inner_text()
    @probe('a line without description is on the invoice')
    def _():
        p=new();g(p,'new-invoice').click();p.wait_for_timeout(400)
        if not L(p).count():g(p,'add-line').click();p.wait_for_timeout(300)
        put(p,f(p,0,'qty'),'2');put(p,f(p,0,'price'),'51,37');p.wait_for_timeout(300)
        t=p.evaluate("""()=>{const l=[...document.querySelectorAll('[data-testid=line]')];const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let o='';while(w.nextNode()){const e=w.currentNode.parentElement;if(!l.some(x=>x.contains(e))&&e.checkVisibility())o+=' '+w.currentNode.data}return o}""");return '51,37' in t,'51,37' in t
    @probe('a price of 0,05 is printed as 0,05')
    def _():
        p=new();put(p,f(p,0,'qty'),'10');put(p,f(p,0,'price'),'0,05');p.wait_for_timeout(300)
        t=p.evaluate("""()=>{const l=[...document.querySelectorAll('[data-testid=line]')];const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let o='';while(w.nextNode()){const e=w.currentNode.parentElement;if(!l.some(x=>x.contains(e))&&e.checkVisibility())o+=' '+w.currentNode.data}return o}""");return bool(re.search(r'(?<![\d.,])0,05',t)),re.findall(r'[\d.]*5?\.?000,00|0,05',t)[:4]
    @probe('a drag let go outside the lines ends')
    def _():
        p=new(1280,2400);tx=lambda:[f(p,i,'text').input_value() for i in range(L(p).count())];h=f(p,0,'handle').bounding_box();x,y=h['x']+h['width']/2,h['y']+h['height']/2
        a=g(p,'add-line').bounding_box();p.mouse.move(x,y);p.mouse.down();p.mouse.move(x,y+15,steps=5);p.mouse.move(a['x']+a['width']/2,a['y']+a['height']/2,steps=60);p.wait_for_timeout(200);p.mouse.up();p.wait_for_timeout(400);q=tx()
        p.mouse.move(x,y+10,steps=40);p.wait_for_timeout(300);return tx()==q,(a['y'],q[0][:12],tx()[0][:12])
    @probe('redo of removing the last line leaves no line')
    def _():
        p=new()
        while L(p).count():
            n=L(p).count();f(p,n-1,'remove').click();p.wait_for_timeout(1000)
            if L(p).count()>=n:return None,'cannot be emptied'
        g(p,'undo').click();p.wait_for_timeout(300);a=L(p).count();g(p,'redo').click();p.wait_for_timeout(300);return a==1 and L(p).count()==0,(a,L(p).count())
    @probe('term "30,0" is 30 days or marked')
    def _():p=new();put(p,g(p,'invoice-date'),'2026-01-01');put(p,g(p,'term-days'),'30,0');p.wait_for_timeout(300);d=g(p,'due-date').get_attribute('data-date');m=marked(p,g(p,'term-days'));return d=='2026-01-31' or bool(m),(d,m)
    @probe('a long e-mail does not push the page sideways at 375 px')
    def _():
        p=new(375,800);i=p.evaluate("()=>{const a=[...document.querySelectorAll('input,textarea')];return a.findIndex(e=>/@/.test(e.value))}")
        if i<0:return None,'no e-mail field'
        e=p.locator('input,textarea').nth(i);v=e.input_value();e.fill(re.sub(r'\S+@\S+','buchhaltung@tischlerei-braun-traunstein.de',v));p.wait_for_timeout(500);w=p.evaluate('document.documentElement.scrollWidth');return w<=376,w
    for m in('light','dark'):
        @probe(f'contrast AA, {m}')
        def _():
            p=new(color_scheme=m);x=p.evaluate(CONTRAST);g(p,'new-invoice').click();p.wait_for_timeout(400);x+=[y for y in p.evaluate(CONTRAST) if y not in x];return not x,x[:6]

def gantt():
    D=date.fromisoformat;day=lambda n:timedelta(days=n);H={}
    def tools(p):
        bar=lambda n:p.locator(f'{T("task-bar")}[data-name="{n}"]').first;names=lambda:p.locator(T('task-bar')).evaluate_all('e=>e.map(x=>x.dataset.name)');span=lambda n:(D(bar(n).get_attribute('data-start')),D(bar(n).get_attribute('data-end')))
        w=lambda n=350:p.wait_for_timeout(n);vis=lambda:p.locator(T('panel')).count() and p.locator(T('panel')).first.is_visible()
        def close():
            if vis():p.keyboard.press('Escape');w()
        def fill(name=None,start=None,length=None,progress=None,pred=None):
            for k,v in(('name',name),('start',start),('length',length),('progress',progress)):
                if v is not None:p.locator(T('field-'+k)).fill(str(v))
            if pred is not None:p.locator(T('field-predecessors')).select_option(label=pred)
            p.locator(T('save-task')).click();w()
        def add(name,start,length,progress=0,pred=None):
            close();old=names();p.locator(T('add-task')).first.click();w()
            if not vis():i=[i for i,n in enumerate(names()) if n not in old] or [len(names())-1];q=p.locator(T('task-bar')).nth(i[0]);q.scroll_into_view_if_needed();q.click();w()
            fill(name,start,length,progress,pred or [])
        def open_(n):close();bar(n).scroll_into_view_if_needed();bar(n).click();w()
        def edit(n,**kw):open_(n);fill(**kw)
        def grab(n,edge=False):
            close();bar(n).scroll_into_view_if_needed();w(200);a,z=span(n);q=bar(n).bounding_box();s=q['width']/((z-a).days+1)
            if edge:h=bar(n).locator(T('resize-handle')).bounding_box();x,y=h['x']+h['width']/2,h['y']+h['height']/2
            else:x,y=q['x']+min(q['width']/2,s*.5),q['y']+q['height']/2
            p.mouse.move(x,y);p.mouse.down();return x,y,s
        def pull(n,days,edge=False):x,y,s=grab(n,edge);p.mouse.move(x+s*days/2,y,steps=6);p.mouse.move(x+s*days,y,steps=6);w(100);p.mouse.up();w()
        def click(n):p.locator(T(n)).first.click();w()
        def last():  # a chain in the example: a task with a predecessor that ends the day before
            return names()
        return dict(p=p,bar=bar,names=names,span=span,w=w,vis=vis,close=close,fill=fill,add=add,open=open_,edit=edit,grab=grab,pull=pull,click=click)
    class O(dict):__getattr__=dict.get
    N=lambda **kw:O(tools(new(**kw)))
    def abc(t):t.add('Aa','2027-03-01',3);t.add('Bb','2027-03-04',2,pred=['Aa'])
    @probe('a shortcut link: all later tasks follow')
    def _():
        t=N();t.add('Aa','2027-03-01',2);t.add('Bb','2027-03-03',4,pred=['Aa']);t.add('Cc','2027-03-07',3,pred=['Bb']);t.add('Ee','2027-03-10',3,pred=['Aa','Cc']);t.add('Ff','2027-03-13',2,pred=['Ee']);t.edit('Aa',start='2027-04-01');t.close();x={n:t.span(n) for n in('Aa','Bb','Cc','Ee','Ff')}
        return all(x[n][0]>x[q][1] for q,n in(('Aa','Bb'),('Bb','Cc'),('Aa','Ee'),('Cc','Ee'),('Ee','Ff'))),{k:str(v[0]) for k,v in x.items()}
    @probe('a click leaves no drag label behind')
    def _():t=N();n=t.names()[1];a=t.bar(n).inner_text();c=t.bar(n).get_attribute('class');t.open(n);t.close();return (a==t.bar(n).inner_text()),(a,t.bar(n).inner_text(),c,t.bar(n).get_attribute('class'))
    @probe('a drag that changes nothing is no undo step')
    def _():t=N();abc(t);t.edit('Aa',name='Az');t.pull('Bb',-2);t.close();t.click('undo');return 'Aa' in t.names(),t.names()[-2:]
    @probe('a save that changes nothing is no undo step')
    def _():t=N();abc(t);t.edit('Aa',name='Az');t.edit('Bb',start='2027-03-01');t.close();s=str(t.span('Bb')[0]);t.click('undo');return 'Aa' in t.names(),(s,t.names()[-2:])
    @probe('the refusal can be seen')
    def _():
        t=N();abc(t);t.edit('Aa',pred=['Bb']);m=t.p.locator(T('message')).first
        if not m.is_visible():return False,'not visible'
        r=m.evaluate("""e=>{const w=document.createRange();w.selectNodeContents(e);const r=w.getBoundingClientRect();let n=0,k=0;for(let i=1;i<10;i++)for(let j=1;j<4;j++){const x=r.left+r.width*i/10,y=r.top+r.height*j/4;k++;const h=document.elementFromPoint(x,y);if(h&&(e.contains(h)||h.contains(e)))n++}return [n,k,Math.round(r.top),e.textContent.trim().slice(0,200)]}""");return r[0]>=r[1]*.7,r
    for key in('Control+y','Control+z'):
        @probe(f'{key} in a field leaves the panel open')
        def _():
            t=N();abc(t);t.edit('Aa',name='Az');t.close()
            if key=='Control+y':t.click('undo')
            n='Aa' if key=='Control+y' else 'Az';t.open(n);t.p.locator(T('field-name')).click();t.p.keyboard.press('End');t.p.keyboard.type('xyz');t.p.keyboard.press(key);t.w();return bool(t.vis()) and n in t.names(),(bool(t.vis()),t.names()[-2:])
    @probe('the edge follows the pointer by whole days')
    def _():t=N();abc(t);t.pull('Bb',1,True);a=t.span('Bb');t.pull('Bb',-1,True);z=t.span('Bb');return (a[1]-a[0]).days==2 and (z[1]-z[0]).days==1,((a[1]-a[0]).days+1,(z[1]-z[0]).days+1)
    @probe('a click that slips 2 px still opens the panel')
    def _():t=N();n=t.names()[1];x,y,s=t.grab(n);t.p.mouse.move(x+1,y+1);t.p.mouse.move(x+2,y+1);t.p.mouse.up();t.w();return bool(t.vis())
    @probe('an emptied project stays empty after a reload')
    def _():
        t=N()
        while t.names():t.open(t.names()[0]);t.click('delete-task')
        t.w(700);t.p.reload();t.w(700);return not t.names(),len(t.names())
    @probe('the bar grows while its edge is dragged')
    def _():t=N();n=t.names()[1];a=t.bar(n).bounding_box()['width'];x,y,s=t.grab(n,True);t.p.mouse.move(x+s*2,y,steps=8);t.w(200);z=t.bar(n).bounding_box()['width'];t.p.mouse.up();return z>a+s*1.4,(a,z,s)
    @probe('bars pass behind the names when scrolled')
    def _():
        t=N(w=375);n=t.names()[0];bx=t.bar(n)
        r=bx.evaluate("""e=>{let s=e;while(s&&!(s.scrollWidth>s.clientWidth+20&&/auto|scroll/.test(getComputedStyle(s).overflowX)))s=s.parentElement;if(!s)return 'no scroller';const v=s.getBoundingClientRect(),a=e.getBoundingClientRect();s.scrollLeft+=a.left-v.left-30;const c=e.getBoundingClientRect();const y=c.top+c.height/2;const l=[];for(let x=v.left+4;x<v.left+100;x+=8){if(x>c.left&&x<c.right){const h=document.elementFromPoint(x,y);l.push(e.contains(h))}}
          const name=[...s.querySelectorAll('*')].find(q=>q!==e&&!e.contains(q)&&!q.children.length&&q.textContent.trim()===e.dataset.name);const sticky=name&&(()=>{for(let q=name;q&&q!==s;q=q.parentElement)if(getComputedStyle(q).position==='sticky')return true;return false})();return [l,!!sticky,Math.round(c.left-v.left)]}""")
        if isinstance(r,str) or not r[1]:return None,r
        return not any(r[0]),r
    for m in('light','dark'):
        @probe(f'contrast AA, {m}')
        def _():p=new(color_scheme=m);x=p.evaluate(CONTRAST);p.locator(T('task-bar')).first.click();p.wait_for_timeout(400);x+=[y for y in p.evaluate(CONTRAST) if y not in x];return not x,x[:6]
def solitaire():
    import io
    from PIL import Image,ImageChops
    import numpy as np
    def S(w=1280,h=800,**kw):
        p=new(w,h,**kw);p.wait_for_timeout(900);RED='HD'
        PILE=lambda n:f'[data-pile="{n}"]:not([data-card])'
        def pile(n):return [tuple(x) for x in p.evaluate("""n=>{const own=e=>e.dataset.pile||e.parentElement?.closest('[data-pile]')?.dataset.pile,z=e=>+getComputedStyle(e).zIndex||0;const c=[...document.querySelectorAll('[data-card]')].filter(e=>own(e)===n);if(c.some(e=>!e.parentElement.closest('[data-pile]')))c.sort((a,b)=>z(a)-z(b));return c.map(e=>[e.dataset.card,e.dataset.face])}""",n)]
        ALL=['stock','waste']+[f'foundation-{i}' for i in range(1,5)]+[f'tableau-{i}' for i in range(1,8)];num=lambda n:int(re.search(r'\d+',p.locator(T(n)).first.inner_text()).group())
        def cards(tops,stock=()):
            allc=[r+s for r in 'K Q J 10 9 8 7 6 5 4 3 2 A'.split() for s in 'SHDC'];used={c for v in tops.values() for c in v}|set(stock);left=[c for c in allc if c not in used];out=[]
            for i in range(1,8):v=list(tops.get(i,[]));out+=[left.pop() for _ in range(i-len(v))]+v
            return out+left+list(stock)
        def deal(tops,stock=()):p.evaluate('c=>{window.deal(c)}',cards(tops,stock));p.wait_for_timeout(1300)
        spot=lambda c:p.locator(f'[data-card="{c}"]').first.bounding_box();box=lambda n:p.locator(PILE(n)).first.bounding_box()
        def grab(c):s=spot(c);x,y=s['x']+s['width']/2,s['y']+min(10,s['height']/6);p.mouse.move(x,y);p.mouse.down();p.mouse.move(x+6,y+6,steps=4);return s,x,y
        def aim(s,t):d=spot(t) if re.match(r'\d|[AJQK][SHDC]',t) else box(t);return d['x']+d['width']/2,d['y']+min(d['height']/2,s['height']/2)
        def drag(c,t):s,x,y=grab(c);p.mouse.move(*aim(s,t),steps=14);p.wait_for_timeout(100);p.mouse.up();p.wait_for_timeout(750)
        def stock():s=box('stock');p.mouse.click(s['x']+s['width']/2,s['y']+s['height']/2);p.wait_for_timeout(500)
        def dbl(c):s=spot(c);p.mouse.dblclick(s['x']+s['width']/2,s['y']+min(8,s['height']/8));p.wait_for_timeout(750)
        def shot(r):return Image.open(io.BytesIO(p.screenshot(clip=dict(x=max(0,r['x']),y=r['y'],width=r['width'],height=r['height'])))).convert('RGB')
        return O(p=p,pile=pile,every=lambda:{n:pile(n) for n in ALL},num=num,cards=cards,deal=deal,spot=spot,box=box,grab=grab,aim=aim,drag=drag,stock=stock,dbl=dbl,shot=shot,w=p.wait_for_timeout)
    class O(dict):__getattr__=dict.get
    words="""()=>{const o=[],w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);while(w.nextNode()){const e=w.currentNode.parentElement;if(!e.closest('script,style,[data-card]')&&e.checkVisibility({opacityProperty:true,visibilityProperty:true}))o.push(...w.currentNode.data.match(/\\p{L}{3,}/gu)||[])}return o}"""
    def nearly(t):  # a game one card before the end: the king of clubs is left
        order=[r+s for s in 'SHDC' for r in 'A 2 3 4 5 6 7 8 9 10 J Q K'.split()];st=order[:24];rest=order[24:];piles=[[] for _ in range(7)]
        for c in reversed(rest):i=max(range(7),key=lambda i:(i+1-len(piles[i])>0,-len(piles[i]) if i+1-len(piles[i])>0 else -99,i));piles[i].append(c)
        t.p.evaluate('c=>{window.deal(c)}',[c for x in piles for c in x]+st[::-1]);t.w(1300);a=set(t.p.evaluate(words))
        for c in st:t.stock();t.dbl(c)
        for c in rest[:-1]:t.dbl(c)
        assert sum(len(t.pile(f'foundation-{i}')) for i in range(1,5))==51;return a,rest[-1]
    for how in('new game','undo'):
        @probe(f'{how} right after the last card: no "won" over it')
        def _():
            t=S();a,c=nearly(t);s=t.spot(c);t.p.mouse.dblclick(s['x']+s['width']/2,s['y']+8);t.w(350);q=t.p.locator(T('new-game' if how=='new game' else 'undo')).first
            try:q.click(timeout=700)
            except Exception:return None,'button covered at once'
            t.w(3500);n=sum(len(t.pile(f'foundation-{i}')) for i in range(1,5));x=set(t.p.evaluate(words))-a;return not re.search(r'\b(you win|won|win|congrat\w*|victory|solved|complete\w*|well done)\b',' '.join(x),re.I) and n<52,(n,sorted(x)[:8])  # 'Best' in the head is right: the game was won
    @probe('a card dragged with a finger can be dropped')
    def _():
        t=S(375,667,has_touch=True,is_mobile=True);t.deal({1:['6H'],2:['7S']});c=t.p.context.new_cdp_session(t.p);s=t.spot('6H');x,y=s['x']+s['width']/2,s['y']+s['height']/2;d=t.spot('7S');X,Y=d['x']+d['width']/2,d['y']+d['height']/2
        P=lambda k,*q:c.send('Input.dispatchTouchEvent',dict(type=k,touchPoints=[dict(x=a,y=b) for a,b in q]));P('touchStart',(x,y))
        for i in range(1,13):P('touchMove',(x+(X-x)*i/12,y+(Y-y)*i/12));t.w(16)
        P('touchEnd');t.w(800);return [q for q,f in t.pile('tableau-2') if f=='up']==['7S','6H'],t.pile('tableau-2')
    @probe('an ace dragged to another foundation keeps the points')
    def _():t=S();t.deal({1:['AS']});t.drag('AS','foundation-1');a=t.num('score');t.drag('AS','foundation-2');z=t.num('score');return a==10==z,(a,z)
    @probe('a double click on an ace in its foundation changes nothing')
    def _():t=S();t.deal({1:['AS']});t.drag('AS','foundation-1');a=(t.num('score'),t.num('moves'));t.dbl('AS');z=(t.num('score'),t.num('moves'));return a==z,(a,z)
    @probe('a dragged king: the empty pile shows a hint')
    def _():
        t=S();t.deal({1:['AS'],2:['KS']});t.drag('AS','foundation-1');t.w(400);t.p.mouse.move(640,790);t.w(300);b0=t.box('tableau-1');r=dict(x=b0['x']-6,y=b0['y']-6,width=t.spot('KS')['width']+12,height=t.spot('KS')['height']+12);a=t.shot(r);s,x,y=t.grab('KS');t.p.mouse.move(x+260,y+230,steps=8);t.w(400);z=t.shot(r);h=dict(r,x=r['x']+r['width']*.72,width=r['width']*.28);k=int(r['width']*.72)
        t.p.mouse.move(b0['x']+4,b0['y']+30,steps=8);t.w(400);q=t.shot(h);t.p.mouse.up();old=np.asarray(a,int)[:,-q.size[0]:];q=np.asarray(q,int)  # some pages show it only under the held card
        n2=float((np.abs(q-old).max(2)>12).mean())
        d=np.abs(np.asarray(a,int)-np.asarray(z,int)).max(2);n=float((d>12).mean());return n>.01 or n2>.05,(round(n,4),round(n2,4))
    @probe('at 375 px the cards are right at once, not only after a resize')
    def _():
        t=S(375,667);t.deal({1:['8S'],2:['10H']});f="c=>[...document.querySelectorAll(`[data-card=\"${c}\"] *`)].map(e=>getComputedStyle(e).fontSize+' '+Math.round(e.getBoundingClientRect().height)).join()";a=[t.p.evaluate(f,c) for c in('8S','10H')];s0=[t.shot(t.spot(c)) for c in('8S','10H')]
        t.p.set_viewport_size(dict(width=380,height=667));t.w(500);t.p.set_viewport_size(dict(width=375,height=667));t.w(900);z=[t.p.evaluate(f,c) for c in('8S','10H')];s1=[t.shot(t.spot(c)) for c in('8S','10H')]
        n=max(float((np.abs(np.asarray(p,int)-np.asarray(q,int)).max(2)>40).mean()) if p.size==q.size else 1 for p,q in zip(s0,s1));s0[1].resize((230,325)).save(f'D:/desk7/prb/card-{F.parent.name}.png');return a==z or n<.03,round(n,3)
    @probe('the dragged card is on top of the others')
    def _():
        t=S();t.deal({1:['6H'],2:['7S'],5:['9C']});s,x,y=t.grab('6H');X,Y=t.aim(s,'9C');t.p.mouse.move(X,Y,steps=14);t.w(150);t.p.add_style_tag(content='*{pointer-events:auto!important}');r=t.p.evaluate("([x,y])=>{const o=[];for(const [a,b] of [[0,0],[-20,10],[20,20],[0,40]]){const e=document.elementsFromPoint(x+a,y+b).find(e=>e.closest('[data-card]'));o.push(e?.closest('[data-card]')?.dataset.card)}return o}",[X,Y]);t.p.mouse.up();return r.count('6H')>=3,r
    @probe('a dropped card does not jump past its goal')
    def _():
        t=S();t.deal({1:['6H'],7:['7S']});s,x,y=t.grab('6H');X,Y=t.aim(s,'7S');t.p.mouse.move(X,Y,steps=14);t.w(120)
        t.p.evaluate("()=>{window.__m=[];const f=()=>{const e=document.querySelector('[data-card=\"6H\"]');if(e){const r=e.getBoundingClientRect();__m.push(Math.round(r.left))}if(__m.length<60)requestAnimationFrame(f)};requestAnimationFrame(f)}");t.p.mouse.up();t.w(1300);m=t.p.evaluate('__m');g=t.spot('6H')['x'];ok=t.pile('tableau-7')[-1][0]=='6H'
        return (ok and max(abs(v-g) for v in m)<=s['width']),(round(g),min(m),max(m),ok)
    @probe('a card dropped exactly on its place stays there')
    def _():
        t=S();t.deal({3:['9C']},['AS']);t.stock();a,g=t.spot('AS'),t.box('foundation-1');x,y=a['x']+a['width']/2,a['y']+a['height']/2;t.p.mouse.move(x,y);t.p.mouse.down();dx,dy=g['x']-a['x'],g['y']-a['y'];t.p.mouse.move(x+dx/2,y+dy/2,steps=8);t.p.mouse.move(x+dx,y+dy,steps=8);t.w(100);t.p.mouse.up();t.w(900);z=t.spot('AS');ok=t.pile('foundation-1')
        return bool(ok) and abs(z['x']-g['x'])<12 and abs(z['y']-g['y'])<12,(round(z['x']-g['x']),round(z['y']-g['y']),ok)
    @probe('501 moves can all be undone')
    def _():
        t=S();t.deal({1:['9C']});s=t.box('stock');x,y=s['x']+s['width']/2,s['y']+s['height']/2;k=0
        while t.num('moves')<501 and k<1500:
            for _ in range(min(20,501-t.num('moves'))):t.p.mouse.click(x,y);t.w(30);k+=1
            t.w(300)
        m=t.num('moves');u=t.p.locator(T('undo')).first;n=0
        while not u.is_disabled() and n<900 and len(t.pile('stock'))+100*(n<m-30)!=24:
            for _ in range(20 if n<m-40 else 1):t.p.keyboard.press('Control+z');n+=1;t.w(15)
            if n>m+60:break
        t.w(500);return len(t.pile('stock'))==24 and not t.pile('waste') and m>=501,(m,n,len(t.pile('stock')),len(t.pile('waste')))
    @probe('a double click on a covered card moves nothing')
    def _():t=S();t.deal({1:['2H'],3:['AS']});t.drag('AS','2H');a=t.every();assert [c for c,_ in a['tableau-1']]==['2H','AS'];t.dbl('2H');return a==t.every(),t.pile('tableau-1')
    @probe('a double click on a face-down card does not show it')
    def _():
        t=S();t.deal({2:['7H','KC'],4:['7D','QC']});t.p.mouse.move(640,790);t.w(300);s=t.spot('7H');c=t.spot('KC');h=max(5,c['y']-s['y']-2);r=dict(x=s['x']+14,y=s['y']+1,width=s['width']-28,height=h);wide=dict(x=s['x']-6,y=s['y']+1,width=s['width']+12,height=h);base=np.asarray(t.shot(r),int);t.p.mouse.dblclick(s['x']+s['width']/2,s['y']+h/2);worst=0
        t.p.evaluate("()=>document.getAnimations().forEach(a=>a.playbackRate=.25)")
        for _ in range(8):
            q=np.asarray(t.shot(wide),int);W=base.shape[1];worst=max(worst,min(float((np.abs(q[:,k:k+W]-base).max(2)>60).mean()) for k in range(q.shape[1]-W+1)));t.w(60)
        return worst<.5,round(worst,3)
    @probe('Ctrl+Z while a card is held breaks nothing')
    def _():
        t=S();t.deal({1:['QH']},['JS']);t.stock();s,x,y=t.grab('JS');X,Y=t.aim(s,'QH');t.p.mouse.move(X,Y,steps=12);t.p.keyboard.press('Control+z');t.w(150);t.p.mouse.up();t.w(900);e=t.every();l=[c for v in e.values() for c,_ in v];tops=[v[-1][1] for k,v in e.items() if v and k.startswith('tab')]
        return len(l)==52==len(set(l)) and set(tops)=={'up'},(len(l),len(set(l)),e['tableau-1'],e['waste'])
    @probe('all cards visible in a window of 1280 x 420')
    def _():
        t=S(1280,420);t.w(500);r=t.p.evaluate("()=>[...document.querySelectorAll('[data-card]')].map(e=>e.getBoundingClientRect()).reduce((m,r)=>Math.max(m,r.bottom),0)");return r<=421,round(r)
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome');globals()[task]();b.close()
print(json.dumps(dict(res=res,notes=notes),ensure_ascii=False))
