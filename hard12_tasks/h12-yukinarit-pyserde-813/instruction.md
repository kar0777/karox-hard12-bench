You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

`Annotated` with `type` statement is not supported

The following code does not work:

```python
from typing import Annotated

from beartype.vale import Is
from serde import serde

type Natural = Annotated[int, Is[lambda x: 0 <= x]]


@serde
class User:
    id: Natural
    name: str


def main() -> None:
    user = User(0, "John Doe")
    print(user)


if __name__ == "__main__":
    main()
```

```
serde.compat.SerdeError: Unsupported type: Annotated
```

It works with the following legacy syntax:

```python
from typing import Annotated, TypeAlias

from beartype.vale import Is
from serde import serde

Natural: TypeAlias = Annotated[int, Is[lambda x: 0 <= x]]


@serde
class User:
    id: Natural
    name: str


def main() -> None:
    user = User(0, "John Doe")
    print(user)


if __name__ == "__main__":
    main()
```

---

The environment is as follows:

OS: Windows 11
Python: 3.14.7 on uv
pyserde: 0.33.1
beartype: 0.22.9
