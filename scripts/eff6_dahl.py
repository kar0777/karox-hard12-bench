"""eff6 on the Dahl GLM lane (prereg data/prereg/eff6.md + Dahl addendum). Streams every request; keys from env only.
python3 scripts/eff6_dahl.py probes/eff6_states.json.gz out.jsonl SAMPLES"""
import gzip,json,os,sys,time,threading,queue,urllib.request,urllib.error
D=json.load(gzip.open(sys.argv[1],'rt',encoding='utf8'));OUT=sys.argv[2];N=int(sys.argv[3])
KEYS=[v for k,v in sorted(os.environ.items()) if k.startswith('DAHL_API_KEY') and v]
URL='https://inference.dahl.global/v1/chat/completions';MODEL='zai-org/GLM-5.3-Flash'
jobs=queue.Queue()
for s in range(N):
    for st in D['states']:
        for c in 'ABC': jobs.put((st['id'],s,c))
byid={st['id']:st for st in D['states']};lock=threading.Lock();stats={'ok':0,'429':0,'err':0}
def one(key,sid,c):
    body=json.dumps({'model':MODEL,'temperature':1.0,'top_p':0.95,'max_tokens':32768,'reasoning_effort':'max','stream':True,'stream_options':{'include_usage':True},
        'tools':[{'type':'function','function':t['function']} if 'function' in t else t for t in D['tools']],'messages':[{'role':'system','content':D['system'][c]}]+byid[sid]['messages']}).encode()
    req=urllib.request.Request(URL,data=body,headers={'Authorization':'Bearer '+key,'Content-Type':'application/json','User-Agent':'probe/1'})
    t=time.time();rc=0;tc=0;txt=0;usage=None;fin=None
    with urllib.request.urlopen(req,timeout=900) as r:
        for line in r:
            line=line.strip()
            if not line.startswith(b'data:') or line==b'data: [DONE]': continue
            e=json.loads(line[5:])
            if e.get('usage'): usage=e['usage']
            for ch in e.get('choices') or []:
                d=ch.get('delta') or {};rc+=len(d.get('reasoning_content') or d.get('reasoning') or '');txt+=len(d.get('content') or '');tc+=len(d.get('tool_calls') or [])
                fin=ch.get('finish_reason') or fin
    u=usage or {};det=u.get('completion_tokens_details') or {}
    return dict(k=[sid,s,c],reason_chars=rc,reason_tokens=det.get('reasoning_tokens'),out=u.get('completion_tokens'),inp=u.get('prompt_tokens'),text_chars=txt,tool_deltas=tc,finish=fin,sec=round(time.time()-t,1))
def worker(key):
    while True:
        try: sid,s,c=jobs.get_nowait()
        except queue.Empty: return
        for a in range(8):
            try:
                r=one(key,sid,c);r['k'][1]=s
                with lock:
                    open(OUT,'a').write(json.dumps(r)+'\n');stats['ok']+=1;print(stats,r['k'],r['reason_chars'],r['out'],r['finish'],flush=True)
                break
            except urllib.error.HTTPError as e:
                b=e.read()[:160]
                with lock: stats['429' if e.code==429 else 'err']+=1
                if e.code==401: print('401 on a key');return
                time.sleep(min(60,10*(a+1)))
            except Exception as e:
                with lock: stats['err']+=1;print(type(e).__name__,str(e)[:100],flush=True)
                time.sleep(10*(a+1))
        else: print('lost',sid,s,c,flush=True)
ts=[threading.Thread(target=worker,args=(k,)) for k in KEYS for _ in range(3)]
print('keys',len(KEYS),'workers',len(ts),'jobs',jobs.qsize(),flush=True)
for t in ts: t.start()
for t in ts: t.join()
print('done',stats)
