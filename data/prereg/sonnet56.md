# Pre-registration: sonnet56 — KaroX vs Claude Code on Sonnet 5.6, hard tasks (written 2026-12-28 before any paid request)

**Why.** Every KaroX / Claude Code duel so far ran on Haiku or on free models. The user agreed to one paid comparison on a large model (ceiling $40 of
credits that expire today at 18:31 Polish time), on hard tasks, with everything recorded, because such a run will not be repeated soon.
**Arms (same job, side by side):** karox6 = 6.0.0b11.dev5: release b10 + the final_check fix 49f2cc2 + a fix without which KaroX cannot finish long
tasks on this model (after a compaction Sonnet 5.6 answered HTTP 400; a9f5c71). No flags. claude_code = 2.1.358 (newest), no limits set by us.
**Lane:** `gateway/anthropic_tap.py`, a recording gateway that changes nothing in a request. Dry run ($0, scripted model): both send claude-sonnet-5-6 and
adaptive thinking. Effort: Claude Code sends medium, KaroX sends none = the model's default = medium. Output limit: Claude Code 128,000, KaroX 64,000 (its
own default; it can only hurt KaroX). Claude Code may use other models for helpers, as it does for any user; each call is priced by its own model.
**Known differences that stay:** KaroX refuses commands it calls dangerous (`--approve-dangerous deny`, as in all runs), Claude Code runs with
`--dangerously-skip-permissions`. Neither gets a time or money hint from us; both are stopped after 3,600 s and graded as they are. The
Terminal-Bench texts said 28,800 s; the sentence now names the limit that holds (both arms alike).
**Tasks (`data/sets/sonnet56.txt`, lines 1-20):** 10 from Terminal-Bench 4 / 4.1 and 10 DeepSWE (features in real GitHub projects). Rule: over all earlier
recorded runs (KaroX, Claude Code, OpenCode pooled, other models) solved at least twice and in 15-85 % of the attempts; of those the 10 per family with the
lowest expected price. Left out before ranking: html-js-filter (solved once only). Which CLI solved them did not enter the rule; for the record, on these 20
KaroX had 51 solves and Claude Code 45. KaroX was run on them in December: hard, not virgin. A helper's fairness check found nothing unfair.
**Trial (not counted):** lines 21, 22. It gives the real price per attempt and is audited for equal conditions.
**Money.** Wave A = lines 1-10, wave B = lines 11-20 (each half of both families). Wave B starts only if spend so far + 1.3 x (spend of wave A) <= $40; else as
many of its lines, in order, as fit. Spend is the only thing read between the waves, besides the audit for faults. A job is cut off at $6.
**Validity.** A pair counts if both trials reached the model and have a verifier result, and neither ended on a fault of the provider or the bench. A trial that
fails only a timing gate of its verifier is graded again alone from its saved files, for both arms alike. Void pairs may be repeated if money is left.
**Primary:** solves KaroX - Claude Code over valid pairs, with the exact sign test on the pairs that differ. About 20 pairs can only show a large lead:
- LEAD: at least +5 with p < 0.10; BEHIND: the mirror image; otherwise LEVEL (= not shown, not proven equal).
**Secondary (geometric means of paired ratios, bootstrap 10,000, seed 12):** price (list, cache writes included, every model), agent time, CPU, peak memory, model
calls, output tokens. FASTER / CHEAPER / LIGHTER only if the 95 % interval lies below 1.
**Afterwards, descriptive:** every lost KaroX task is read to its cause; time by phase (model, tools, final_check); refused commands; tokens by source; what each
CLI sends (system, tools); errors and retries; blind Gemini Neon review of the diffs both solve.

## Change before the main run (2026-12-28 10:50, after the trial, before any counted request)
- **Trial** (run 52267925603, now lines 52, 53): no fault, no edited history, both on claude-sonnet-5-6 at medium, our price for Claude Code equals its own ($0.250).
  A live probe confirmed the KaroX fix: an edited history gets HTTP 400 without the field and goes through with it. Spend $1.43, about $0.70 per pair, a third of the
  estimate. Seen: music-harmony failed by both, clack-async-autocomplete-options solved by KaroX only. Not counted.
- **Tasks: all 51 that fit the rule**, not only 20 (the cap was the price). Wave A = lines 1-20 as chosen before. Wave B = the other 31, cheapest first by the old
  estimate, in parts, as far as the $40 reach. For the record, over all 51 KaroX had 164 and Claude Code 135 of the earlier solves.
- Primary, thresholds and validity stay. A part of wave B starts only if spend so far + 1.3 x its forecast (real/estimated price of what ran) <= $40.

## Notes during wave A (2026-12-28 11:10, no solves read yet)
- **atrx-vep-crispr: Sonnet 5.6 refused the task to both CLIs** (stop_reason `refusal`, category bio). Claude Code asked twice, then went on by itself with
  claude-sonnet-5-5; KaroX has no such fallback and ended after one call. This is a real difference between the products, not a fault of the lane: **the pair counts**
  for the primary. For the ratios (price, time, CPU, memory, calls, tokens) it is left out, because an arm that did not work is neither cheap nor fast.
- langchain-request-coalescing: the public image registry refused both arms (429 "Data limit exceeded"), no model call; it is repeated with wave B.
  From commit bf1de590 on, all images of a task are fetched first, with retries.
- The real/estimated price is 0.60 (trial: 0.43), so about 30-34 of the 51 tasks will fit into the $40, not all.

## Result (2026-12-28, 37 pairs: lines 1-37; runs 52269504678, 52272594095, 52275131067, 52275806676, 52277537675, 52281034631)
- **Primary: KaroX 26, Claude Code 23 of 37, +3, sign test p = 0.51 -> LEVEL (not shown).** DeepSWE 21:17 of 27, Terminal-Bench 5:6 of 10. No provider fault, no edited
  history, no timing-gate-only failure, no void pair left (image limits: tasks 20, 23, 26, 28 repeated, no model call had been made).
- Ratios KaroX / Claude Code on 36 pairs: price 1.01 [0.96, 1.06], time 0.98 [0.87, 1.10] (both open), **CPU 0.70 [0.52, 0.96] and peak memory 0.38 [0.31, 0.48] lower**,
  calls 1.02, output tokens 1.03, input tokens 0.78. Price per solve $0.70 / $0.80. Spend $38.24 with the trials and one uncounted check.
- Only Claude Code solved: atrx (the refusal; KaroX had no fallback), wal-recovery (the structure gate allows a fixed list of imports; KaroX's own regression test in /app
  imports `unittest`; the rest was not graded), hof-topology (one of seven nets wrong). Where both failed, mostly the same hidden tests failed.
- Fix f1d2ab5 (stand-in model after a refusal), tried live once, uncounted: refused, went on with sonnet-5-5 at medium, finished, not solved.
- **Blind review (Gemini Neon, 17 DeepSWE tasks both solved, two passes with the sides swapped): KaroX is worse, 6.6 against 7.4 of 10, mean -0.88 [-1.68, -0.03]**, worse on
  13 of 17; 16 of 17 kept the side in both passes. One judge; not a prereg claim. KaroX wrote 11 % fewer source and 18 % fewer test lines. Named defects: cases the task lists not covered.
