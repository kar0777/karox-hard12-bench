"""fint2: as fint1, but with the cheap review: one doubt per patch, from the task text and the patch alone (escal1, first pass).
All 20 failed and 20 random solved KaroX patches of duel48h. Writes hard12_tasks/fint2-*; needs D:/early/esc."""
import glob, json, pathlib, random, shutil
B = pathlib.Path(__file__).parents[1]; E = pathlib.Path('D:/early/esc')
key = json.load(open(E / 'key.json')); trials = json.load(open(B / 'data/duel48h_eval.json', encoding='utf8'))['trials']
P = {}
for f in sorted(glob.glob(str(E / 'a?.md'))):
    for line in open(f, encoding='utf8'):
        if line.strip().startswith('{'):
            d = json.loads(line); P[d['task']] = d
NOTE = '''

---
Another engineer has already worked on this issue: their change is in the working tree, uncommitted (see `git diff HEAD`). A reviewer has read it, without running anything and without seeing the rest of the project, and names what is most likely wrong, if anything is:

- {doubt}

The reviewer can be wrong. Check each point against the issue and the code. Repair what is really wrong, with the smallest change that does it, and leave the rest of the change as it is. When nothing is wrong, change nothing.
'''
bad = sorted(k for k in P if not key[k]['solved']); good = sorted(k for k in P if key[k]['solved'])
pick = bad + sorted(random.Random(1).sample(good, 20)); random.Random(2).shuffle(pick)  # mixed, so that a broken-off run still tells of both
names, rows = [], {}
for k in pick:
    old = key[k]['task']; new = 'fint2-' + old[4:]; src, dst = B / 'hard12_tasks' / old, B / 'hard12_tasks' / new
    shutil.copytree(src, dst, dirs_exist_ok=True)
    shutil.copy(B / trials[old + '|karox6']['dir'].replace('\\', '/') / 'verifier/agent.diff', dst / 'environment/prior.diff')
    df = (dst / 'environment/Dockerfile').read_text(encoding='utf8'); mark = 'COPY karo_relay.py'
    assert df.count(mark) == 1, old
    df = df.replace(mark, "COPY prior.diff /opt/prior.diff\nRUN cd /testbed && git apply --whitespace=nowarn --exclude='*package-lock.json' /opt/prior.diff && rm /opt/prior.diff\n" + mark)
    (dst / 'environment/Dockerfile').write_text(df, encoding='utf8', newline='\n')
    t = (dst / 'instruction.md').read_text(encoding='utf8')
    (dst / 'instruction.md').write_text(t.rstrip() + NOTE.format(doubt=P[k]['doubt']), encoding='utf8', newline='\n')
    toml = (dst / 'task.toml').read_text(encoding='utf8'); assert f'hard12/{old}' in toml
    (dst / 'task.toml').write_text(toml.replace(f'hard12/{old}', f'hard12/{new}'), encoding='utf8', newline='\n')
    names.append(f'hard12_tasks/{new}'); rows[new] = {'solved_before': bool(key[k]['solved']), 'p_correct': P[k]['p_correct'], 'faults': [P[k]['doubt']]}
(B / 'data/sets/fint2.txt').write_text('\n'.join(names) + '\n', newline='\n')
json.dump(rows, open(B / 'data/fint2_key.json', 'w', encoding='utf8'), indent=1)
print(len(names), sum(r['solved_before'] for r in rows.values()), 'solved before')
