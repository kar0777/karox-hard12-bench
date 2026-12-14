"""Primary metric of prereg codex12, written before the codex12r results.
    python codex12_pair.py <karox run dir> <codex run dir> [<codex re-run dir> ...]
Validity = trio_report.py, plus what the prereg names and that script cannot see: a trial the watchdog
cancelled, and a Codex run that ended in turn.failed (the adapter hides its exit code), are void
unless solved. Later dirs replace earlier trials of a task."""
import glob,json,os,random,subprocess,sys,collections,math
H=os.path.dirname(os.path.abspath(__file__))
roots=glob.glob(sys.argv[1]+'/trial-*-karox6')+[d for a in sys.argv[2:] for d in sorted(glob.glob(a+'/trial-*-codex'))]
out=os.path.join(H,'codex12_pair_trio.json')
subprocess.run([sys.executable,os.path.join(H,'..','scripts','trio_report.py'),*roots,'--json',out,'--price','0.15,0.03,0.50'],check=True)
extra={}
for d in roots:
    for p in sorted(glob.glob(d+'/jobs/*/*/result.json')):
        r=json.load(open(p,encoding='utf8')); t=r['task_name'].split('/')[-1]; arm='codex' if d.endswith('codex') else 'karox6'
        rew=((r.get('verifier_result') or {}).get('rewards') or {}).get('reward'); why=None
        if (r.get('exception_info') or {}).get('exception_type')=='CancelledError': why='cancelled'
        elif rew is None: why='no verifier result'
        elif arm=='codex' and rew<1:
            c=glob.glob(os.path.dirname(p)+'/agent/codex.jsonl'); s=open(c[0],encoding='utf8',errors='replace').read() if c else ''
            if '"type":"turn.failed"' in s: why='turn.failed'
            elif '"type":"turn.completed"' not in s: why='no turn.completed'
        extra[(t,arm)]=why
pairs=[]
for r in json.load(open(out,encoding='utf8'))['rows']:
    v=list(r['void'])+[f'{a}:{extra.get((r["task"],a))}' for a in('karox6','codex') if extra.get((r['task'],a))]
    if v: print('VOID',r['task'],v)
    else: pairs.append((r['karox6'],r['codex'],r['karox6_agent_s'],r['codex_agent_s'],r['task']))
n=len(pairs); k=sum(p[0] for p in pairs); c=sum(p[1] for p in pairs)
rng=random.Random(12); d=[p[0]-p[1] for p in pairs]
bs=sorted(sum(rng.choices(d,k=n)) for _ in range(10000)) if n else [0]*10000
print(f'\nvalid {n}; KaroX {k}, Codex {c}; diff {k-c:+d}, 95% CI [{bs[249]:+d}, {bs[9749]:+d}]')
print('only KaroX:',[p[4] for p in pairs if p[0]>p[1]]); print('only Codex:',[p[4] for p in pairs if p[1]>p[0]])
if n: print('agent time ratio KaroX/Codex, geo mean (different runners): %.2f'%math.exp(sum(math.log(max(p[2],1)/max(p[3],1)) for p in pairs)/n))
