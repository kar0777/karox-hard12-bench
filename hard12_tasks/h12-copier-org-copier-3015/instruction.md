You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

Issue renaming folders containing symlinks

### Describe the problem

With `_preserve_symlinks: true`, if an answer change on `copier update` renames a folder that contains a symlink to a directory, copier deletes the files in the symlink's *target* while removing the old folder.

We hit this in a real project where a `location` answer was corrected: every service's shared templates file got deleted.


### Template

https://github.com/epics-containers/services-template-helm

### To Reproduce

these commands:
```sh
mkdir tpl && cd tpl && git init -q
cat > copier.yml <<'Y'
_preserve_symlinks: true
name:
  type: str
Y
mkdir -p shared/templates '{{ name }}'
echo hello > shared/templates/file.txt
ln -s ../shared/templates '{{ name }}/templates'
echo '{{ _copier_answers|to_nice_yaml }}' > '{{ _copier_conf.answers_file }}.jinja'
git add -A && git commit -qm init && git tag 1.0.0
cd ..

copier copy --trust --defaults --data name=foo "$PWD/tpl" proj
cd proj && git init -q && git add -A && git commit -qm init
copier update --trust --defaults --data name=bar
git status --short
```

output this:
```
 M .copier-answers.yml
 D shared/templates/file.txt
?? bar/
```



### Logs

```console

```

### Expected behavior

Expected: `foo/` replaced by `bar/`, `shared/templates/file.txt` untouched. (`foo/templates` is also left behind, dangling.)

### Screenshots/screencasts/logs

_No response_

### Operating system

macOS

### Operating system distribution and version

Linux RHEL8

### Copier version

9.18.2

### Python version

3.13.13

### Installation method

uvx+pypi

### Additional context

_No response_
