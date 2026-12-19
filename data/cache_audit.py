"""Upper bound for a harness test-output cache: seconds of test commands whose core (no cd/timeout prefix, no pipe tail)
was already run with no edit in between. python -I cache_audit.py <run dir>..."""
import glob,json,os,re,sys,collections
EDITRE=r"sed -i|cat >|cat <<|tee |\.write\(|write_text|\bpatch\b|git apply|git stash|git checkout|perl -pi|\bmv\b|\bcp\b|\brm\b|pip install"
def core(cmd):
    for part in re.split(r'&&|;|\n',cmd):
        if re.search(r'pytest|unittest|tox',part):
            c=part.split('|')[0]
            c=re.sub(r'2>&1|\btimeout\s+\d+\S*|-p no:cacheprovider|\s+',' ',c).strip()
            return c
tot=collections.Counter();per=collections.Counter()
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
        if nm in ('edit','write','multi_edit') : edits+=1; continue
        if nm!='bash': continue
        k=core(cmd)
        e_here=bool(re.search(EDITRE,cmd))
        if k:
            tot['test']+=s
            if k in seen and seen[k]==edits and not e_here: tot['cache_hit']+=s; tot['hits']+=1; per[os.path.basename(td)[:30]]+=s
            seen[k]=edits+(1 if e_here else 0)
        if e_here: edits+=1
for k,v in tot.items(): print(k,round(v))
print(per.most_common(8))
