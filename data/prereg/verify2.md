# Pre-registration: verify2 — the real `final_check` tool in task containers ($0, no model; written 2026-12-21 before the run)

**Tool.** KaroX 6.0.0b8.dev10, flag `--final-check`: new tests on the change first (a failure ends the check); then the new
tests on the original code (session snapshot, work tree untouched) and the related tests on the change, side by side only
when the first run held <= 350 MB, >= 2 GB are free and there are >= 3 cores; above 700 MB together the original-code run is
stopped and repeated afterwards; related failures are re-run on the original code.
**Memory bar changed with the user's consent (2026-12-21):** from "<= 1.5x today's KaroX" to "always lighter than Claude Code".
**Probe.** 30 random tasks (seed 1222), none from verify1; fresh container each: serial, tool, serial, tool. Serial = the same
three runs one after another, written back file by file (verify1). Related tests = the directory of the changed tests.
**Void:** patch does not apply, a mode missing, or a run at its time limit.
**GO to a model test if all hold:**
(a) >= 15 counted tasks;
(b) failing sets of new tests now, new tests on the original code and related tests equal serial in >= 90% of the tasks whose
serial repeats agree;
(c) the work tree is unchanged by the tool everywhere;
(d) memory: recorded KaroX peak of that task + max(0, tool peak - serial peak) stays below Claude Code's recorded peak, except
in tasks where KaroX was already above; at most 1 task may flip;
(e) simulation over the 327 recorded trials (final phase becomes one call lasting [tool wall / longest serial run] x its longest
run): geo wall <= 0.75 at full use.
Half use was a stand-in for unknown compliance; compliance is now to be measured. With (e) = f, adoption needs a use rate
p with 1 - p(1 - f) <= 0.85.

Run 50899102512 measured nothing (`docker commit -q` is not an option); relaunched unchanged otherwise.
