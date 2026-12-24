The page index.html in this folder was built for the task below and is nearly finished. Someone who saw only the task and pictures of the page (1400 px wide; the same with the system set to dark, where the page has a dark look; 375 px wide), not the code, claims the faults listed here. Some claims may be wrong: small things are easily misread in a picture. For each one look at that place of the page yourself, in the size and theme named, at full size, before you change anything. Fix the ones that are true at their cause, leave the rest, keep everything else of the page as it is, look once more at what you changed and finish.

**1.** Phone picture (375 px), invoice preview at the bottom: the position table is broken — the column headers run together into "POBESCHREIBUNG MENGEINZELPREIS USTBETRAG", and in the first row the values collide ("480,00 € %" overlapping the next column). The columns must keep their own widths so header and row cells are readable and do not overlap.

**2.** All three pictures, form area, each position line: the label "GESAMT" stands alone with no amount next to it — the line total (quantity × unit price) is missing from the form. Each line should show its computed total beside that label, as the printed preview already does.

**3.** All three pictures, in the "POSITIONEN" box below the last line: the plus icon of "Position hinzufügen" is rendered as a giant black cross spanning nearly the whole box width and a very tall area. The icon has no size limit; it should be a small, normal plus symbol so the button is a compact add-line control.

# The task the page was built for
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
