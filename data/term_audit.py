# $0: trials on projects whose help tests break under TERM=dumb (set by KaroX for every command): solves and time per arm
import glob,json,collections,datetime as d
f=lambda s:d.datetime.fromisoformat(s.replace('Z','+00:00')).timestamp();o=collections.defaultdict(list)
for p in glob.glob('*_run/*/jobs/*/*/result.json'):
  r=json.load(open(p,encoding='utf8'));t=r['task_name'].split('/')[-1]
  if not any(k in t for k in('cyclopts','typer','rich')):continue
  x=r.get('agent_execution')or{};w=f(x['finished_at'])-f(x['started_at']) if x.get('finished_at') else 0
  a=r['agent_info']['name'].replace('-hard12','');a='karox' if a.startswith('karox') else a
  o[t,a].append((float(((r.get('verifier_result')or{}).get('rewards')or{}).get('reward')or 0),w))
for k,v in sorted(o.items()):print(k,len(v),'solved %.2f'%(sum(a for a,b in v)/len(v)),'mean s %.0f'%(sum(b for a,b in v)/len(v)))
