You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

Shared-brain rules name `from_agent/created_by`, but drawer and checkpoint tools accept `added_by`

> **Disclosure: this issue was written by an AI agent** (OpenCode) working on
> behalf of @tech-zanuda. The reproduction was run against `develop` at
> `51717e00` (v3.12.0, 2026-11-20). A prepared fix is ready as a PR if the
> direction below is agreed.

## Problem

The shared-brain block rendered by `mempalace rules` says:

> Use that composed identity as `from_agent/created_by` in every MemPalace call.

That is not the identity parameter of the tools that file memories, and
following it literally fails.

| tool | identity parameter |
|---|---|
| `mempalace_add_drawer` | `added_by` |
| `mempalace_checkpoint` | `added_by` (or `diary.agent_name` as fallback) |
| `mempalace_diary_write` | `agent_name` (required) |
| `mempalace_event_*`, tasks, acks, patches | `from_agent` |
| `mempalace_artifact_*` | `created_by` |

Because `tools/call` refuses undeclared properties by design (#1512, #1513),
the drawer and checkpoint calls fail with `-32602 Unknown parameter
'created_by'`; the obvious recovery — dropping the argument — files the drawer
as `added_by: "mcp"` and loses writer attribution. `mempalace_diary_write`
fails the same way and then reports the required `agent_name` as missing.

On the light server the failure is quieter. `palace_exec` goes through
`_alias_args_for_handler` → `_alias_args_for_names`, which keeps only the
handler's parameter names, so `created_by` is dropped without any error and the
drawer is filed as `added_by: "mcp"`.

## Reproduction

Full MCP server (`51717e00`):

```python
from mempalace import mcp_server

err, _ = mcp_server.call_tool(1, {
    "name": "mempalace_add_drawer",
    "arguments": {"wing": "w", "room": "r", "created_by": "host:harness:proj"},
})
print(err["error"])
# {'code': -32602, 'message': "Unknown parameter 'created_by' for tool mempalace_add_drawer"}
```

Same result with `from_agent`, and with `mempalace_checkpoint` and
`mempalace_diary_write`.

Light server:

```python
from mempalace import mcp_light_server, mcp_server

mcp_light_server._alias_args_for_handler(
    mcp_server.tool_add_drawer,
    {"wing": "w", "room": "r", "content": "c", "created_by": "host:harness:proj"},
)
# {'wing': 'w', 'room': 'r', 'content': 'c'} — key gone, no error
```

## Why it matters

- Every rendered block carries the sentence, and re-renders do not change it.
- The failure is either a dead end (`-32602`) or a silent attribution loss,
  depending on the transport.
- The wording is actively steering design: #2552 reads it as a spec and
  proposes adding `created_by` to the KG tools ("The shared-brain guide
  already asks agents to use their `host:harness:project` identity as
  `created_by` in every MemPalace call. The KG tools should accept it.").

## History

- **#2508** introduced the sentence and made the block
  `--mcp full|light` aware. The shape switch only substitutes tool tokens;
  "Prose is identical", so parameter names were never adapted per shape.
- **#1512 → #1513** fixed the same silent-drop class for the full server's
  `tools/call` (unknown kwarg → structured `-32602`). The light server's
  `_alias_args_for_handler` was not covered and still drops.
- **#2023 → #2034** chose `added_by` as the checkpoint attribution parameter,
  so the drawer spelling is already settled in code.

## Options

**A. Fix the text, keep compatibility aliases (prepared PR).**
Name the argument per tool class in the canonical doc, the packaged template
and the website guide; accept `created_by`/`from_agent` as aliases for
`added_by` on `mempalace_add_drawer` and `mempalace_checkpoint` so instruction
files rendered from the old wording keep their attribution; declare `added_by`
on the light `palace_exec` schema. New renders say `added_by`; old renders keep
working.

**B. Normalize on `created_by` everywhere.**
This is the direction #2552 implies. It would require aliasing or renaming
`added_by` on drawers/checkpoint (against #2023/#2034) and re-rendering the
block once more. Larger surface, but one name for every tool.

**C. Only improve the error.** A "did you mean `added_by`?" hint on `-32602`
would help the full server, but does nothing for the light server's silent path
or for clients that strip unknown arguments.

## Scope under option A

- `integrations/shared/coordination-protocol.md` (canonical source)
- `mempalace/instructions/shared_brain_rules.md` (rendered template)
- `website/guide/shared-brain.md` (copy, test-pinned byte-identical)
- `mempalace/mcp_server/{protocol,schemas}.py` (aliases)
- `mempalace/mcp_light_server.py` (alias + `added_by` in the `palace_exec` schema)
- tests covering the aliases, the stored `added_by`, and the rendered text

I'm happy to send option A as a PR once the direction is agreed.

