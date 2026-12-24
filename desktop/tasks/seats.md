Build the seat booking page of a small cinema in one file, index.html, in this folder. Plain HTML, CSS and JavaScript, no libraries, no network. It must open by double click in current Chrome.

The hall: 8 rows, A at the screen to H at the back, 12 seats each. An aisle between seats 6 and 7 divides every row into two blocks of six. Rows A and B cost 9.00 €, rows C to F 11.00 €, rows G and H 14.00 €. On the first start a sensible part of the seats is already taken. Show a film, a day and a time of your own.

What it does:
- A click chooses a free seat or lets it go again. At most 8 seats; a ninth is refused with a message.
- Every chosen seat has a line with its price and a kind of ticket: adult (full price), reduced (2.50 € less) or child (half the price). From 6 tickets on there are 10 % off the sum. The total is rounded to whole cents, half a cent up.
- No lonely seats: a booking is refused if it would leave a free seat whose two neighbours in its block are both taken or missing (the end of a block counts as missing), unless that seat was already lonely before. The message names the seat, and the seat is shown in the plan.
- "Best seats": for a number from 1 to 8 the page chooses that many seats next to each other in one block or, for more than 6, in one row across the aisle, all free. It takes the row that is nearest to row F (at equal distance the one further back), and in that row the seats whose middle is nearest to the middle of the row (at equal distance the ones with the lower numbers). It does not offer seats that would be refused as leaving a lonely seat. If there are none, it says so and leaves the choice as it was. Otherwise its seats replace the former choice.
- From the first chosen seat on, the seats are held for 5 minutes; the time left is shown. When it is over, the choice is dropped with a message. Letting all seats go stops the clock.
- "Book" shows a confirmation with the seats, the total and a booking number, and from then on these seats are taken. Taken seats and the present choice with its remaining time are kept in localStorage and survive a reload.
- Everything also works with the keyboard: the plan is one tab stop, the arrow keys go from seat to seat, space or Enter chooses.

How it looks: a finished product, not a demo. The hall is understood at first sight: screen, rows, seat numbers, aisle, prices, free, chosen and taken, also without relying on colour alone. Clear hover and focus states, contrast that passes WCAG AA, light and dark by system setting. At 375 px width everything is usable with a finger and the page does not scroll sideways.

For my tests use these data-testid values: seat (every seat; it also carries data-seat such as "F7" and data-state: free, chosen or taken), ticket (every line of a chosen seat, with data-seat), ticket-kind (a select inside it with the values adult, reduced, child), ticket-price, count (number of chosen seats), discount, total (amounts such as 12.35 €), time-left (as m:ss), best-count (a number input), best-seats (the button), book, message, confirmation. The function window.setTaken(list) makes exactly these seats taken, for example ["A1","A2"], and empties the choice.
