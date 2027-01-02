You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

Relative `PYTHONPATH` in `set_env` points at the start folder while tox looks up the interpreter

With `PYTHONPATH = src` in `set_env`, the test commands import from `<tox_root>/src`, because they run in `change_dir`. Before that, tox hands the same `set_env` values to virtualenv and python-discovery, whose interpreter probe runs in the folder tox was started from. Started with `-c` from another folder and with an empty python-discovery cache, the probe imports `src/sitecustomize.py` from the start folder.

### Affected code

At `main` commit `a42e1c5d753a9522c6c802c4c94621e66c847be4`:

- [`virtualenv_env_vars`](https://github.com/tox-dev/tox/blob/a42e1c5d753a9522c6c802c4c94621e66c847be4/src/tox/tox_env/python/virtual_env/api.py#L225-L243) copies `environment_variables`, with `set_env` values as written, into the environment for virtualenv.
- [`_create_imported_session`](https://github.com/tox-dev/tox/blob/a42e1c5d753a9522c6c802c4c94621e66c847be4/src/tox/tox_env/python/virtual_env/api.py#L263-L271) passes that mapping to virtualenv's `session_via_cli`, and [`_create_subprocess_session`](https://github.com/tox-dev/tox/blob/a42e1c5d753a9522c6c802c4c94621e66c847be4/src/tox/tox_env/python/virtual_env/api.py#L245-L250), used with `virtualenv_spec`, passes it to `get_interpreter`; both look up the interpreter through a python-discovery probe.
- [`_target_marker_environment`](https://github.com/tox-dev/tox/blob/a42e1c5d753a9522c6c802c4c94621e66c847be4/src/tox/tox_env/python/runner.py#L208-L213) passes `environment_variables` to another probe the same way.

### Mechanism

1. `tox -c ../project/tox.ini run -e py` runs from `/tmp/demo/start`, and `tox_root` is `/tmp/demo/project`.
1. tox puts `PYTHONPATH=src` into the probe's environment. The probe's Python resolves `src` against its working folder, `/tmp/demo/start`, and imports `/tmp/demo/start/src/sitecustomize.py` at startup.
1. The test command runs in `tox_root`, so the same `PYTHONPATH=src` finds `/tmp/demo/project/src/mylib.py`.

[#4291](https://github.com/tox-dev/tox/pull/4291) anchored relative paths in path settings to `tox_root`; `PYTHONPATH` is a `set_env` value, which tox passes on as text.

### Reproduction

`repro.sh` creates a project with `PYTHONPATH = src`, puts a `src/sitecustomize.py` that logs each import in a separate start folder, and runs tox from there with a fresh `HOME`, so python-discovery has no cached interpreter:

```bash
mkdir -p /tmp/demo/project/src /tmp/demo/start/src && cd /tmp/demo
echo 'VALUE = 1' > project/src/mylib.py
cat > project/tox.ini <<'INI'
[testenv]
package = skip
set_env =
    PYTHONPATH = src
commands = python -c "import mylib; print('command imported', mylib.__file__)"
INI
# a sitecustomize.py in the start directory that records who imported it
printf 'import sys\nopen("/tmp/demo/imported.log", "a").write(f"{__file__} imported by {sys.argv[0]}\\n")\n' > start/src/sitecustomize.py
cd start
echo '$ cd /tmp/demo/start && tox -c ../project/tox.ini run -e py'
HOME=$(mktemp -d) tox -c ../project/tox.ini run -e py 2>&1 | grep -E '^command imported|py: (OK|FAIL)'
echo '$ cat /tmp/demo/imported.log'
cat /tmp/demo/imported.log
```

I ran it with `bash` in a container without network access (`podman run --rm --network=none`), on images built from `main` at `a42e1c5d` and from release 4.68.3, with tox installed in `/opt/venv` on Python 3.15. Both printed the same lines; this is `main`:

```text
$ cd /tmp/demo/start && tox -c ../project/tox.ini run -e py
command imported /tmp/demo/project/src/mylib.py
  py: OK (0.25=setup[0.24]+cmd[0.01] seconds)
$ cat /tmp/demo/imported.log
/tmp/demo/start/src/sitecustomize.py imported by /opt/venv/lib/python3.15/site-packages/python_discovery/_py_info_collect.py
```

Expected: no file from `/tmp/demo/start` is imported. Relative entries of path variables that `set_env` defines, such as `PYTHONPATH`, resolve against `tox_root` before tox hands them to virtualenv or python-discovery, so the probe sees the folder the commands see.

### Impact

Projects with a relative `PYTHONPATH` in `set_env`, when tox starts outside `tox_root` through `-c`, with an empty interpreter cache, as in a fresh CI container. The interpreter probe then imports modules from the start folder, and a `src/sitecustomize.py` there runs during environment creation.

- Reproducibility: moderate. It needs a relative path in `set_env`, a start outside `tox_root`, and a cold python-discovery cache.
- Exposure: niche. A relative `PYTHONPATH` alone does not trigger it; tox must also start outside the project with an empty cache.

### Credits

Reported by Anthropic's OSS Scanner: ANT-2026-RZIB2T1E.

