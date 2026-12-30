# Pre-registration: ctx1 - does shortening a conversation earlier cost requirements? (written 2026-12-30, before any run)

**Why.** `finalcheck` shortens a conversation at 200k tokens, b10 at 320k (d014ad0: 10-16 % less cost over recorded sessions, never checked for quality). In evo5 the arm with 200k shortened 17 times against 4 and missed or broke
18 requirements against 10, but that arm also had another text and a round lost to refused requests.
**Arms.** One wheel, 6.0.0b11.dev31 (= `finalcheck` 45b17e8, without the short checking text). `k320`: `context_limit` 400000. `k200`: `context_limit` 250000 (its default). Nothing else differs.
**Tasks.** The three of evo5 in which conversations were shortened in both arms or most often: d12_w1, d1_w11, d5_w5. d1_w9 is left out: both arms passed it whole. Nothing was tuned on them. Each pair twice (`k320b`, `k200b`), order
turned round. DeepSeek V4 Flash on FreeInference, effort high, one request at a time, $0.
**Read when all twelve are in.** Requirements missed or broken (one that stays wrong counts once), rounds passed whole, input, output, seconds, number of shortenings. A round that lost more than 300 s to refused requests is named, and
the result is told with and without its pair.
**Rule.** 200k stays only if over the six pairs `k200` misses or breaks at most 4 requirements more than `k320` AND its input is at most 0.85. Otherwise b10's limit (400000) comes back. Two runs of one arm can differ by several
requirements: a pass means "no large loss seen", not "equal".

**Stopped (2026-12-30, before any of the twelve runs ended; nothing read).** The user decided that the limit stays at 400000, so the question is settled without the run.
