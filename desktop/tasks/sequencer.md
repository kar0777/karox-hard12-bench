Build a drum machine in one file, index.html, in this folder. Plain HTML, CSS and JavaScript, no libraries, no network, no sound files: make all sounds yourself with the Web Audio API. It must open by double click in current Chrome.

What it does:
- 8 instruments, among them bass drum, snare, closed and open hi-hat and clap, as rows; 16 steps (sixteenth notes) as columns. A click switches a step on or off; pressing and moving over several steps paints them all to what the first one became. Shift and click makes a step loud (an accent), once more makes it normal again.
- Play and stop with a button and the space bar. The tempo goes from 60 to 200 beats per minute, four steps to a beat, and can be changed while it plays. The step that is heard is marked, and picture and sound run together. The timing is steady: it does not drift and does not stumble while the page is used.
- Swing from 0 to 100 percent: every second step comes later, at 100 percent by a third of a step's length; the length of a bar stays the same.
- Mute and solo for every row. If any row is on solo, only the solo rows are heard; a row that is muted is not heard, even on solo. Rows that are not heard look like it. A volume for every row.
- An open hi-hat is cut off by the next closed one.
- 4 patterns, A to D, each with its own steps and accents; tempo, swing, volumes, mute and solo are for all. Changing the pattern while it plays takes effect at the start of the next bar and is shown as waiting until then. Copy puts the shown pattern into another one. Clear empties the shown one.
- On the first start pattern A holds a groove that is good to listen to at a fitting tempo, B a variation of it; C and D are empty.
- Undo and redo for every change of steps, accents, copy and clear, with buttons and Ctrl+Z / Ctrl+Y; one painted stroke is one step.
- "Share" puts a link into a text field that holds everything (all patterns, tempo, swing, volumes, mute, solo) after the # sign. Whoever opens it gets exactly the same. Without such a link the last state is kept in localStorage. A broken link does no harm: the page starts as usual and says so.

How it looks: an instrument one likes to touch, not a demo: beats are easy to tell apart, hits can be seen, everything has clear hover and focus states and contrast that passes WCAG AA. At 375 px width it stays usable with a finger and the page does not scroll sideways.

For my tests use these data-testid values: row (every instrument, 8 of them; it also carries data-audible: true or false), step (inside each row, 16 of them; each also carries data-on: true or false, data-accent: true or false, and data-now: true while it is the step that is heard), mute, solo and volume (inside each row; volume is a range input from 0 to 100), play (the button; it carries data-playing: true or false), tempo and swing (range or number inputs), pattern-a, pattern-b, pattern-c, pattern-d (buttons; each carries data-state: shown, waiting or idle), copy-to-a, copy-to-b, copy-to-c, copy-to-d, clear, undo, redo, share, share-link (the text field), message.
