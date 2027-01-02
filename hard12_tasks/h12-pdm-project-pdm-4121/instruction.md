You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

`pdm import` puts editable Pipfile packages in `[project]`, where `pdm lock` skips them

### Describe the bug

When a Pipfile has an editable package under `[packages]`, `pdm import` writes it as `-e file:///...` into `[project] dependencies`. That is not a valid PEP 508 string, and PDM itself skips it: `pdm lock` prints a warning, reports success and leaves the package out of `pdm.lock`.

### To reproduce

```console
$ mkdir mylib
$ printf '[project]\nname = "mylib"\nversion = "0.1.0"\n' > mylib/pyproject.toml
$ printf '[packages]\nidna = "*"\nmylib = {path = "./mylib", editable = true}\n' > Pipfile
$ pdm import Pipfile
$ pdm lock
```

`pyproject.toml` after the import:

```toml
dependencies = [
    "idna",
    "-e file:///${PROJECT_ROOT}/mylib#egg=mylib",
]
```

`pdm lock`:

```
WARNING: Skipping editable dependency -e file:///${PROJECT_ROOT}/mylib#egg=mylib in the [project] table. Please move it to the [tool.pdm.dev-dependencies] table
Changes are written to pdm.lock.
  0:00:00 🔒 Lock successful.
```

`idna` is the only package in `pdm.lock`.

### Expected Behavior

The editable package goes to the dev dependencies, as it does when importing a `requirements.txt` with `-e ./mylib` (#1674), or it becomes a normal path dependency, as Poetry's `develop = true` does in the main dependencies.

### Environment Information

```
PDM version:
  2.30.0
Python Interpreter:
  .venv/bin/python (3.13)
{
  "implementation_name": "cpython",
  "implementation_version": "3.13.18",
  "os_name": "posix",
  "platform_machine": "x86_64",
  "platform_system": "Linux",
  "python_full_version": "3.13.18",
  "platform_python_implementation": "CPython",
  "python_version": "3.13",
  "sys_platform": "linux"
}
```

### Verbose Command Output

_No response_

### Additional Context

`src/pdm/formats/pipfile.py` is the same on main (512b6a5) as in 2.30.0.

### Are you willing to submit a PR to fix this bug?

- [ ] Yes, I would like to submit a PR.
