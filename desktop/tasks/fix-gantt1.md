The page index.html in this folder was built for the task below and is nearly finished. Someone who saw only the task and pictures of the page (1400 px wide; the same with the system set to dark, where the page has a dark look; 375 px wide), not the code, claims the faults listed here. Some claims may be wrong: small things are easily misread in a picture. For each one look at that place of the page yourself, in the size and theme named, at full size, before you change anything. Fix the ones that are true at their cause, leave the rest, keep everything else of the page as it is, look once more at what you changed and finish.

**1. All three pictures, "Release" row:** The bar's label is truncated to "R.." — the task name is unreadable, while every other bar shows its full name. It should read "Release" (e.g. placed outside the bar if it does not fit inside).

**2. Phone picture (375 px), top of the chart:** The "Today" badge overlaps the top edge of the "Project setup" bar and its label (on the desktop and dark pictures it also sits directly against/on the bar). The badge should sit clear of the bar, above it with a gap, so neither is covered.

**3. Desktop and dark pictures, the bars:** The light strip inside each bar looks the same width on the 100 % bar ("Project setup") as on the 0 % bars ("Testing", "Review", "Release"), so the bar fill does not reflect the progress percentage shown next to it. A 100 % bar should be filled and a 0 % bar should show no fill.

# The task the page was built for
Build a project timeline (a Gantt chart) in one file, index.html, in this folder. Plain HTML, CSS and JavaScript, no libraries, no network. It must open by double click in current Chrome.

What it does:
- Rows are tasks with a name, a start day, a length in days (1 or more) and a progress in percent. Time runs from left to right in days, with the months and days written above. On the first start it shows a sensible example project with 7 tasks, 3 or more of them linked.
- Weekends are working days like all others. A task that starts on March 3 and is 3 days long ends on March 5.
- Drag a bar with the mouse to move the task, drag its right edge to change its length. Both snap to whole days. While dragging, the new dates are shown at the bar.
- Links: a task can have predecessors. It never starts before the day after the last of them ends. If a predecessor moves or gets longer, its successors move just as far as needed, and their successors too. They do not move back by themselves when there is room again. Dragging a task to a day before it may start puts it on its first allowed day.
- A link that would make a circle is refused with a message that says why.
- Click a bar to open a panel with its fields: name, start, length, progress, predecessors. Changes apply on Save. Delete removes the task and its links. Escape closes the panel without changing anything.
- A summary shows the first day, the last day and the length of the project in days, first and last day included, and the progress of the whole project: the average of the tasks weighted by their length, rounded to a whole percent.
- Undo and redo for every change with buttons and Ctrl+Z / Ctrl+Y; one drag is one step. Everything is kept in localStorage. Text typed by the user is never run as HTML.

How it looks: a calm, finished product, not a demo. Links drawn as clean lines with arrows, today marked, clear hover and focus states, contrast that passes WCAG AA, light and dark by system setting. At 375 px width the chart scrolls inside its own area, the page does not scroll sideways.

For my tests use these data-testid values: add-task (the button), task-bar (every bar; it also carries data-name with the task's name, data-start and data-end as YYYY-MM-DD), resize-handle (inside each bar, at its right edge), panel, field-name, field-start (a date input), field-length and field-progress (number inputs), field-predecessors (a select element with multiple, its options have the task names as text), save-task, delete-task, message (the reason for a refusal), project-start and project-end (YYYY-MM-DD as text), project-length and project-progress (elements holding only the number), undo, redo.
