# $0: container peak memory per task, KaroX vs Claude Code (cgroup memory.peak, page cache included), and room for side-by-side tests.
import glob,json,os,re,statistics as st,collections
def load(run,arm):
  o={};A={}
  for p in glob.glob(run+'/*/jobs/*/*/result.json'):
    r=json.load(open(p,encoding='utf8'));A[os.path.basename(os.path.dirname(p)).lower()]=(r['task_name'].split('/')[-1],r['agent_info']['name'].replace('-hard12',''))
  for f in glob.glob(run+'/*/gw/cstats.log'):
    for l in open(f,encoding='utf8',errors='replace'):
      q=l.split()
      if len(q)<6 or not q[1].endswith('__env-main-1') or not q[4].isdigit():continue
      k=A.get(q[1][:-len('__env-main-1')])
      if k and k[1]==arm:
        c=max(int(q[3]) if q[3].isdigit() else 0,0);z=o.setdefault(k[0],[0,0,0]);z[0]=max(z[0],int(q[4])/2**20);z[1]=max(z[1],c/2**20);z[2]=max(z[2],int(q[2])/1e6 if q[2].isdigit() else 0)
  return o
if __name__=='__main__':
  K={};C={}
  for r in('duel1012h_run','duel13h_run','duel89h_run'):
    k,c=load(r,'karox6'),load(r,'claude-code');s=[t for t in k if t in c];K.update(k);C.update(c)
    print(r,len(s),'median peak MB KaroX %.0f CC %.0f'%(st.median(k[t][0] for t in s),st.median(c[t][0] for t in s)),'| median ratio %.2f'%st.median(k[t][0]/c[t][0] for t in s),'| KaroX heavier in',sum(k[t][0]>c[t][0] for t in s),'| CPU-s ratio med %.2f'%st.median(k[t][2]/max(1,c[t][2]) for t in s))
  P={os.path.basename(os.path.dirname(f))[8:]:[json.loads(l) for l in open(f,encoding='utf8')] for f in glob.glob('verify1_run/verify1-*/result.jsonl')}
  n=0;ex=[]
  for t,r in P.items():
    s=[x for x in r if x['mode']=='serial' and 'peak_mb' in x];p=[x for x in r if x['mode']=='parallel' and 'peak_mb' in x]
    if t in K and t in C and s and p:
      add=p[0]['peak_mb']-s[0]['peak_mb'];n+=1;ex.append((round((K[t][0]+max(0,add))/C[t][0],2),round(K[t][0]),round(add),round(C[t][0]),t))
  print('probe tasks with both peaks',n,'| KaroX peak + extra of 3 side by side > CC in',sum(e[0]>1 for e in ex));[print('  ',e) for e in sorted(ex,reverse=True)[:12]]
