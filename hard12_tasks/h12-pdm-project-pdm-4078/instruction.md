You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

Support strict lock file checking in `pdm lock --check`

### Feature Description

I suggest adding a new command-line flag (something like `--strict` or `--strict-lockfile-version`) to `pdm lock --check` that will reject lock files whose version is not exactly the version used by the run pdm. That is, the option will change the "Lockfile is generated on an older version of PDM" and "Lockfile is generated on a newer version of PDM" warnings into errors (exit code 1).

### Problem and Solution

We have a few developers working on a project. When I upgrade pdm, I regenerate the lockfile with the new version. However, sometimes other devs forget to upgrade pdm on their dev hosts and send PRs which downgrade the lockfile version. We already have a CI check that checks that the lockfile is up-to-date with `pdm lock --check`, but this does not catch minor version downgrades. I want to add an option to the CI check that will prevent downgrades of the lockfile (e.g. `pdm lock --check --strict`). (It should also reject the versions that are too high, in case someone upgraded their local pdm ahead of the version used in CI.)

It will also work for me if `pdm lock --check` will reject mismatched versions by default, if this is acceptable.

### Additional Context

_No response_

### Are you willing to contribute to the development of this feature?

- [x] Yes, I am willing to contribute to the development of this feature.
