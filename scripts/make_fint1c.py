"""fint1c: the control of fint1. The ten failed tasks again, with the patch but without the reviewer's findings."""
import json, pathlib, shutil
B = pathlib.Path(__file__).parents[1]
HEAD = '\n\n---\nAnother engineer has already worked on this issue: '
NOTE = HEAD + '''their change is in the working tree, uncommitted (see `git diff HEAD`). Nobody has reviewed it yet.

It can be wrong. Check it against the issue and the code. Repair what is really wrong, with the smallest change that does it, and leave the rest of the change as it is. When nothing is wrong, change nothing.
'''
names = []
for old, row in json.load(open(B / 'data/fint1_key.json', encoding='utf8')).items():
    if row['solved_before']: continue
    new = 'fintc-' + old[6:]; dst = B / 'hard12_tasks' / new
    shutil.copytree(B / 'hard12_tasks' / old, dst, dirs_exist_ok=True)
    text = (dst / 'instruction.md').read_text(encoding='utf8'); assert text.count(HEAD) == 1, old
    (dst / 'instruction.md').write_text(text.split(HEAD)[0] + NOTE, encoding='utf8', newline='\n')
    toml = (dst / 'task.toml').read_text(encoding='utf8'); assert f'hard12/{old}' in toml
    (dst / 'task.toml').write_text(toml.replace(f'hard12/{old}', f'hard12/{new}'), encoding='utf8', newline='\n')
    names.append(f'hard12_tasks/{new}')
(B / 'data/sets/fint1c.txt').write_text('\n'.join(names) + '\n', newline='\n')
print(len(names))
