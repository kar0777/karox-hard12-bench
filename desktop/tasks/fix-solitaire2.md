The page index.html in this folder was built for the task below and is nearly finished. Someone who saw only the task and pictures of the page (1400 px wide; the same with the system set to dark, where the page has a dark look; 375 px wide), not the code, claims the faults listed here. Some claims may be wrong: small things are easily misread in a picture. For each one look at that place of the page yourself, in the size and theme named, at full size, before you change anything. Fix the ones that are true at their cause, leave the rest, keep everything else of the page as it is, look once more at what you changed and finish.

1. **Desktop, tableau piles 5 and 6 (the K and Q cards):** Each of these top cards has a second, smaller white card with its own outline and a big letter drawn right on top of the card face. The inner rectangle overlaps the corner index and the pips, so the card looks like two cards stuck together / a rendering glitch. It should be one clean, readable card face like the 10, 9, 2 and 3 cards next to them.

2. **Phone, tableau piles 4–7:** The face-down stacks are wider than their own columns and stick out to the right, overlapping the neighbouring pile's cards; the face-up top cards (7, 8, 9, 3) also overlap each other sideways. Each pile should sit in its own column without covering the adjacent piles.

3. **Phone, tableau pile 3 (J card):** The J card is not drawn upright like the others — its inner red-framed design and letter are rotated sideways inside the card, so it reads as a broken/tilted card. It should look like the other face-up cards, upright and readable.

4. **Phone, top-left stock:** The stock card back is noticeably smaller than the tableau cards below it, so the stock looks shrunk next to normal-sized cards. It should be the same card size as the rest of the game.

5. **Desktop, whole lower half of the page:** All cards are crowded into the upper-left area and roughly the bottom two-thirds of the window is empty green, while the tableau piles are tightly packed at the top. The layout should spread the board over the window instead of leaving it mostly blank.

# The task the page was built for
Build the card game Klondike solitaire in one file, index.html, in this folder. Plain HTML, CSS and JavaScript, no libraries, no network, no image files: draw the cards yourself. It must open by double click in current Chrome.

How it plays:
- The usual rules with one card drawn at a time. Seven tableau piles with 1 to 7 cards, only the top one face up; 24 cards in the stock. On the tableau cards go down by one in alternating colours, a sequence of face-up cards moves together, only a king (with what lies on it) goes on an empty pile. Four foundations go up by suit from the ace. When a face-down card becomes the top of its pile, it turns over by itself.
- A click on the stock turns one card to the waste; a click on the empty stock turns the waste back over, as often as you like. Only the top card of the waste can be played. The top card of a foundation can go back to the tableau.
- Cards are moved by dragging with the mouse; the cards that lie on the dragged one come along. A move that is not allowed glides back. A double click sends a top card to its foundation if it fits.
- Undo for every move, back to the start of the game, with a button and Ctrl+Z. An undone move also turns a card back face down that it had uncovered.
- Points: 10 for a card that comes to a foundation, 5 for a card from the waste to the tableau, 5 for turning over a tableau card, minus 15 for a card taken back from a foundation. Never below 0. Undo also gives back the points as they were before.
- A count of the moves (a turn of the stock is a move, undo does not change the count back) and a clock that starts with the first move and stops at the end.
- When all cards are on the foundations, the game says so with a small animation and offers a new game. The best time is kept in localStorage.

How it looks: a finished game, not a demo. Readable cards with proper pips or a clean modern design of your own, a calm table, smooth moves, a clear hint where a card may be dropped. Everything fits the window without scrolling, also at 375 px width with a finger.

For my tests: cards are written as rank and suit: A 2 3 4 5 6 7 8 9 10 J Q K and S H D C, for example "10H". Put data-card on each card element, data-face="up" or "down", and data-pile on each pile: stock, waste, foundation-1 to foundation-4, tableau-1 to tableau-7. Use data-testid new-game, undo, score, moves and time (score and moves hold only the number). The function window.deal(cards) starts a new game from a list of 52 such texts: the first card goes to pile 1, the next two to pile 2 (the last dealt card of a pile is its open top card), and so on up to pile 7; the other 24 are the stock, the last of the list is drawn first.
