# $0: final phase as one final_check call, with a limit on its length (partial results at the limit)
import sys,glob,json,os,re,math,statistics as st,importlib
import importlib.util
here=os.path.dirname(os.path.abspath(__file__));sys.argv=['x']
s=open('verify1_eval.py',encoding='utf8').read()
s=s[s.index('def load(n):'):s.index("H=g(")].replace("w12=w-sum(z[0]-cmdcost(z,c) for z in L)","w12=w").replace("tc=sum(cmdcost(z,c) for z in C)","tc=sum(z[0] for z in C)").replace("min(tc,max(runs or [0])*c)","min(tc,CAP,max(runs or [0])*c)").replace("import io,contextlib","import io,contextlib")
for cap in(1e9,300,180,120):
  G={'CAP':cap,'s':0,'c':1.04,'os':os,'here':here,'sys':sys,'json':json,'glob':glob,'re':re,'st':st,'importlib':importlib,'math':math};exec(s,G);o=G['out']
  f=lambda p:math.exp(st.mean(math.log(p*z[2]/z[0]+1-p) for z in o))
  print(f"limit {cap if cap<1e8 else 'none':>5}: geo x{G['g'](lambda z:z[2]):.3f} (half use ~{f(.5):.3f}) | total time x{sum(z[2] for z in o)/sum(z[0] for z in o):.3f}")
