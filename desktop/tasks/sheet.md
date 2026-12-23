Build a small spreadsheet in one file, index.html, in this folder. Plain HTML, CSS and JavaScript, no libraries, no network. It must open by double click in current Chrome.

What it does:
- Columns A to J, rows 1 to 30. The column letters and row numbers stay in view while the sheet scrolls. On the first start it shows a small household budget that uses formulas.
- A cell holds text, a number or a formula that starts with "=". Formulas know + - * / with the usual order, brackets, a minus sign in front, cell references, the functions SUM, AVERAGE, MIN, MAX and COUNT over ranges such as A1:B5 (only numbers count) and IF(condition, a, b) with < > <= >= = <>. Capital and small letters are the same.
- When a cell changes, everything that depends on it changes at once. A formula that depends on itself shows #CYCLE!, a division by zero #DIV/0!, a formula that makes no sense #ERROR!. An error also shows in the cells that use it. When the cause is gone, the error is gone.
- Keyboard: the arrow keys move the selection, Shift with arrow keys selects a range. Typing on a selected cell replaces its content, Enter or F2 opens it for editing. While editing, Enter confirms and goes one down, Tab confirms and goes one to the right, Escape cancels. Delete empties the selected cells.
- The formula bar shows what was typed into the selected cell and can edit it too.
- Ctrl+C and Ctrl+V copy cells; references in a copied formula move along, except the parts fixed with $ (such as $A$1).
- Undo and redo for every change, with buttons and Ctrl+Z / Ctrl+Y.
- When several cells are selected, a line below shows their sum, average and count.
- Everything is kept in localStorage. One button empties the sheet, another downloads the shown values as CSV. Text typed by the user is never run as HTML.

How it looks: a calm, finished product, not a demo. Numbers right, text left, clear selection, contrast that passes WCAG AA, light and dark by system setting. At 375 px width the sheet scrolls inside its own area, the page does not scroll sideways.

For my tests use these data-testid values: cell-A1 to cell-J30 (the cell itself; its text is the shown value), formula-bar (an input), status (the line with sum, average and count), undo, redo, clear, export.
