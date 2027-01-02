You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

`tox config -k type` drops the runner type and prints an empty environment

## Issue

`tox config -e py --format json` includes `"type": "VirtualEnvRunner"` for the environment, but selecting that field with `-k type` returns an empty object:

```console
$ tox config -e py -k type --format json
{
  "env": {
    "py": {}
  }
}
```

The INI and TOML formats print only the section header (`[testenv:py]` and `[env.py]`). I expected the value the unfiltered output shows:

```json
{"env": {"py": {"type": "VirtualEnvRunner"}}}
```

The how-to guide already suggests `tox config -k type --format json` for listing environments from a script, so `-k type` looks like a supported selection. That recipe gets the environment names, but there is no way to read their runner class without materializing the whole configuration. `-k runner` returns the runner id (`virtualenv`), not the class.

The output code adds `type` only when no `-k` is given (`show_config/common.py` for JSON and TOML, `show_config/ini.py` for INI), and the key filter only matches registered configuration keys, so `type` is skipped.

Reproduced on tox 4.69.1 and on main at 4b18347. I will open a PR.

## Environment

- OS: macOS 15.8.4
- Python 3.12.13

<details open>
<summary>Output of <code>pip list</code> of the host Python, where <code>tox</code> is installed</summary>

```console
Package           Version
----------------- -------
cachetools        8.0.5
colorama          0.4.6
distlib           0.4.5
filelock          4.6.1
packaging         26.4
platformdirs      4.15.1
pluggy            1.7.0
pyproject-api     1.14.1
python-discovery  1.9.14
tomli-w           1.2.0
tox               4.69.1
typing-extensions 4.16.0
virtualenv        21.18.1
```

</details>

## Output of running tox

<details open>
<summary>Output of <code>tox config -e py -k type</code> in each format</summary>

```console
$ tox config -e py -k type
[testenv:py]
$ tox config -e py -k type --format toml
[env.py]
$ tox config -e py -k type --format json
{
  "env": {
    "py": {}
  }
}
```

</details>

## Minimal example

```ini
[tox]
env_list = py
no_package = true

[testenv]
package = skip
```

```console
$ tox config -e py --format json | grep '"type"'
      "type": "VirtualEnvRunner",
$ tox config -e py -k type --format json
{
  "env": {
    "py": {}
  }
}
```
