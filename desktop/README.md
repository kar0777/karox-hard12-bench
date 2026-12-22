# desktop: KaroX as on an ordinary PC
`.github/workflows/desktop.yml` runs KaroX on a clean GitHub Windows machine, without Docker: the installed Chrome, Git Bash, Node, Python, open
internet, KaroX's default settings (all tools, default effort and output size, no step or time limit of its own, destructive commands allowed because
the machine is thrown away). Pushing a change of `desktop/run.json` starts it. Differences from a real PC: no GPU (WebGL is drawn by the CPU), no
display to watch, no user skills or MCP servers. The key is taken out of the environment of KaroX's commands and every uploaded file is searched for it.
