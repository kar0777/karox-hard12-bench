# desktop: KaroX as on an ordinary PC
`.github/workflows/desktop.yml` runs KaroX on a clean GitHub Linux machine, without Docker: the installed Chrome, bash, Node, Python, open
internet, KaroX's default settings (all tools, default effort and output size, no step or time limit of its own, destructive commands allowed because
the machine is thrown away). Pushing a change of `desktop/run.json` starts it. Differences from a real PC: no GPU (WebGL is drawn by the CPU), no
display to watch, no user skills or MCP servers. The key is taken out of the environment of KaroX's commands and every uploaded file is searched for it.

Why Linux (run 51146810895, 2026-12-22, `desktop/probe`): a glass Three.js scene takes KaroX's page_screenshot 2-4 s on the owner's PC (RX 570), 10-22 s
here (SwiftShader), but on the Windows machines Chrome loses the WebGL context and the shot hits its 90 s limit; in the smoke run there (51143346682)
glass came out black and the model gave it up. The Mac machine stayed in the queue.
