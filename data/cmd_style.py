"""Test-command style per harness in a duel run: count, broad share, shell timeout prefix, tool timeout. python -I cmd_style.py <run dir>"""
import glob,json,os,re,sys,collections
def broad(cmd):
    for part in re.split(r'&&|;|\n|\|\|',cmd):
        m=re.search(r'(pytest|unittest discover|tox)\b(.*)',part)
        if not m: continue
        args=m.group(2).split('|')[0]
        return not ('::' in args or re.search(r'\.py\b',args) or re.search(r'(^|\s)-[km]\b',args))
    return None
c=collections.Counter()
for p in glob.glob(sys.argv[1]+'/trial-*/jobs/*/*/agent/*.jsonl'):
    base=os.path.basename(p)
    if base.startswith('karox6'): h='karox'
    elif base.startswith('claude'): h='cc'
    else: continue
    for l in open(p,encoding='utf8',errors='replace'):
        try: r=json.loads(l)
        except ValueError: continue
        ins=[]
        if r.get('type')=='assistant_message':
            for tc in r.get('tool_calls') or []:
                try: ins.append(json.loads(tc['arguments']))
                except Exception: pass
        if r.get('type')=='assistant':
            for b in (r.get('message') or {}).get('content') or []:
                if isinstance(b,dict) and b.get('type')=='tool_use': ins.append(b.get('input') or {})
        for a in ins:
            if not isinstance(a,dict): continue
            cmd=a.get('command') or ''
            b=broad(cmd)
            if b is None: continue
            c[h+':test']+=1
            if b: c[h+':broad']+=1
            m=re.search(r'\btimeout\s+(\d+)',cmd)
            if m and int(m.group(1))>=300: c[h+':shell_timeout>=300']+=1
            if float(a.get('timeout') or 0)>=300000: c[h+':tool_timeout>=300s']+=1
            if a.get('run_in_background'): c[h+':bg']+=1
            if re.search(r'(^|\s)-x\b|--maxfail',cmd): c[h+':-x']+=1
print(dict(sorted(c.items())))
