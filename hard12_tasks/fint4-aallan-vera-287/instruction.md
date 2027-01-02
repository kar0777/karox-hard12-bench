You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

Formatter: multi-statement blocks in match arms collapsed to single unparseable line

## Bug

The formatter collapses multi-statement blocks in match arms to a single line that does not parse back. This breaks formatter idempotency.

### Reproduction

A match arm with a multi-statement block:

```vera
Ok(@MdBlock) -> {
  IO.print("hello");
  IO.print("world")
}
```

After formatting, this becomes a single line without braces, which does not parse.

### Additional issue

Comments inside function bodies are repositioned to precede the function declaration during formatting.

### Impact

Workaround: avoid multi-statement blocks in match arms by extracting to helper functions. Applied in `examples/markdown.vera` and `tests/conformance/ch09_markdown.vera` as part of #147.

---
Another engineer has already worked on this issue: their change is in the working tree, uncommitted (see `git diff HEAD`). A reviewer has read it, without running anything, and reports:

- vera/formatter.py, _expr_anchors/_attach_comments: match arms with simple bodies (and handler clauses) get no anchor. For a body `match @Int.0 {` / `0 -> 1,` / `-- other values` / `_ -> 2` / `}`, no anchor follows the comment, so it goes to `closing` and is printed after the whole match, just before the function's `}` (or before the first where-fn, if any). If the next arm has a multi-statement block, the comment lands inside that block. It should stay before its arm; _emit_match never emits arm comments.
- vera/formatter.py, _attach_comments: a comment after the last item of a block is attached to the next anchor anywhere in the function, ignoring block ends. In `if c then {` / `@Int.0` / `-- keep` / `} else {` / `@Int.1` / `}`, `-- keep` is moved into the else branch. Likewise a trailing comment before the main body's `}` moves into the `where` block, before the first where-fn, because where-fn lines are in scope.anchors. `closing` should apply per enclosing block.

The reviewer can be wrong. Check each point against the issue and the code. Repair what is really wrong, with the smallest change that does it, and leave the rest of the change as it is. When nothing is wrong, change nothing.
