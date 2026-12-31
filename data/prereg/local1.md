# local1: which coding agent gets the most out of a small model on an ordinary computer

Written 2027-01-01 before the first real trial (only `hello-world`, which is not among the
twenty, was used to see that every agent starts).

**Question.** Seven agents, the same model `qwen3.5:4b` from the same Ollama, no graphics
card (GitHub runner, 4 vCPU, 16 GB). How many exercises does each solve, in what time, with
how much memory of its own?

**Agents.** KaroX 6.0.0b13.dev1 (default settings), Claude Code 2.1.358, OpenCode 1.19.6,
Codex 0.180.0, Qwen Code 0.35.1, pi 1.12.0 (all five through the official `ollama launch`),
Aider 0.86.2 (`ollama_chat/`, the tests as its `--test-cmd`).

**Fairness.** Ollama's default window is 4,096 tokens; most of the others cannot hold their
own first request in it. The server is therefore set to 65,536, what Ollama's documentation
asks for these agents. KaroX picks its window itself (32,768). Every agent may do everything
without asking, gets the same text, a fresh git folder and a cold model. The order rotates.

**Tasks.** 20 exercises of Exercism's Python track (commit 2fe4797), difficulty up to 4, one
solution file, drawn with seed 20261231. Solved = the original tests pass afterwards.
Limit 1,800 s for each trial.

**Counting.** Solved out of 20 (main number); mean and median seconds, a trial over the limit
counts as 1,800; peak memory (PSS) of the agent's processes. KaroX against each other agent:
exact two-sided sign test on the tasks only one of them solved. "Better" only with p < 0.05;
otherwise "level". One attempt for each task: no re-runs of lost trials. A trial is repeated
only when the machine or a download failed before the agent began, for all seven agents.

**What it cannot say.** Without a graphics card reading a long first request is slow, which
hurts agents with long instructions more than on a card. The exercises are small and are
probably in the model's training data. One model.

**Whatever comes out is written here, also when KaroX loses.**
