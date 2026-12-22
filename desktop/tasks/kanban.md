Build a kanban board in one file, index.html, in this folder. Plain HTML, CSS and JavaScript, no libraries, no network. It must open by double click in current Chrome.

What it does:
- Three columns: To do, In progress, Done. Each header shows the number of its cards. On the first start there are 6 sensible example cards spread over the columns.
- A card has a title (required, up to 120 characters), a description, a priority (low, medium, high), an optional due date and tags (comma separated). Overdue cards that are not done are clearly marked.
- Add, edit and delete cards in a dialog. Escape closes it, focus stays inside it and returns to where it was.
- Move cards with the mouse by dragging, between columns and to an exact place inside a column; a placeholder shows where the card will land. The same with the keyboard: on a focused card, Ctrl+arrow keys move it.
- Search by text (title, description, tags) and a filter by priority; both work together. Column counts show the visible cards, as "2 of 5" while something is filtered.
- Undo and redo for add, edit, delete and move, with buttons and Ctrl+Z / Ctrl+Shift+Z.
- Everything is kept in localStorage and is there after a reload. Text typed by the user is never run as HTML.
- Light and dark theme: follows the system at first, a button switches it, the choice is remembered.

How it looks: a calm, finished product, not a demo. Good spacing, readable type, clear hover and focus states, contrast that passes WCAG AA, usable at 375 px width without the page scrolling sideways. Long titles and an empty column still look right.

For my tests use these data-testid values: column-todo, column-doing, column-done (the column), count (the number inside a column header), card (each card), card-title (inside a card), add-card (the button that opens the dialog), field-title, field-description, field-priority (a select with the values low, medium, high), field-due (a date input), field-tags, save-card, delete-card (in the dialog when editing; a click on a card opens it), search, filter-priority (a select with the values all, low, medium, high), undo, redo, theme.
