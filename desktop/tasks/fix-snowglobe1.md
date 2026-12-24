The page index.html in this folder was built for the task below and is nearly finished. Someone who saw only the task and pictures of the page (1400 px wide; the same with the system set to dark, where the page has a dark look; 375 px wide), not the code, claims the faults listed here. Some claims may be wrong: small things are easily misread in a picture. For each one look at that place of the page yourself, in the size and theme named, at full size, before you change anything. Fix the ones that are true at their cause, leave the rest, keep everything else of the page as it is, look once more at what you changed and finish.

**1. Desktop picture, base of the globe:** The task requires a small brass plate on the turned wooden base, but nothing of the sort is visible anywhere on the front of the dark wooden foot — the front face is plain wood with no plate, plaque or engraving to be seen. It should show a recognisable brass plate on the front of the base.

**2. Desktop picture, top of the globe:** The glass is supposed to have a bright rim, but along the upper half of the sphere the edge disappears completely into the dark wall — no rim highlight, no reflection line, so the top of the globe looks cut off and the sphere reads as an open bowl rather than closed glass. There should be a visible bright rim/reflection running around the upper glass edge, as there faintly is on the sides.

**3. Phone picture, bottom-left helper text:** The line "Grab the globe and shake it · or press Space" wraps so that the single word "Space" sits alone on its own line below. The text block should wrap cleanly (e.g. break before "or press") instead of orphaning one word.

# The task the page was built for
Build a snow globe as a 3D scene in one file, index.html, in this folder. Use Three.js r160 from https://unpkg.com/three@0.160.0/ (import map, one module script), nothing else from the network. It must open by double click in current Chrome.

What I want to see:
- A glass globe on a turned wooden base with a small brass plate. The glass is really glass: clear, with reflections and a bright rim, and you see the inside through it.
- Inside, on a snowy hill that ends cleanly at the glass: a little mountain chapel with a pointed tower, door, lit windows and snow on its roofs, a crooked wooden fence, three or more fir trees with snow on their branches, and a lantern whose warm light falls on the snow around it.
- Snow that falls slowly in the liquid: hundreds of flakes of different size, each with its own drift. They stay inside the globe, do not fall through the hill or the chapel, and lie down on the ground.
- When I shake the globe (a button, the space bar, or grabbing it with the mouse and shaking) it wobbles, the flakes are whirled up and settle again within about 15 seconds.
- A quiet room around it: it stands on a table by a window at dusk, the background out of focus. Soft shadows, warm light inside against cool light outside.
- The camera can be turned with the mouse and zoomed within limits, so that it never goes through the globe or under the table. At rest it moves very slowly.

It should look like a thing one would like to own, seen in a good product film: correct proportions, nothing floats or pokes through something else, every part recognisable from close up. At least 40 frames per second on an ordinary PC, usable at 375 px width, no errors in the console. Put data-testid="shake" on the button.
