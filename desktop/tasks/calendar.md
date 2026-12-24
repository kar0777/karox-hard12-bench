Build a week calendar in one file, index.html, in this folder. Plain HTML, CSS and JavaScript, no libraries, no network. It must open by double click in current Chrome.

What it does:
- One week from Monday to Sunday as seven columns, the hours from 0 to 24 from top to bottom in an area that scrolls, opened so that the working day is in view. Buttons go to the week before, the week after and back to today; the shown week is written above. On the first start the current week holds a sensible example of 8 events, two of them at the same time.
- An event has a title, a start, an end and a repetition: none, every day or every week, with a last day (included). It lies within one day, is at least 15 minutes long and ends at 23:45 at the latest.
- Drag an event with the mouse to move it, also to another day; drag its lower edge to change its end. Both snap to 15 minutes, moving keeps the length, and nothing can be dragged out of its day's limits. While dragging, the new times are shown at the event.
- Drag over free space in a day to create an event from there to there; the panel opens with these times filled in. Escape in that panel leaves no event behind.
- Click an event to open a panel with its fields. Changes apply on Save. An end that is not after the start, or on another day, is refused with a message that says why. Delete removes the event. Escape closes the panel without changing anything.
- A repeated event is one event that is shown several times. Saving, dragging or deleting any of its showings acts on all of them: dragging one showing two hours later moves every showing two hours later.
- Events that overlap in time stand side by side, none covers another; events that only touch (one ends at 10:00, the next starts at 10:00) do not overlap and keep the full width.
- Under each day's name stands how many hours are planned on that day. Time in which several events overlap counts once.
- Undo and redo for every change with buttons and Ctrl+Z / Ctrl+Y; one drag is one step. Everything is kept in localStorage. Text typed by the user is never run as HTML.

How it looks: a calm, finished product, not a demo. Today and the present time are marked, short events stay readable, clear hover and focus states, contrast that passes WCAG AA, light and dark by system setting. At 375 px width it stays usable and the page does not scroll sideways.

For my tests use these data-testid values: event (every shown event; it also carries data-title, data-start and data-end as YYYY-MM-DDTHH:MM in local time), resize-handle (inside each event, at its lower edge), day (every day column's area from hour 0 to hour 24; it also carries data-date as YYYY-MM-DD), day-total (one for each day, also with data-date; holds only the number of hours, for example 3.75), new-event (a button that opens the panel for a new event), panel, field-title, field-start and field-end (datetime-local inputs), field-repeat (a select with the values none, daily, weekly), field-until (a date input), save-event, delete-event, message (the reason for a refusal), prev-week, next-week, today, undo, redo.
