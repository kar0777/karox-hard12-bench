You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

generate_html_docs() raises KeyError on short-first command aliases like (-c, check)

`generate_html_docs()` raises `KeyError` when a command has a short alias listed before its long name (e.g. `name=("-c", "check")` or `name=("-c", "--check")`). `generate_markdown_docs()` and `generate_rst_docs()` both work on the same app.

### Reproduction

```python
from cyclopts import App
from cyclopts.docs.html import generate_html_docs
from cyclopts.docs.markdown import generate_markdown_docs
from cyclopts.docs.rst import generate_rst_docs

app = App(name="myapp")

@app.command(name=("-c", "check"))
def check():
    """Run checks."""

assert "check" in generate_markdown_docs(app)
assert "check" in generate_rst_docs(app)
generate_html_docs(app)
# KeyError: ('myapp', 'check')
```

Same with `name=("-c", "--check")` → `KeyError: ('myapp', '--check')`.

### Environment

- Cyclopts `main` (`6ec7f70`)
- Python `3.12.15`, Windows 11 x64

