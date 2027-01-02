You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

[bug] Conan wrongly claims a version conflict using <host_version>, a "user", and multiple revisions

### Describe the bug

OS: Windows, x86_64
Conan version: 2.19.1
Compiler, profiles, ...: irrelevant

Assuming I have two libs, one that provides a library as well as a build tool (like protobuf), and another one depending on the former as tool- as well as regular dependency.

So, we have "lib_with_tool" with recipe:

```
class LibWithToolConan(ConanFile):
    name = "lib_with_tool"
    license = "BSD-3-Clause"
    description = "1"

    package_type = "static-library"
    settings = "os", "arch"
```
   
, and the dependent lib "dep_lib" with recipe:

```
class DepLibConan(ConanFile):
    name = "dep_lib"
    license = "BSD-3-Clause"

    package_type = "static-library"
    settings = "os", "arch"
    
    def build_requirements(self):
        self.tool_requires("lib_with_tool/<host_version>@foobar")
        
    def requirements(self):
        self.requires("lib_with_tool/[>=1]@foobar")
```
        
Now I create three versions of "lib_with_tool" (just changing the recipe's description field inbetween calls (e.g. "1", "2", "3") in order to get unique revision IDs): 1.0, 1.1 rev. A, and 1.1 rev. B:
`conan create -pr:a=C:/tmp/some_profile C:\temp\bug\lib_with_tool\ --version 1.0.0 --user foobar`
  --> yields lib_with_tool/1.0.0@foobar#352416e1
`conan create -pr:a=C:/tmp/some_profile C:\temp\bug\lib_with_tool\ --version 1.1.0 --user foobar`
  --> yields lib_with_tool/1.1.0@foobar#1b8c686a
`conan create -pr:a=C:/tmp/some_profile C:\temp\bug\lib_with_tool\ --version 1.1.0 --user foobar`
  --> yields lib_with_tool/1.1.0@foobar#2da78c85
(with truncated revision IDs)

Now I upload the more recent revision of 1.1 to my remote and remove it from my local cache (as it may look like from another developer's machine after the new revision has been introduced):
```
conan upload -r my_remote lib_with_tool/1.1.0@foobar#2da78c85
conan remove lib_with_tool/1.1.0@foobar#2da78c85
```

In my actual repository I have a conanfile.txt reading:
```
[requires]
dep_lib/1.0.0@foobar
lib_with_tool/1.1.0@foobar#2da78c85
```

Calling install
`conan install --output-folder C:\temp\bug\out1 -pr:a=C:/tmp/some_profile C:\temp\bug\conanfile.txt`
yields:
```
======== Computing dependency graph ========
Graph root
    conanfile.txt: C:\temp\bug\conanfile.txt
Requirements
    dep_lib/1.0.0@foobar#9b9610a40485d87025dd1f156dfc08dd - Cache
    lib_with_tool/1.1.0@foobar#1b8c686abdd3adca64ec89e45ef697ec - Cache
Build requirements
    lib_with_tool/1.1.0@foobar#1b8c686abdd3adca64ec89e45ef697ec - Cache
ERROR: Version conflict: Conflict between lib_with_tool/1.1.0@foobar and lib_with_tool/1.1.0@foobar in the graph.
Run 'conan graph info ... --format=html > graph.html' and open 'graph.html' to inspect the conflict graphically.
```

Conan seems to resolve/evaluate the <host_version> placeholder too early (when processing dep_lib) with the revision found in the local cache.
It then encounters the conanfile's second line with the revision number explicitly stated (and being present on the remote) and hallucinate a conflict where there is none.

Interestingly the problem disappears when:

1. Reversing the order in the conanfile.txt, i.e. first stating the dependency with the full revision ID and then dep_lib with the <host_version> placeholder
2. Working without a "user" (implying the "<host_version>" not being followed by an "@xyz")
3. Having the (pseudo-)conflict in version number level instead of revision level (e.g. 1.0 vs 1.1)

P.S.: I'm aware that the <host_version> functionality is tagged as "experimental". I still considered it worthwhile reporting.
P.P.S.: Test profile was just:
```
[settings]
os=Windows
arch=x86_64
```

### How to reproduce it

Already outlined in detail in the description.

Edit: You can probably omit the "lib_with_tool/1.0.0" as it shouldn't be involved in the bug. It's just a by-product of me trying to set up a minimal reproducible example.

---
Another engineer has already worked on this issue: their change is in the working tree, uncommitted (see `git diff HEAD`). A reviewer has read it, without running anything, and reports:

- conan/internal/graph/graph_builder.py _create_new_node: the revision is copied even for the `<host_version:other>` form, where the tracked host package has a different name. Input: `requires("protobuf/1.1.0#abc")` plus `tool_requires("protoc/<host_version:protobuf>")`. `transitive` is protobuf, so require.ref becomes `protoc/1.1.0#abc`, protobuf's recipe revision, which does not exist for protoc; resolution fails with a missing package. Previously only the version was copied and it worked. Copy the revision only when the tracked name equals require.ref.name.

The reviewer can be wrong. Check each point against the issue and the code. Repair what is really wrong, with the smallest change that does it, and leave the rest of the change as it is. When nothing is wrong, change nothing.
