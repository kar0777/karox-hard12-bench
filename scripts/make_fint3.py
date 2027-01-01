"""fint3: as fint1, with the findings of a reviewer who got one packed file (pack_review.py) in one request.
Writes hard12_tasks/fint3-*; needs D:/early/fint3 (key.json, out/A?.jsonl)."""
import glob, json, pathlib, random, shutil
B = pathlib.Path(__file__).parents[1]; E = pathlib.Path('D:/early/fint3')
key = json.load(open(E / 'key.json')); trials = json.load(open(B / 'data/duel48h_eval.json', encoding='utf8'))['trials']
P = {}
for f in sorted(glob.glob(str(E / 'out/A?.jsonl'))):
    for line in open(f, encoding='utf8'):
        if line.strip(): d = json.loads(line); P[d['id']] = d
assert sorted(P) == sorted(key), sorted(set(key) ^ set(P))
NOTE = '''

---
Another engineer has already worked on this issue: their change is in the working tree, uncommitted (see `git diff HEAD`). A reviewer has read it, without running anything, and reports:

{faults}

The reviewer can be wrong. Check each point against the issue and the code. Repair what is really wrong, with the smallest change that does it, and leave the rest of the change as it is. When nothing is wrong, change nothing.
'''
ids = [i for i in sorted(P) if P[i]['faults']]; random.Random(4).shuffle(ids); names, rows = [], {}
for i in ids:
    old = key[i]['task']; new = 'fint3-' + old[4:]; src, dst = B / 'hard12_tasks' / old, B / 'hard12_tasks' / new
    shutil.copytree(src, dst, dirs_exist_ok=True)
    shutil.copy(B / trials[old + '|karox6']['dir'].replace('\\', '/') / 'verifier/agent.diff', dst / 'environment/prior.diff')
    df = (dst / 'environment/Dockerfile').read_text(encoding='utf8'); mark = 'COPY karo_relay.py'
    assert df.count(mark) == 1, old
    df = df.replace(mark, "COPY prior.diff /opt/prior.diff\nRUN cd /testbed && git apply --whitespace=nowarn --exclude='*package-lock.json' /opt/prior.diff && rm /opt/prior.diff\n" + mark)
    (dst / 'environment/Dockerfile').write_text(df, encoding='utf8', newline='\n')
    t = (dst / 'instruction.md').read_text(encoding='utf8')
    (dst / 'instruction.md').write_text(t.rstrip() + NOTE.format(faults='\n'.join('- ' + str(x) for x in P[i]['faults'])), encoding='utf8', newline='\n')
    toml = (dst / 'task.toml').read_text(encoding='utf8'); assert f'hard12/{old}' in toml
    (dst / 'task.toml').write_text(toml.replace(f'hard12/{old}', f'hard12/{new}'), encoding='utf8', newline='\n')
    names.append(f'hard12_tasks/{new}'); rows[new] = {'solved_before': bool(key[i]['solved']), 'p_correct': P[i]['p_correct'], 'faults': P[i]['faults']}
(B / 'data/sets/fint3.txt').write_text('\n'.join(names) + '\n', newline='\n')
json.dump(rows, open(B / 'data/fint3_key.json', 'w', encoding='utf8'), indent=1)
json.dump({key[i]['task']: {'solved': key[i]['solved'], **P[i]} for i in sorted(P)}, open(B / 'data/fint3_review.json', 'w', encoding='utf8'), indent=1)
bad = [i for i in P if not key[i]['solved']]; good = [i for i in P if key[i]['solved']]
print(len(names), 'to repair; faults in', sum(bool(P[i]['faults']) for i in bad), 'of', len(bad), 'failed and', sum(bool(P[i]['faults']) for i in good), 'of', len(good), 'solved')
