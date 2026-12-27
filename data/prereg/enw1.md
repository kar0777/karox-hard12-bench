# enw1: how final_check says that it ended after two minutes ($0, FreeInference GLM, written before it ran)

Points: the first passed `final_check` per recorded GLM session (fc1s, fc1s2, fc1g2, en2g) whose tests took 20 s or longer. The tool result is rewritten as if the
run had ended at about 120 s after 30-70% of its tests. GLM goes on for up to 4 steps, until a test action or its answer. Two samples per point.
- Z the recorded result as it was (control: everything ran)
- W0 dev2: "...; ended after N of M tests, the others are for CI" + the usual "The change is verified. Leave the whole suite to CI..."
- W1 the same place: "...; the new tests and those nearest to the change ran first, the rest was left out on purpose after two minutes" + "The change is verified.
  What was left out is CI's job, like the whole suite: run no more tests unless you edit the code again or the user asked for them."
- W2 no remark in the line; the verdict says "The change is verified by the new tests and two minutes of the tests nearest to it. The rest is CI's job: run no
  more tests unless you edit the code again or the user asked for them, and say in your summary that CI runs the rest."

**Rule.** A wording is taken when a broad run by shell (directory, suite, 3 or more files, also in the background) or another final_check follows in at most 25% of its
continuations and in at most 10 points more than Z. Of two that pass, the lower one; a tie goes to W2 (the user hears of it). If none passes, words are
not the way: the result then has to come from the harness.
