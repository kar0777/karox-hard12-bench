Build a snow globe as a 3D scene in one file, index.html, in this folder. Use Three.js r160 from https://unpkg.com/three@0.160.0/ (import map, one module script), nothing else from the network. It must open by double click in current Chrome.

What I want to see:
- A glass globe on a turned wooden base with a small brass plate. The glass is really glass: clear, with reflections and a bright rim, and you see the inside through it.
- Inside, on a snowy hill that ends cleanly at the glass: a little mountain chapel with a pointed tower, door, lit windows and snow on its roofs, a crooked wooden fence, three or more fir trees with snow on their branches, and a lantern whose warm light falls on the snow around it.
- Snow that falls slowly in the liquid: hundreds of flakes of different size, each with its own drift. They stay inside the globe, do not fall through the hill or the chapel, and lie down on the ground.
- When I shake the globe (a button, the space bar, or grabbing it with the mouse and shaking) it wobbles, the flakes are whirled up and settle again within about 15 seconds.
- A quiet room around it: it stands on a table by a window at dusk, the background out of focus. Soft shadows, warm light inside against cool light outside.
- The camera can be turned with the mouse and zoomed within limits, so that it never goes through the globe or under the table. At rest it moves very slowly.

It should look like a thing one would like to own, seen in a good product film: correct proportions, nothing floats or pokes through something else, every part recognisable from close up. At least 40 frames per second on an ordinary PC, usable at 375 px width, no errors in the console. Put data-testid="shake" on the button.
