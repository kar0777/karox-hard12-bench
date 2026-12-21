# $0: how much of the time gap KaroX dev8 / Claude Code (Haiku) comes from the TERM=dumb projects
import math,statistics as st,random
import phase_audit as P
K={};C={}
for run,arm in(('rt1_run','karox6b'),('rt1r_run','karox6b'),('tc1h_run','karox6'),('duel89h_run','karox6')):K.update(P.load(run,arm))
for run in('duel89h_run','duel1012h_run','duel13h_run'):C.update(P.load(run,'claude-code'))
ks=[k for k in K if k in C];g=lambda s:math.exp(st.mean(math.log(K[k]['wall']/C[k]['wall']) for k in s))
cy=[k for k in ks if 'cyclopts' in k];no=[k for k in ks if k not in cy]
print('all',len(ks),'%.3f'%g(ks),'| cyclopts',len(cy),'%.2f'%g(cy),'| without %.3f'%g(no))
by={}
for k in ks:by.setdefault('-'.join(k.split('-')[1:-1]),[]).append(math.log(K[k]['wall']/C[k]['wall']))
print('projects by share of the gap (sum of log ratios):')
for p,v in sorted(by.items(),key=lambda z:-sum(z[1]))[:18]:print(f'  {p:44} n={len(v)} geo {math.exp(st.mean(v)):.2f} share {sum(v)/sum(sum(x) for x in by.values()):.2f}')
