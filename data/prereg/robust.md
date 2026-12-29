# robust: b10 against the next version (b11.dev15) in situations of daily work, no model asked, $0 (written 2026-12-29 before the first run)

`robust/robust.py` runs the installed `karox` with a scripted model that keeps the documented rules of the real APIs, on Linux, Windows and macOS. dev15 = all local fixes WITHOUT the short checking text (that one is not proven, see lean1.md).
**What it can show.** That named faults of b10 are gone and nothing that worked is broken. The situations were chosen after the faults were found, so the count of failures of b10 is no estimate of how often a user meets one,
and nothing here says that the model solves more tasks.
**Rule.** The four controls pass in both. No situation that b10 passes fails in dev15. A failure of dev15 is looked into, not explained away. A mistake of the script is repaired for both arms and both run again.
