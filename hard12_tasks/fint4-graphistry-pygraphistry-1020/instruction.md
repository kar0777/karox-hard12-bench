You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

Cypher lowering does not support WITH ... UNWIND after MATCH-introduced graph aliases

## Summary

Resolved on April 3, 2026 by PR #1039.

Direct Cypher support for the exact official `LDBC SNB Interactive` `interactive-complex-6` / `tag-cooccurrence` query is now landed on `master`.

## Resolution

- Final landing PR: #1039
- Final merge commit: `cd7c7bc23ca26a502d2c9f02419f7cc567f8110a`
- Umbrella exploration PR #1022 was superseded and then closed after the landing PR merged
- The staged implementation path that fed the landing PR was:
  - #1027
  - #1028
  - #1029
  - #1032
  - #1034
  - #1035
  - #1036
  - #1037

## Final measured state

As of April 3, 2026:
- the exact official IC6 query passes in-tree on `master`
- the `dgx-spark` host-CPU conformance rerun reports `cypher = ok` for `interactive-complex-6`
- exact host-CPU benchmark artifacts were recorded at:
  - `/home/lmeyerov/Work/pyg-bench/results/runs/dgx-spark-issue-1000-ic6-1037-mergecheck`

Observed benchmark notes on April 3, 2026:
- `cypher`: `ok`
- `gfql`: suite summary still `partial`, but that reflects a separate GFQL adapter/workaround lane and was not part of the direct-Cypher `#1000` closeout
- exact `cypher` direct query latency: `177912.063 ms`
- exact `cypher` rows returned: `0`

## Exact benchmark repro that is now fixed

Residual benchmark repro comment:
- https://github.com/graphistry/pygraphistry/issues/1000#issuecomment-4175109382

Exact official query:
```cypher
MATCH (knownTag:Tag { name: $tagName })
WITH knownTag.id as knownTagId

MATCH (person:Person { id: $personId })-[:KNOWS*1..2]-(friend)
WHERE NOT person=friend
WITH
    knownTagId,
    collect(distinct friend) as friends
UNWIND friends as f
    MATCH (f)<-[:HAS_CREATOR]-(post:Post),
          (post)-[:HAS_TAG]->(t:Tag{id: knownTagId}),
          (post)-[:HAS_TAG]->(tag:Tag)
    WHERE NOT t = tag
    WITH
        tag.name as tagName,
        count(post) as postCount
RETURN
    tagName,
    postCount
ORDER BY
    postCount DESC,
    tagName ASC
LIMIT 10
```

Exact parameters:
- `personId = 4398046511333`
- `tagName = "Carl_Gustaf_Emil_Mannerheim"`

---
Another engineer has already worked on this issue: their change is in the working tree, uncommitted (see `git diff HEAD`). A reviewer has read it, without running anything, and reports:

- lowering.py `compile_cypher_query`: the new guard fires for any query with matches, unwinds and with_stages, regardless of order. Input: `MATCH (n) UNWIND [1,2] AS x WITH n.id AS id, x RETURN id, x`. The UNWIND precedes WITH; the removed parser check only rejected UNWIND after a stage (`seen_stage`), so this reached normal lowering. Now `_rewrite_collect_unwind_return_query` returns None and the query is rejected as 'UNWIND after WITH/RETURN'. Only UNWINDs that follow a WITH should be handled or rejected here.
- parser.py `query_body`: the issue's exact IC6 query is still rejected. It has MATCH, WITH, MATCH ... WHERE, WITH collect(distinct friend), UNWIND, MATCH, WITH, RETURN. The second WITH follows a re-entry WHERE, so 'Cypher WITH after post-WITH MATCH WHERE is not yet supported' is raised; the following UNWIND would also hit 'UNWIND after post-WITH MATCH is not yet supported'. The new rewrite only covers one WITH and no re-entry MATCH. The query should compile.
- lowering.py `_rewrite_collect_unwind_return_query`: does not check for OPTIONAL MATCH. Input: `OPTIONAL MATCH (n:Missing) WITH collect(n) AS ns UNWIND ns AS x RETURN x.id AS id` with no matching node. `collect` drops nulls, so UNWIND of the empty list must give zero rows; the rewrite turns it into `OPTIONAL MATCH (n:Missing) RETURN n.id AS id`, which gives one null row. Optional matches should be rejected or null rows filtered.

The reviewer can be wrong. Check each point against the issue and the code. Repair what is really wrong, with the smallest change that does it, and leave the rest of the change as it is. When nothing is wrong, change nothing.
