Build a mini golf game in one file, index.html, in this folder. Plain HTML, CSS and JavaScript with a 2D canvas, no libraries, no network, no image or sound files. It must open by double click in current Chrome.

How it plays:
- Six holes seen from above, each with its own layout and par. Hole 1 is a straight lane with nothing in the way. The others use walls at angles, sand (slows the ball down), water (the ball goes back to where it was hit from, one penalty stroke), round bumpers and, on one hole, a windmill with turning blades that block the way.
- To hit the ball, press on it, drag back and let go: it goes the opposite way of the drag, the longer the drag the harder, up to a maximum. While dragging, an arrow shows the direction and the power.
- The ball rolls with friction, bounces off the walls and never passes through them, also at full power. It drops into the hole when it is slow enough and rolls over it when it is too fast. It can be hit again only when it lies still.
- After the ball drops, the game goes on to the next hole by itself after about two seconds. After hole 6 a card shows the strokes and par of every hole and the total. The best total is kept in localStorage.
- The number of the hole, its par, the strokes on this hole and the total are always in view. A button starts the game again from hole 1.
- Short sounds made in code for a hit, a bounce and the drop, with a button that turns them off.

How it looks: a finished little game, not a demo. The course has depth (walls with a height, shadows, a cut lawn), the text is easy to read, small animations make the drop and the splash clear. It fits the window without scrolling, also at 375 px width with a finger.

For my tests: put data-testid="restart" on the button that starts again, and keep window.game up to date with { ball: {x, y}, cup: {x, y}, moving, hole, strokes, total }. ball and cup are positions in CSS pixels of the window (what a mouse event has as clientX and clientY), moving is true while the ball rolls, hole is 1 to 6, total counts the strokes of all holes so far with this one.
