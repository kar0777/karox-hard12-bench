Build an invoice maker for a small craft business in one file, index.html, in this folder. Plain HTML, CSS and JavaScript, no libraries, no network. It must open by double click in current Chrome.

What it does:
- Lines with a description, a quantity (up to 3 decimals), a unit price in euros and a VAT rate of 19, 7 or 0 percent. Lines can be added, removed, copied and moved to another place by dragging a handle with the mouse. On the first start it shows a sensible example with 4 lines.
- Numbers are typed the German way or the English way: "1.234,50", "1234,5", "1234.50" and "1,234.50" all mean 1234.5. Something that is no number is marked at the field in plain words, and the line counts as 0 until it is fixed.
- A line total is quantity x unit price, rounded to the cent, half a cent up (away from zero).
- One discount for the whole invoice in percent. It lowers the net amount of each VAT rate by the same percent; each of these amounts is rounded to the cent after the discount. VAT is worked out for each rate from its discounted net amount and rounded to the cent, not line by line. A negative unit price is a credit and lowers its rate's net amount.
- Shown at the end: the sum of the lines, the discount in euros, for every VAT rate that is used its net amount and its VAT, the total to pay. The parts always add up to the cent.
- If it is paid within the days of the cash discount (Skonto, for example 2 percent within 14 days) less is due: show that amount and the last day for it. Days count from the invoice date; the invoice date itself is day 0. The due date is the invoice date plus the payment term in days.
- The invoice number has the form 2026-0001. "New invoice" keeps sender and terms, empties the rest and raises the number by one; in a new year (by the invoice date) counting starts again at 0001.
- Everything is kept in localStorage. Undo and redo for every change of lines and discount with buttons. Text typed by the user is never run as HTML.
- Printing gives a clean A4 page without buttons and input frames.

How it looks: a calm, finished product, not a demo. Left the form, right the invoice as it will be printed; at 375 px width one below the other, without the page scrolling sideways. Amounts aligned at the decimal comma and written the German way (1.234,50 €), contrast that passes WCAG AA, light and dark by system setting (the sheet of paper stays white).

For my tests use these data-testid values: line (each line of the form), line-text, line-qty, line-price, line-vat (a select with the values 19, 7, 0), line-total, line-copy, line-remove, line-handle (each inside its line), add-line, discount (an input), sum-lines, sum-discount, net-19, vat-19, net-7, vat-7, net-0, total (each an element holding only the amount), invoice-number, invoice-date (a date input), term-days, skonto-percent, skonto-days (inputs), due-date and skonto-date (YYYY-MM-DD in the attribute data-date), skonto-amount (only the amount), new-invoice, undo, redo.
