"""One file with a change and the code around it, for a reviewer who gets a single request.

What a reader would open first: the changed functions in full, what they call, who calls them,
and where else the project uses the same words. No model is asked. `python pack.py ROOT > FILE`"""
import ast, collections, re, subprocess, sys
from pathlib import Path

CAP = 64_000       # characters in all, about 16,000 tokens
SHARE = {"change": 30_000, "called": 14_000, "callers": 12_000, "same words": 8_000}
TEST = re.compile(r"(^|/)(tests?|testing)/|(^|/)test_|_test\.py$|(^|/)conftest\.py$")
WORD = re.compile(r"[A-Za-z_][A-Za-z0-9_]{3,}")
DULL = set("self None True False return import from class else elif except raise with yield async await assert lambda pass break continue "
           "isinstance getattr setattr hasattr print list dict tuple str int float bool bytes object type super range enumerate zip "
           "sorted reversed filter open repr format items keys values append extend update join split strip get name value data "
           "result args kwargs path line lines text index count node table column columns key test tests this that when then not and".split())

def git(root, *a):
    return subprocess.run(["git", *a], cwd=root, capture_output=True).stdout.decode("utf-8", "replace")

class File:
    """A Python file: its lines and which lines each definition takes."""
    def __init__(self, root, name):
        self.name, self.text = name, (root / name).read_text("utf-8", "replace")
        self.lines = self.text.splitlines(); self.defs = []
        try: tree = ast.parse(self.text)
        except (SyntaxError, ValueError): return
        def walk(node, outer):
            for child in ast.iter_child_nodes(node):
                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    first = min([child.lineno, *[d.lineno for d in child.decorator_list]])
                    self.defs.append((first, child.end_lineno, [*outer, child.name], isinstance(child, ast.ClassDef)))
                    walk(child, [*outer, child.name])
                else: walk(child, outer)
        walk(tree, [])
    def around(self, line):
        """The innermost function (or class) that holds ``line``."""
        held = [d for d in self.defs if d[0] <= line <= d[1]]
        return max(held, key=lambda d: d[0], default=None)
    def show(self, first, last, marks=(), room=120):
        rows = []
        for n in range(first, last + 1):
            if last - first > room and not (n < first + 12 or any(abs(n - m) < room // 4 for m in marks)):
                if rows and rows[-1] != "      ...": rows.append("      ...")
                continue
            rows.append(f"{n:5}{'+' if n in marks else ' '} {self.lines[n - 1]}")
        return "\n".join(rows)

def changed(root):
    """Per file: the added or replaced lines as they are now; and the removed text."""
    out, gone, name, n = collections.defaultdict(list), [], None, 0
    for row in git(root, "diff", "HEAD", "-U0", "--no-color", "--no-ext-diff").splitlines():
        if row.startswith("+++ "): name = row[6:] if row[4:6] == "b/" else None
        elif row.startswith("@@"):
            m = re.search(r"\+(\d+)(?:,(\d+))?", row); n = int(m[1])
            if m[2] == "0" and name: out[name].append(-n)   # lines removed here
        elif row.startswith("+") and name: out[name].append(n); n += 1
        elif row.startswith("-") and not row.startswith("---") and not (name and TEST.search(name)): gone.append(row[1:])
    return out, gone

def pack(root):
    root = Path(root); git(root, "add", "-AN", ".")
    lines, gone = changed(root); files, parts = {}, collections.defaultdict(list)
    def load(name):
        if name not in files: files[name] = File(root, name)
        return files[name]
    source = [n for n in lines if not TEST.search(n)]; shown = collections.defaultdict(set)
    added, inside = [], []
    for name in source:
        if not name.endswith(".py") or not (root / name).is_file():
            parts["change"].append(git(root, "diff", "HEAD", "-U8", "--", name)[:6000]); continue
        f = load(name); marks = {abs(n) for n in lines[name]}; seen = []
        added += [f.lines[n - 1] for n in marks if 0 < n <= len(f.lines) and n in lines[name]]
        for n in sorted(marks):
            d = f.around(n); a, b = (d[0], d[1]) if d and not (d[3] and d[1] - d[0] > 60) else (max(1, n - 8), min(len(f.lines), n + 8))
            if d: inside.append(d[2][-1])
            if seen and a <= seen[-1][1] + 1: seen[-1][1] = max(seen[-1][1], b)
            else: seen.append([a, b])
        for a, b in seen:
            shown[name].update(range(a, b + 1))
            parts["change"].append(f"--- {name} lines {a}-{b} (+: changed)\n{f.show(a, b, marks)}")
    removed = "\n".join(gone)
    if removed: parts["change"].append("--- lines the change removed\n" + removed[:5000])
    tests = [n for n in lines if TEST.search(n)]
    if tests: parts["tests"].append(git(root, "diff", "HEAD", "-U1", "--", *tests)[:7000])

    everything = [n for n in git(root, "ls-files", "*.py").splitlines() if (root / n).is_file() and (root / n).stat().st_size < 1_000_000]
    where = collections.defaultdict(list)   # name -> its definitions
    for n in everything:
        if not TEST.search(n):
            for d in load(n).defs: where[d[2][-1]].append((n, d))
    # what the changed functions call
    bodies = "\n".join(f.lines[n - 1] for name in shown for f in [load(name)] for n in sorted(shown[name]))
    new = "\n".join(added); calls = collections.Counter(re.findall(r"(\w+)\s*\(", bodies)); first = set(re.findall(r"(\w+)", new + removed))
    for word, _ in sorted(calls.items(), key=lambda c: (c[0] not in first, c[1])):
        places = where.get(word, [])
        if word in DULL or not 1 <= len(places) <= 3: continue
        for n, d in places[:2]:
            if d[0] in shown[n]: continue
            f = load(n); last = min(d[1], d[0] + (25 if d[3] else 45)); shown[n].update(range(d[0], last + 1))
            parts["called"].append(f"--- {n} lines {d[0]}-{last}: {'.'.join(d[2])}\n{f.show(d[0], last)}")
    # who calls the changed functions, and where else the same words stand
    def places(word, fixed=False):
        out = []
        for row in git(root, "grep", "-n", "-I", "-w", "-F", "-e", word, "--", "*.py").splitlines():
            n, no, text = row.split(":", 2)
            if n in files and int(no) not in shown[n]: out.append((bool(TEST.search(n)), n, int(no), text.strip()))
        return sorted(out)
    for word in dict.fromkeys(w for w in reversed(inside) if not w.startswith("__")):
        found = places(word)
        if len(found) > 60: continue
        for test, n, no, text in found[:8]:
            if text.startswith(("import", "from")) or no in shown[n]: continue
            f = load(n); d = f.around(no); a, b = max(d[0] if d else 1, no - 10), min(d[1] if d else len(f.lines), no + 8)
            shown[n].update(range(a, b + 1)); who = ".".join(d[2]) if d else "module"
            parts["callers"].append(f"--- {n} lines {a}-{b}: {who} uses {word}\n{f.show(a, b)}")
    counted = []
    for word in dict.fromkeys(WORD.findall(removed + "\n" + new)):
        if word in DULL or word in inside: continue
        found = [p for p in places(word) if not p[0]]
        if 1 <= len(found) <= 12: counted.append((len(found), word, found))
    for _, word, found in sorted(counted, key=lambda c: c[0])[:40]:
        parts["same words"].append(f"{word}:\n" + "\n".join(f"  {n}:{no}: {t[:140]}" for _, n, no, t in found))
    heads = {"change": "THE CHANGED FUNCTIONS, as they are now", "tests": "TESTS THE CHANGE ADDED OR EDITED (diff)", "called": "WHAT THEY CALL",
             "callers": "WHO USES THEM", "same words": "WHERE ELSE THE WORDS OF THE CHANGE STAND"}
    out = []
    for kind in ("change", "tests", "called", "callers", "same words"):
        room, rows = SHARE.get(kind, 7000), []
        for p in parts[kind]:
            if room <= 0: rows.append("(more left out)"); break
            rows.append(p[:room] + ("\n(cut)" if len(p) > room else "")); room -= len(p)
        if rows: out.append(f"=== {heads[kind]}\n\n" + "\n\n".join(rows))
    return "\n\n\n".join(out)[:CAP]

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); print(pack(sys.argv[1]))
