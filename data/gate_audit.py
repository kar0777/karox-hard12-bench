"""Seconds a whole-suite gate could touch: broad test runs (no file, test id or -k), first vs later per trial.
python -I gate_audit.py <arm-substring or ''> <run dir>..."""
import glob,json,os,re,sys,collections
want=sys.argv[1];tot=collections.Counter();n=collections.Counter();tasks=collections.Counter()
def broad(cmd):
    for part in re.split(r'&&|;|\n|\|\|',cmd):
        m=re.search(r'(pytest|unittest discover|tox)\b(.*)',part)
        if not m: continue
        args=m.group(2).split('|')[0]
        if '::' in args or re.search(r'\.py\b',args) or re.search(r'(^|\s)-k\b',args) or re.search(r'(^|\s)-m\b',args): return False
        return True
    return None
for d in sys.argv[2:]:
  for p in glob.glob(d+'/trial-*/jobs/*/*/agent/karox6.jsonl'):
    td=os.path.dirname(os.path.dirname(p))
    name=(json.load(open(td+'/result.json',encoding='utf8')).get('agent_info') or {}).get('name','')
    if want=='A' and 'karox6b' in name.lower(): continue
    if want=='B' and 'karox6b' not in name.lower(): continue
    calls={};first=None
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
        if nm=='job_output': tot['job_output']+=s
        if nm!='bash' or broad(cmd) is None: continue
        tot['test']+=s
        if broad(cmd):
            if first is None: first=s; k='broad_first'
            else: k='broad_later_after_slow' if first>=120 else 'broad_later'
            tot[k]+=s;n[k]+=1
            if s>=120: tot[k+'>=120']+=s
            if k=='broad_later_after_slow': tasks[os.path.basename(td)[:28]]+=s
print({k:round(v) for k,v in sorted(tot.items())});print(dict(n));print(tasks.most_common(6))
