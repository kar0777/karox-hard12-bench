"""Plants small breaks in functions the agent's patch changed (or, when too few survive, elsewhere in the changed files) and keeps
up to KEEP of them which the recorded new tests do not notice. Seeded, so a rerun plants the same. Writes /out/mutants.json."""
import ast, json, os, random, re, subprocess, time
from pathlib import Path
KEEP, TRY, LIMIT = 6, 40, 900
os.chdir('/testbed'); t0 = time.time()
case = json.load(open('/case/case.json')); args = case['args']; out = {}; info = {'tried': 0, 'noticed': 0}
subprocess.run(['git', 'apply', '--whitespace=nowarn', '/case/agent.diff'], check=True)
diff = subprocess.run(['git', 'diff', '-U0'], capture_output=True, text=True).stdout
lines = {}; cur = None
for l in diff.splitlines():
    if l.startswith('+++ '): cur = l[6:]
    elif m := re.match(r'@@ -\S+ \+(\d+)(?:,(\d+))?', l): lines.setdefault(cur, set()).update(range(int(m[1]), int(m[1]) + int(m[2] or 1) + 1))
src = [f for f in lines if f.endswith('.py') and not re.search(r'(^|/)(tests?|testing)/|(^|/)(test_[^/]*|conftest|[^/]*_test)\.py$', f)]
def edits(f):
    text = Path(f).read_text(encoding='utf-8'); raw = text.encode(); at = [0]
    for l in raw.splitlines(True): at.append(at[-1] + len(l))
    pos = lambda n: (at[n.lineno - 1] + n.col_offset, at[n.end_lineno - 1] + n.end_col_offset)
    for fn in ast.walk(ast.parse(text)):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)): continue
        near = bool(lines[f] & set(range(fn.lineno, fn.end_lineno + 1)))
        for n in ast.walk(fn):
            new = None
            if isinstance(n, ast.Return) and n.value is not None and not (isinstance(n.value, ast.Constant) and n.value.value is None): a, b = pos(n.value); new = b'None'
            elif isinstance(n, (ast.If, ast.IfExp)): a, b = pos(n.test); new = b'(not (' + raw[a:b] + b'))'
            elif isinstance(n, ast.BoolOp): a, b = pos(n); j = b' or ' if isinstance(n.op, ast.And) else b' and '; new = b'(' + j.join(b'(' + raw[slice(*pos(v))] + b')' for v in n.values) + b')'
            if new is None: continue
            t = raw[:a] + new + raw[b:]
            try: ast.parse(t)
            except SyntaxError: continue
            yield near, dict(file=f, line=n.lineno, kind=type(n).__name__, function=fn.name, text=t.decode())
found = [e for f in src for e in edits(f)]; random.Random(13).shuffle(found); found.sort(key=lambda e: not e[0]); seen = set()
extra = list(args.get('pytest_args') or []); py = (args.get('python') or 'python').split(); wd = args.get('workdir') or '.'
for near, m in found:
    if len(out) >= KEEP or info['tried'] >= TRY or time.time() - t0 > LIMIT: break
    if (m['file'], m['line'], m['kind']) in seen: continue
    seen.add((m['file'], m['line'], m['kind'])); old = Path(m['file']).read_text(encoding='utf-8'); info['tried'] += 1
    Path(m['file']).write_text(m['text'], encoding='utf-8')
    try: ok = subprocess.run([*py, '-m', 'pytest', '-q', '-x', '-p', 'no:cacheprovider', *extra, *args['new_tests']], cwd=wd, capture_output=True, timeout=120).returncode == 0
    except subprocess.TimeoutExpired: ok = False
    Path(m['file']).write_text(old, encoding='utf-8')
    if ok: out[f'm{len(out) + 1}'] = {**m, 'near': near}
    else: info['noticed'] += 1
json.dump(out, open('/out/mutants.json', 'w'))
print('\nMUTANTS ' + json.dumps({**info, 'places': len(found), 'kept': {k: {a: b for a, b in v.items() if a != 'text'} for k, v in out.items()}, 'sec': round(time.time() - t0)}))
