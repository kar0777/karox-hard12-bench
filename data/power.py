import json,glob,math,statistics as st,collections
import phase_audit as P
T={}
for rp in glob.glob('tc1h_run/*/jobs/*/*/result.json')+glob.glob('ts1_run/*/jobs/*/*/result.json'):
    r=json.load(open(rp,encoding='utf8'));x=r.get('agent_execution') or {}
    if not x.get('finished_at'):continue
    run=rp.replace('\\','/').split('/')[0];a=r['agent_info']['name'].replace('-hard12','')
    T[run,r['task_name'],a]=P.m.T(x['finished_at'])-P.m.T(x['started_at'])
for run in('tc1h_run','ts1_run'):
    d=[math.log(T[run,t,'karox6b']/T[run,t,'karox6']) for (q,t,a) in T if q==run and a=='karox6' and (run,t,'karox6b') in T]
    if len(d)<3:print(run,'pairs',len(d));continue
    s=st.stdev(d);print(run,'pairs',len(d),'ratio %.2f'%math.exp(st.mean(d)),'sd log %.2f'%s)
    for e in(.9,.85,.8,.75,.7):print('  effect',e,'pairs for 80%% power (two-sided 5%%): %d'%math.ceil((2.8*s/math.log(e))**2))
