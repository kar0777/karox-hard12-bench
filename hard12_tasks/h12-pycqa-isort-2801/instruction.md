You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

add_imports re-adds the import on every run when the file contains an `# isort: off` block (not idempotent)

###  Description
When using isort --add-import on a Python file containing an # isort: off / # isort: on block, repeatedly executing the same command inserts duplicate copies of the specified import.

This behaviour does not occur when the file does not contain an isort: off block.

### Steps to reproduce
```bash
python3 -m venv venv && source venv/bin/activate
pip install isort
printf '# isort: off\nimport b\nimport a\n# isort: on\n' > m.py

isort --add-import "import foo" m.py   # run 1
isort --add-import "import foo" m.py   # run 2
isort --add-import "import foo" m.py   # run 3
cat m.py
isort --check-only --add-import "import foo" m.py; echo "exit code: $?"
```
The same happens with `add_imports = ["import foo"]` under `[tool.isort]`
in `pyproject.toml` and a plain `isort m.py`.

###  Expected behaviour
The import should be added only once. Subsequent executions should leave the file unchanged. Running --check-only with the same --add-import argument should exit with code 0 after the first successful insertion.

###  Actual behaviour
Each run adds another `import foo` line (isort prints "Fixing" every time):

```python
# isort: off
import b
import foo
import foo
import foo
import a
# isort: on
```
`--check-only` exits 1 every time:
`ERROR: m.py Imports are incorrectly sorted and/or formatted.`

###  Control
- Without the `# isort: off` / `# isort: on` lines (just `import b` and
  `import a`), `import foo` is added once, later runs change nothing, and
  `--check-only` exits 0.
- `# isort: split` and `# isort: skip_file` do not trigger the problem.
- Workaround: putting `# isort: dont-add-imports` at the top of the file
  stops it.

###  Impact
Files are silently modified on every run. With `add_imports` set in a
pre-commit hook or CI, affected files can never pass `--check-only`, and
duplicate imports accumulate.

###  Environment
- isort 9.0.2 (PyPI wheel) and 10.0.0b4.dev1 (`main`, installed from git): both reproduce
- Python 3.14.4
- Ubuntu 26.04.1 LTS on WSL2 (Linux 6.18.33.2-microsoft-standard-WSL2, x86_64)
- pip 25.1.1
