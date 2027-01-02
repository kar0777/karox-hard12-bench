You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

GFQL: extended scalar columns from bindings-row WITH not visible in subsequent non-aggregate stages

## Summary

When a multi-alias bindings-row WITH stage uses \`extend\` mode to add scalar columns (e.g., \`WITH tag, post.creationDate AS cd\`), the new columns (\`cd\`) are correctly added to the DataFrame but are not visible to subsequent non-aggregate stages (RETURN, WITH).

## Root cause

\`_build_projection_plan()\` in \`lowering.py\` resolves projected column references by prepending the active alias: \`bv\` from source \`b.val\` becomes \`a.b.val\` instead of the direct column name \`bv\`. This is correct for the single-alias path (where \`a.b.val\` is a property access) but wrong for the bindings-row path (where \`bv\` is a real DataFrame column created by \`with_(extend=True)\`).

## What works

- \`WITH tag, post.creationDate AS cd RETURN tag.name, sum(cd)\` — aggregation consumes \`cd\` directly from the table, bypassing the plan's source rewriting
- \`WITH DISTINCT tag, post RETURN tag.name, count(post)\` — no extend stage

## What fails

- \`WITH tag, post.creationDate AS cd RETURN tag.name, cd\` — \`cd\` gets rewritten to \`a.post.creationDate\` instead of direct column reference
- \`WITH tag, post.creationDate AS cd, post.id AS pid RETURN tag.name, cd, pid\` — same issue for multiple scalars
- Four-stage chain: \`WITH DISTINCT → WITH scalar → WITH agg → RETURN\` — \`tag.name\` lost after aggregation

## Affected tests (xfail in PR #1043)

- \`test_string_cypher_multi_alias_with_two_scalars_extend\`
- \`test_string_cypher_multi_alias_with_four_stage_chain\`

## Fix direction

The projected column bindings from extend stages should be treated as direct column references (like row_columns) rather than alias-qualified property references. This likely requires the plan builder to distinguish between regular projected columns and extend-created columns.

Parent: #880

---
Another engineer has already worked on this issue: their change is in the working tree, uncommitted (see `git diff HEAD`). A reviewer has read it, without running anything, and reports:

- graphistry/compute/gfql/cypher/lowering.py: the issue's third failing case is not fixed. For the four-stage chain `WITH DISTINCT tag, post` -> `WITH tag, post.creationDate AS cd` -> `WITH tag, sum(cd) AS ...` -> `RETURN tag.name, ...`, `tag.name` is lost after the aggregation. The change only rebinds extended scalars in the non-aggregate path of _lower_match_alias_stage; aggregate stages return earlier through _lower_match_alias_aggregate_stage, which is unchanged. Only the two-scalars xfail was removed; test_string_cypher_multi_alias_with_four_stage_chain should pass too.

The reviewer can be wrong. Check each point against the issue and the code. Repair what is really wrong, with the smallest change that does it, and leave the rest of the change as it is. When nothing is wrong, change nothing.
