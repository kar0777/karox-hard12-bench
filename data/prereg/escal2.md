# Pre-registration: escal2 — the same question with the project at hand (2026-12-28, $0, before any answer)

**Why.** escal1 (patch and task text only) missed its rule narrowly. Inside KaroX the strong model would have the whole project. This is the second and last try of a
strong model's signal on these records; it is not repeated with other wording.
**Data.** The 20 failed and 26 random solved (seed 1229) KaroX trials of duel48h, base commit with the patch applied (uncommitted) and task.md. No history beyond the base commit.
**Judge.** Gemini Neon, effort high, read-only, nothing executed, two tasks per call, one pass. Per task: p_correct and up to three concrete faults with file and input.
**Rule.** GO (build "KaroX Duo", then try it on a free model) if AUC >= 0.75 and at <= 20 % of the solved ones flagged at least 50 % of the failed ones are.
**Second number, for the adviser form:** in how many of the failed trials a named fault is the one behind the failing hidden tests (checked against eval logs). The adviser form is
worth building from 7 of 20; below 5 it is dropped as well.
