# $0: the slowest commands of KaroX dev8 and Claude Code on the tasks with the largest gap
import glob,json,os,math
import phase_audit as P
m=P.m;K={};C={}
def ev(run,arm,D):
  for rp in glob.glob(run+'/*/jobs/*/*/result.json'):
    r=json.load(open(rp,encoding='utf8'));nm=r['agent_info']['name'].replace('-hard12','')
    if nm!=arm:continue
    x=r['agent_execution'];ad=os.path.dirname(rp)+'/agent'
    D[r['task_name'].split('/')[-1]]=(m.T(x['finished_at'])-m.T(x['started_at']),lambda ad=ad,nm=nm:sorted(m.cc(ad) if 'claude' in nm else m.kx(ad)))
for a in(('rt1_run','karox6b'),('rt1r_run','karox6b'),('tc1h_run','karox6'),('duel89h_run','karox6')):ev(*a,K)
for r in('duel89h_run','duel1012h_run','duel13h_run'):ev(r,'claude-code',C)
ks=sorted((k for k in K if k in C),key=lambda k:-(K[k][0]-C[k][0]))
tot=sum(K[k][0]-C[k][0] for k in ks);print('sum of gaps s %.0f'%tot)
for k in ks[:14]:
  print(f'## {k[4:50]} KaroX {K[k][0]:.0f} s, CC {C[k][0]:.0f} s')
  for n,D in(('K',K),('C',C)):
    e=D[k][1]();print('  ',n,len(e),'steps;',' || '.join(f"{b-a:.0f}s {(' '.join(c.split()))[:130]}" for a,b,t,c,o in sorted(e,key=lambda z:z[0]-z[1])[:4]))
