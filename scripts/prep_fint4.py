import json,pathlib,re,shutil,random
B=pathlib.Path('D:/проекты/bench-wt-codex'); O=pathlib.Path('D:/early/fint4')
pool=json.load(open('D:/early/fint4_pool.json'))
r=random.Random(2); bad=sorted(k for k,v in pool.items() if v['kind']=='failed, solvable'); good=r.sample(sorted(k for k,v in pool.items() if v['solved']),28)
ids=bad+good; r.shuffle(ids); m={}
for i,t in enumerate(ids,1):
    n=f'S{i:02}'; d=O/'in'/n; d.mkdir(exist_ok=True)
    df=(B/'hard12_tasks'/t/'environment/Dockerfile').read_text(encoding='utf8')
    url,rev=re.search(r'fetch -q --depth=1 (\S+) (\w+)',df).groups()
    shutil.copy(pathlib.Path(pool[t]['dir'])/'verifier/agent.diff',d/'prior.diff'); (d/'src').write_text(url+' '+rev+'\n',newline='\n')
    shutil.copy(B/'hard12_tasks'/t/'instruction.md',d/'issue.md'); m[n]={'task':t,**{k:pool[t][k] for k in('run','dir','solved','others')}}
json.dump(m,open(O/'key.json','w'),indent=1); print(len(m),len(bad),len(good))
