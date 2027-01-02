You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

fnmatch.filter and glob don't match uppercase names under Windows simulation

**Describe the bug**
With Windows simulated on a POSIX host, `fnmatch.filter` doesn't match names containing uppercase letters, even when the pattern is in the same case. `glob.glob` misses the same files. `fnmatch.fnmatch` on a single name gives the right answer.

Expected: matching is case-insensitive, as on Windows.

```
fnmatch.fnmatch('B.TXT', '*.txt')       -> True   (correct)
fnmatch.filter(['B.TXT'], '*.txt')      -> []     (expected ['B.TXT'])
fnmatch.filter(['B.TXT'], '*.TXT')      -> []     (expected ['B.TXT'])
glob.glob('*.txt', root_dir='C:\\d')    -> []     (expected ['B.TXT'])
```

I see the same results running from a case-sensitive and from a case-insensitive APFS volume.

**How To Reproduce**
Run on a POSIX host:

```python
import fnmatch, glob, os
from pyfakefs.fake_filesystem import OSType
from pyfakefs.fake_filesystem_unittest import Patcher

with Patcher() as p:
    p.fs.os = OSType.WINDOWS
    os.makedirs('C:\\d')
    open('C:\\d\\B.TXT', 'w').close()
    print(fnmatch.fnmatch('B.TXT', '*.txt'))
    print(fnmatch.filter(['B.TXT'], '*.txt'))
    print(fnmatch.filter(['B.TXT'], '*.TXT'))
    print(glob.glob('*.txt', root_dir='C:\\d'))
```

**Your environment**
```
macOS-27.0-arm64-arm-64bit-Mach-O
Python 3.14.7 (main, Aug  5 2026, 10:29:49) [Clang 21.0.0 (clang-2100.1.1.101)]
pyfakefs 6.2.0
ModuleNotFoundError: No module named 'pytest'
```
