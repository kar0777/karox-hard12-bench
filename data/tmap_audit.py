# $0 audit: KaroX whole-suite test runs AFTER the first source edit (where a test map could narrow), per task length.
import json,glob,sys,re,collections,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from test_scope_audit import scope
rows=[]
for run in sys.argv[1:]:
  for rp in glob.glob(run+'/*/jobs/*/*/result.json'):
    r=json.load(open(rp,encoding='utf8'))
    if 'claude' in (r.get('agent_info') or {}).get('name',''):continue
    task=r.get('task_name');ad=os.path.dirname(rp)+'/agent/karox6.jsonl'
    if not os.path.exists(ad):continue
    calls={};edited=[];whole=0;whole_after=0;n_after=0;tests=0;first=[]
    for l in open(ad,encoding='utf8',errors='replace'):
      try:e=json.loads(l)
      except ValueError:continue
      if e.get('type')=='assistant_message':
        for tc in e.get('tool_calls') or []:
          try:a=json.loads(tc['arguments'])
          except Exception:a={}
          calls[tc['id']]=(tc['name'],a if isinstance(a,dict) else {})
      if e.get('type')=='tool_finished':
        nm,a=calls.get(e.get('call_id'),('',{}));s=(e.get('duration_ms') or 0)/1000
        if nm in('edit','write','Edit','Write','multi_edit'):
          p=a.get('path') or a.get('file_path') or ''
          if p and not re.search(r'(^|/)tests?/|test_[^/]*\.py$|_test\.py$',p):edited.append(p)
        if nm=='bash':
          k=scope(a.get('command',''))
          if k:tests+=s
          if k=='whole':
            whole+=s
            if edited:whole_after+=s;n_after+=1
    rows.append(dict(task=task,run=run,sec=(r.get('agent_execution') or {}),tests=tests,whole=whole,whole_after=whole_after,n_after=n_after,edited=sorted(set(edited))))
import statistics
print('trials',len(rows),'with whole-after-edit',sum(1 for x in rows if x['n_after']))
print('test s total %.0f  whole %.0f  whole-after-edit %.0f'%(sum(x['tests'] for x in rows),sum(x['whole'] for x in rows),sum(x['whole_after'] for x in rows)))
top=sorted(rows,key=lambda x:-x['whole_after'])[:12]
for x in top:print('%6.0f %2d %s %s'%(x['whole_after'],x['n_after'],x['task'],x['edited'][:3]))
json.dump(rows,open('tmap_rows.json','w'),indent=0)
