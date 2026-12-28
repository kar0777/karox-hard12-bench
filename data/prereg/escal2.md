# Pre-registration: escal2 — the same question with the project at hand (2026-12-28, $0, before any answer)

**Why.** escal1 (patch and task text only) missed its rule narrowly. Inside KaroX the strong model would have the whole project. This is the second and last try of a
strong model's signal on these records; it is not repeated with other wording.
**Data.** The 20 failed and 26 random solved (seed 1229) KaroX trials of duel48h, base commit with the patch applied (uncommitted) and task.md. No history beyond the base commit.
**Judge.** Gemini Neon, effort high, read-only, nothing executed, two tasks per call, one pass. Per task: p_correct and up to three concrete faults with file and input.
**Rule.** GO (build "KaroX Duo", then try it on a free model) if AUC >= 0.75 and at <= 20 % of the solved ones flagged at least 50 % of the failed ones are.
**Second number, for the adviser form:** in how many of the failed trials a named fault is the one behind the failing hidden tests (checked against eval logs). The adviser form is
worth building from 7 of 20; below 5 it is dropped as well.

## Result (2026-12-28): incomplete, adviser form GO
The judge's account ran out of credits: 15 of 23 groups answered (30 tasks: 12 failed, 18 solved), 16 tasks without an answer.
- Handing over: AUC 0.715, 58 % of the failed ones caught at <= 20 % false alarms. 30 tasks only, AUC below the bar of 0.75: not shown, not built.
- Adviser form: in 8 of the 12 answered failed trials a named fault is the one behind the failing hidden tests (markdown-1648, sqlglot-8817, cyclopts-1031, qwenpaw-8512, crosstl-4222,
  pypsa-2189, crosstl-3771, sqllineage-863); not in hermes-webui-8417, conan-20510, cyclopts-1010, moto-10409. The bar was 7 of 20, so the 8 missing answers cannot change it.
  Matched by reading faults against the hidden tests, by the author of this file, nothing was run.
- Warning: 9 of the 18 solved ones got faults as well. Acting on them costs work and may break good code. Whether the cheap model repairs what it is told is not measured.
