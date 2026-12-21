# $0 audit: classify every test run (KaroX vs Claude Code) by what happened since the previous test run.
import json,glob,sys,re,collections,os,datetime as D
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
  sys_argv=sys.argv;sys.argv=[sys.argv[0]]
  from test_scope_audit import scope
  sys.argv=sys_argv
def t(s):return D.datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
W=re.compile(r"sed\s+-i|perl\s+-p?i|\bcat\s*>|>\s*\S+\.(py|toml|cfg|json|txt|yaml|yml|rst|md)\b|\btee\b|apply_patch|\bpatch\b|git\s+apply|git\s+(checkout|restore)\b|\.write\(|write_text|open\([^)]*['\"][wa]['\"]|<<\s*['\"]?\w*['\"]?\s*\n.*(write|replace)",re.S)
def events_kx(p):
  calls={};out=[]
  for l in open(p,encoding='utf8',errors='replace'):
    try:e=json.loads(l)
    except ValueError:continue
    if e.get('type')=='assistant_message':
      for tc in e.get('tool_calls') or []:
        try:a=json.loads(tc['arguments'])
        except Exception:a={}
        calls[tc['id']]=(tc['name'],a if isinstance(a,dict) else {})
    if e.get('type')=='tool_finished':
      nm,a=calls.get(e.get('call_id'),('',{}))
      out.append((nm.lower(),a.get('command',''),(e.get('duration_ms') or 0)/1000,(e.get('meta') or {}).get('exit_code')))
  return out
def events_cc(ad):
  out=[]
  for f in glob.glob(ad+'/claude-home/projects/*/*.jsonl'):
    pend={}
    for l in open(f,encoding='utf8',errors='replace'):
      try:e=json.loads(l)
      except ValueError:continue
      ts=e.get('timestamp');m=e.get('message') or {}
      if not ts or not isinstance(m.get('content'),list):continue
      for c in m['content']:
        if c.get('type')=='tool_use':
          i=c.get('input') if isinstance(c.get('input'),dict) else {}
          pend[c['id']]=(t(ts),c.get('name',''),i.get('command',''))
        if c.get('type')=='tool_result' and c.get('tool_use_id') in pend:
          t0,nm,cmd=pend.pop(c['tool_use_id'])
          out.append((nm.lower(),cmd,max(0,t(ts)-t0),1 if c.get('is_error') else 0))
  return out
S=collections.defaultdict(float);N=collections.Counter();per={}
for run in sys.argv[1:]:
  for rp in glob.glob(run+'/*/jobs/*/*/result.json'):
    r=json.load(open(rp,encoding='utf8'));ad=os.path.dirname(rp)+'/agent'
    h='cc' if 'claude' in (r.get('agent_info') or {}).get('name','') else 'kx'
    ev=events_kx(ad+'/karox6.jsonl') if h=='kx' and os.path.exists(ad+'/karox6.jsonl') else (events_cc(ad) if h=='cc' else [])
    seen=False;changed=False;prev_ok=None;prev_cmd=None;tot=collections.Counter()
    for nm,cmd,s,ex in ev:
      k=scope(cmd) if nm=='bash' else None
      if not k:
        if nm in('edit','write','multiedit','multi_edit','notebookedit') or (nm=='bash' and W.search(cmd or '')):changed=True
        continue
      if 'git stash' in cmd:c='stash'
      elif not seen:c='first'
      elif changed:c='after_change'
      elif prev_ok==0 or prev_ok is False:c='nochange_after_green'
      elif cmd.strip()==(prev_cmd or '').strip():c='nochange_same_cmd'
      else:c='nochange_other'
      if nm=='bash' and W.search(cmd):changed=True
      else:changed=False
      seen=True;prev_ok=ex;prev_cmd=cmd
      S[h,c]+=s;N[h,c]+=1;tot[c]+=s
    per[(run,r.get('task_name'),h,os.path.basename(os.path.dirname(rp)))]=dict(tot)
cl=['first','after_change','stash','nochange_after_green','nochange_same_cmd','nochange_other']
for h in('kx','cc'):
  print(h,'  '.join(f"{c}: n={N[h,c]} {S[h,c]/3600:.2f}h" for c in cl),' total %.2fh'%(sum(S[h,c] for c in cl)/3600))
