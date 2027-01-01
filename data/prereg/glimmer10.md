# glimmer10: does KaroX work with Muse Glimmer 1.5 30B in llama.cpp?

Written 2027-01-01 07:15 before any of these trials; one other task (a two-line fix) was done before.

The first ten exercises of local1 in its order, KaroX 6.0.0b13.dev14 alone (`karox local run`), one
attempt each, 40 minutes each, 4 processor cores without a graphics card. Model: unsloth UD-IQ2_XXS
(10.7 GB) in llama-server, window 32,768, reasoning effort low, at most 400 tokens of thinking at a
time, loaded once for all tasks. The series ends at 09:40 whatever is done by then.

**Question.** Does a whole task work: calls understood, edits applied, tests run, a proper end?
Counted: solved by the exercise's own tests, and every step KaroX or the model got wrong.

**What it cannot say.** Nothing about other agents, nothing about Karo Glimmer itself (other
weights, other program, a graphics card), and ten tasks give no exact rate.

## Result (2027-01-01, 07:11 to 09:05, all ten done, none repeated)

Solved 10 of 10, every one within the limit: 425 to 989 s, median 589 s. The logs read in full
(five of ten) show four steps each: read, write, test, end; no refused or repeated call. KaroX's
own memory: 29 MB in the trials seen. One attempt on easy exercises: this shows that the pair works, not how
good it is, and says nothing about Karo Glimmer on a graphics card.
