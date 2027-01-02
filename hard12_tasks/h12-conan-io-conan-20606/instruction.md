You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

[bug] `conan workspace super-install` ignores the default `conan.lock` at the workspace root

### Describe the bug

`conan workspace install`/`build` use the `conan.lock` at the workspace root automatically. `conan workspace super-install` doesn't. It looks for it in the **parent** folder of the workspace.

`super-install` passes the workspace folder as [`conanfile_path`](https://github.com/conan-io/conan/blob/2.35.0/conan/cli/commands/workspace.py#L319-L321):

```py
lockfile = conan_api.lockfile.get_lockfile(lockfile=args.lockfile, conanfile_path=ws_folder, cwd=None, ...)
```

and `get_lockfile()` does [`os.path.dirname(conanfile_path)`](https://github.com/conan-io/conan/blob/2.35.0/conan/api/subapi/lockfile.py#L52), which goes up one level. `workspace install` and `build` pass [`cwd=ws_folder`](https://github.com/conan-io/conan/blob/cf33253354faa4090e6744f72383805f7cc8f275/conan/cli/commands/workspace.py#L227-L228) instead, which works.

`workspace complete` and `workspace create` have the same problem.

Conan 2.34.0 and 2.35.0 (still on `develop2`).

### How to reproduce it

1. Put a `conan.lock` at the root of a workspace.
2. `conan workspace super-install`: the lockfile is ignored.
3. Move the lockfile to the parent folder: it is now used.
