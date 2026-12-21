"""How much KaroX test time is re-runs of a broad selection (testmon-style lever). python -I rerun_audit.py <run dir>..."""
import glob,json,os,re,sys,collections
EDIT={'write','edit','multi_edit','apply_patch'}
tot=collections.Counter()
ex=[];ne=[]
for d in sys.argv[1:]:
  for p in glob.glob(d+'/trial-*/jobs/*/*/agent/karox6.jsonl'):
    td=os.path.dirname(os.path.dirname(p))
    calls={};seen={};edits=0
    for l in open(p,encoding='utf8',errors='replace'):
        try: r=json.loads(l)
        except ValueError: continue
        if r.get('type')=='assistant_message':
            for tc in r.get('tool_calls') or []:
                try: a=json.loads(tc['arguments'])
                except Exception: a={}
                calls[tc['id']]=(tc['name'],a.get('command','') if isinstance(a,dict) else '')
        if r.get('type')!='tool_finished': continue
        nm,cmd=calls.get(r.get('call_id'),('',''));s=(r.get('duration_ms') or 0)/1000
        if nm in EDIT or (nm=='bash' and re.search(r"sed -i|cat >|cat <<|tee |\.write\(|write_text|\bpatch\b|git apply|perl -pi",cmd)): edits+=1
        if nm!='bash' or not re.search(r'pytest|tox|unittest',cmd): continue
        m=re.search(r'(pytest|unittest|tox)(.*?)(\||&&|;|2>|>|$)',cmd)
        args=m.group(2) if m else ''
        sel=tuple(sorted(x for x in args.split() if not x.startswith('-') and not re.fullmatch(r'\d+',x)))
        spec=any('::' in x or x.endswith('.py') for x in sel) or ' -k ' in args
        broad=not spec
        tot['all']+=s
        if s>=60: tot['>=60']+=s
        key=sel
        if key in seen:
            tot['repeat']+=s
            if broad: tot['repeat_broad']+=s
            if edits==seen[key][0]:
                tot['repeat_noedit']+=s
                if s>=60: ne.append((round(s),os.path.basename(td)[:30],seen[key][1][:110],'||',cmd[:110]))
            if s>=60: tot['repeat>=60']+=s; ex.append((round(s),os.path.basename(td)[:40],cmd[:90]))
        seen[key]=(edits,cmd)
for k,v in tot.items(): print(k,round(v))
for e in sorted(ex,reverse=True)[:15]: print(e)

print('--- no-edit repeats >=60')
for e in sorted(ne,reverse=True)[:12]: print(e)
