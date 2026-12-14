import sys,collections,re,json,glob;sys.path.insert(0,'.')
from eff_common import *
K,C=load();both=sorted(t for t in K if K[t]['reward']==1 and C[t]['reward']==1)
R={}
for t in both:
    f=glob.glob(K[t]['dir']+'/agent/karox6/sessions/*/session.jsonl')[0];rs=[]
    for l in open(f,encoding='utf8'):
        e=json.loads(l);m=e.get('message') or e
        if m.get('role')=='assistant': rs.append(m.get('reasoning') or '')
    R[t]=rs
t0=both[0];print(len(R[t0]),len(K[t0]['steps']))
cnt=collections.Counter()
big=[]
for t in both:
    S=K[t]['steps'];ed=[k for k,s in enumerate(S) if any(c['kind']=='edit_src' for c in s['calls'])];a=ed[0] if ed else 999
    for k,s in enumerate(S):
        r=R[t][k] if k<len(R[t]) else ''
        nx=s['calls'][0]['kind'] if s['calls'] else 'final'
        ph='before 1st edit' if k<a else 'the 1st edit' if k==a else 'after 1st edit'
        cnt[(ph,nx)]+=s['reason'];cnt[ph]+=s['reason']
        for w in('Wait','Actually','Hmm','hidden test','upstream','Alternatively','But what if','Let me think'): cnt['w:'+w]+=len(re.findall(r'\b'+w,r,re.I if 'h' in w[:1] else 0))
        big.append((s['reason'],t,k,len(S),ph,nx,r))
for k,v in sorted(cnt.items(),key=lambda x:-x[1]): print(k,v)
big.sort(key=lambda x:-x[0])
for b in big[:14]: print(b[:6])
for j in (1,4,9): 
    b=big[j];print('=====',b[:6]);r=b[6];print(r[:1500]);print(' ...... ');print(r[len(r)//2:len(r)//2+1200]);print(' ...... ');print(r[-900:])
