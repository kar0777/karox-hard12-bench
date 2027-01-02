You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

Basic HTTP auth not working since `v9.14.0`

### Describe the problem

Generating a template with `copier copy` or `run_copy()` does not work with embedded credentials in the source path since `v9.14.0` but works fine in prior versions.


### Template

Any template compatible with Copier v9

### To Reproduce

Run `copier copy template_src destination_path` where `template_src` is a remote URL with embedded credentials (basic auth). For example:

```sh
copier copy https://x-access-token:${{ MY_TOKEN }}@github.com/valentinoli/my-copier-template.git ./target-path
```

### Logs

```console
Traceback (most recent call last):
  File "/home/runner/.local/share/hatch/env/virtual/repo/9GJwBYEQ/test/bin/copier", line 10, in <module>
    sys.exit(CopierApp.run())
             ~~~~~~~~~~~~~^^
  File "/home/runner/.local/share/hatch/env/virtual/repo/9GJwBYEQ/test/lib/python3.14/site-packages/plumbum/cli/application.py", line 631, in run
    inst, retcode = subapp.run(argv, exit=False)
                    ~~~~~~~~~~^^^^^^^^^^^^^^^^^^
  File "/home/runner/.local/share/hatch/env/virtual/repo/9GJwBYEQ/test/lib/python3.14/site-packages/plumbum/cli/application.py", line 626, in run
    retcode = inst.main(*tailargs)
  File "/home/runner/.local/share/hatch/env/virtual/repo/9GJwBYEQ/test/lib/python3.14/site-packages/copier/_cli.py", line 275, in main
    return _handle_exceptions(inner)
  File "/home/runner/.local/share/hatch/env/virtual/repo/9GJwBYEQ/test/lib/python3.14/site-packages/copier/_cli.py", line 80, in _handle_exceptions
    exit_code = method()
  File "/home/runner/.local/share/hatch/env/virtual/repo/9GJwBYEQ/test/lib/python3.14/site-packages/copier/_cli.py", line 257, in inner
    run_copy(
    ~~~~~~~~^
        template_src,
        ^^^^^^^^^^^^^
    ...<13 lines>...
        skip_tasks=self.skip_tasks,
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^
    )
    ^
  File "/home/runner/.local/share/hatch/env/virtual/repo/9GJwBYEQ/test/lib/python3.14/site-packages/copier/_main.py", line 1527, in run_copy
    with Worker(
         ~~~~~~^
        src_path=src_path,
        ^^^^^^^^^^^^^^^^^^
    ...<23 lines>...
        skip_tasks=skip_tasks,
        ^^^^^^^^^^^^^^^^^^^^^^
    ) as worker:
    ^
  File "/home/runner/.local/share/hatch/env/virtual/repo/9GJwBYEQ/test/lib/python3.14/site-packages/copier/_main.py", line 279, in __exit__
    raise value
  File "/home/runner/.local/share/hatch/env/virtual/repo/9GJwBYEQ/test/lib/python3.14/site-packages/copier/_main.py", line 1554, in run_copy
    worker.run_copy()
    ~~~~~~~~~~~~~~~^^
  File "/home/runner/.local/share/hatch/env/virtual/repo/9GJwBYEQ/test/lib/python3.14/site-packages/copier/_main.py", line 101, in _wrapper
    return func(*args, **kwargs)
  File "/home/runner/.local/share/hatch/env/virtual/repo/9GJwBYEQ/test/lib/python3.14/site-packages/copier/_main.py", line 1080, in run_copy
    self._print_message(self.template.message_before_copy)
                        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/runner/.local/share/hatch/env/virtual/.pythons/3.14/python/lib/python3.14/functools.py", line 1127, in __get__
    val = self.func(instance)
  File "/home/runner/.local/share/hatch/env/virtual/repo/9GJwBYEQ/test/lib/python3.14/site-packages/copier/_template.py", line 364, in message_before_copy
    return self.config_data.get("message_before_copy", "")
           ^^^^^^^^^^^^^^^^
  File "/home/runner/.local/share/hatch/env/virtual/.pythons/3.14/python/lib/python3.14/functools.py", line 1127, in __get__
    val = self.func(instance)
  File "/home/runner/.local/share/hatch/env/virtual/repo/9GJwBYEQ/test/lib/python3.14/site-packages/copier/_template.py", line 304, in config_data
    result = filter_config(self._raw_config)[0]
                           ^^^^^^^^^^^^^^^^
  File "/home/runner/.local/share/hatch/env/virtual/.pythons/3.14/python/lib/python3.14/functools.py", line 1127, in __get__
    val = self.func(instance)
  File "/home/runner/.local/share/hatch/env/virtual/repo/9GJwBYEQ/test/lib/python3.14/site-packages/copier/_template.py", line 261, in _raw_config
    for p in self.local_abspath.glob("copier.*")
             ^^^^^^^^^^^^^^^^^^
  File "/home/runner/.local/share/hatch/env/virtual/.pythons/3.14/python/lib/python3.14/functools.py", line 1127, in __get__
    val = self.func(instance)
  File "/home/runner/.local/share/hatch/env/virtual/repo/9GJwBYEQ/test/lib/python3.14/site-packages/copier/_template.py", line 570, in local_abspath
    self.ref or get_latest_tag(self.url_expanded, self.use_prereleases),
                ~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/runner/.local/share/hatch/env/virtual/repo/9GJwBYEQ/test/lib/python3.14/site-packages/copier/_vcs.py", line 145, in get_latest_tag
    for tag in git("ls-remote", "--tags", "--refs", url).splitlines()
               ~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/runner/.local/share/hatch/env/virtual/repo/9GJwBYEQ/test/lib/python3.14/site-packages/plumbum/commands/base.py", line 110, in __call__
    return self.run(args, **kwargs)[1]
           ~~~~~~~~^^^^^^^^^^^^^^^^
  File "/home/runner/.local/share/hatch/env/virtual/repo/9GJwBYEQ/test/lib/python3.14/site-packages/plumbum/commands/base.py", line 249, in run
    return p.run()
           ~~~~~^^
  File "/home/runner/.local/share/hatch/env/virtual/repo/9GJwBYEQ/test/lib/python3.14/site-packages/plumbum/commands/base.py", line 212, in runner
    return run_proc(p, retcode, timeout)
  File "/home/runner/.local/share/hatch/env/virtual/repo/9GJwBYEQ/test/lib/python3.14/site-packages/plumbum/commands/processes.py", line 330, in run_proc
    return _check_process(proc, retcode, timeout, stdout, stderr)
  File "/home/runner/.local/share/hatch/env/virtual/repo/9GJwBYEQ/test/lib/python3.14/site-packages/plumbum/commands/processes.py", line 19, in _check_process
    proc.verify(retcode, timeout, stdout, stderr)
    ~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/runner/.local/share/hatch/env/virtual/repo/9GJwBYEQ/test/lib/python3.14/site-packages/plumbum/machines/base.py", line 29, in verify
    raise ProcessExecutionError(
        getattr(self, "argv", None), self.returncode, stdout, stderr
    )
plumbum.commands.processes.ProcessExecutionError: Unexpected exit code: 128
Command line: | /usr/bin/git ls-remote --tags --refs ***github.com/valentinoli/my-copier-template.git
Stderr:       | remote: Repository not found.
              | fatal: Authentication failed for 'https://github.com/valentinoli/my-copier-template.git/'
```

### Expected behavior

```sh
copier copy https://x-access-token:${{ MY_TOKEN }}@github.com/valentinoli/my-copier-template.git ./target-path
```

This command should work with embedded credentials in the URL

### Screenshots/screencasts/logs

_No response_

### Operating system

Linux

### Operating system distribution and version

Ubuntu 22

### Copier version

9.14.0

### Python version

3.14

### Installation method

pipx+pypi

### Additional context

_No response_
