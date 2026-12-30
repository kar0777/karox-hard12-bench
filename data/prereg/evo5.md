# Pre-registration: evo5 - the released b10 against the candidate in conversations nobody looked at (written 2026-12-29, 08:45, before any run; condition 2 of lean1.md)

**Arms.** `b10` = 6.0.0b10 as released, `new` = the candidate of lean1.md (all local commits and the short checking text). Effort high in both, GLM-5.3-Flash on FreeInference, $0, one after another, order alternating.
**Tasks.** Drawn with random.seed(1229) from the 18 tasks not used so far (without the two `__not_1234` variants), the first four: d1_w11 (code build, scripting), d12_w1 (automation, from an empty folder),
d5_w5 (data engineering, wiring), d1_w9 (reproducibility). If a task cannot be run at all (its image does not build), the next drawn takes its place: d1_w1, then d5_w9.
**Read when all eight are in.** Output tokens, seconds, failing cases, requirements missed or broken (one that stays wrong counts once), rounds passed whole, test files left in the project.
**Rule.** Condition met: output `new` / `b10` over the four together at most 0.90 and at most 3 requirements more missed or broken. A fault of a task's own tests is repaired by the model-free
replay, for both arms, as in evo3. Seconds are told, they do not decide: the lane's speed changes.

**Changed before any run (2026-12-29, 20:10): the model.** GLM-5.3-Flash has not been served by FreeInference since 18:31 (503 on every request). Both arms use `deepseek-v4-flash` there instead, effort high. Lane check with
KaroX's wire format: the thinking of the step before reaches the model in 4 of 4 tries, tool results in 4 of 4. Arms (b10, new = dev14), tasks, order and rule stay. All four tasks run on this one model, also when GLM comes back.
A gain here is a gain on a second model; it cannot be added to evo3's numbers.

**Noted while four of eight are in (2026-12-30, 04:25; no rule changed).** Round 1 of d12_w1 in `new`: 719 of its 1200 s went into 201 refused requests in a row (one step, `retries` 201 in the session file; the text of the
refusal was not kept), so the round ended with nothing built and the next one began from there. `b10` had no such round. When all eight are in, the result is told with and without d12_w1; the rule is read with all four, as written.
The lane works through one conversation in one to two hours: the last pair (d1_w9) will not be ready before the afternoon.

**Six of eight in (06:00).** Three pairs: output 0.99, input 0.62, seconds 0.95, rounds whole 12 against 12, requirements missed or broken 18 (`new`) against 10. The rule can hardly be met any more.
`new` differs from `b10` in more than the text: conversations are shortened at 200k tokens instead of 320k (d014ad0, chosen from the price of recorded sessions, never checked for quality) and were shortened 7 times against 4.
Whether that costs requirements cannot be told apart here from the shorter text, the refused round or chance. It has to be asked before a release, as the change is in `finalcheck` too.
