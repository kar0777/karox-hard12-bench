"""fint1: the recorded Haiku patch lies in the working tree, a strong model's findings in the task text.
Writes hard12_tasks/fint1-* and data/sets/fint1.txt; needs D:/early/esc (key.json, c??.md)."""
import glob, json, os, pathlib, re, shutil
B = pathlib.Path(__file__).parents[1]; E = pathlib.Path('D:/early/esc')
key = json.load(open(E / 'key.json')); trials = json.load(open(B / 'data/duel48h_eval.json', encoding='utf8'))['trials']
P = {}
for f in sorted(glob.glob(str(E / 'c??.md'))):
    for line in open(f, encoding='utf8'):
        line = line.strip().strip('`')
        if line.startswith('{'):
            d = json.loads(line)
            if d.get('task') in key and 'p_correct' in d: P[d['task']] = d
NOTE = '''

---
Another engineer has already worked on this issue: their change is in the working tree, uncommitted (see `git diff HEAD`). A reviewer has read it, without running anything, and reports:

{faults}

The reviewer can be wrong. Check each point against the issue and the code. Repair what is really wrong, with the smallest change that does it, and leave the rest of the change as it is. When nothing is wrong, change nothing.
'''
names, rows = [], {}
for k, d in sorted(P.items()):
    if not d['faults']: continue
    old = key[k]['task']; new = 'fint1-' + old[4:]; src, dst = B / 'hard12_tasks' / old, B / 'hard12_tasks' / new
    shutil.copytree(src, dst, dirs_exist_ok=True)
    diff = B / trials[old + '|karox6']['dir'].replace('\\', '/') / 'verifier/agent.diff'
    shutil.copy(diff, dst / 'environment/prior.diff')
    df = (dst / 'environment/Dockerfile').read_text(encoding='utf8'); mark = 'COPY karo_relay.py'
    assert df.count(mark) == 1, old
    df = df.replace(mark, 'COPY prior.diff /opt/prior.diff\nRUN cd /testbed && git apply --whitespace=nowarn --exclude='*package-lock.json' /opt/prior.diff && rm /opt/prior.diff\n' + mark)
    (dst / 'environment/Dockerfile').write_text(df, encoding='utf8', newline='\n')
    t = (dst / 'instruction.md').read_text(encoding='utf8')
    (dst / 'instruction.md').write_text(t.rstrip() + NOTE.format(faults='\n'.join('- ' + str(x) for x in d['faults'])), encoding='utf8', newline='\n')
    toml = (dst / 'task.toml').read_text(encoding='utf8'); assert f'hard12/{old}' in toml
    (dst / 'task.toml').write_text(toml.replace(f'hard12/{old}', f'hard12/{new}'), encoding='utf8', newline='\n')
    names.append(f'hard12_tasks/{new}'); rows[new] = {'solved_before': bool(key[k]['solved']), 'p_correct': d['p_correct'], 'faults': d['faults']}
(B / 'data/sets/fint1.txt').write_text('\n'.join(names) + '\n', newline='\n')
json.dump(rows, open(B / 'data/fint1_key.json', 'w', encoding='utf8'), indent=1)
print(len(names), sum(r['solved_before'] for r in rows.values()), 'solved before')
