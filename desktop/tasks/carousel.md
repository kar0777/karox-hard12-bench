Build an old fairground carousel as a 3D scene in one file, index.html, in this folder. Use Three.js r160 from https://unpkg.com/three@0.160.0/ (import map, one module script), nothing else from the network. It must open by double click in current Chrome.

What I want to see:
- A carousel with a round platform, a decorated middle column with mirrors, a striped tent roof with a scalloped edge and a small flag on top. Everything is carried by something: the roof by the column, the horses by their brass poles.
- 12 horses in two rings, at least three different coats, each recognisable as a horse from close up: body, neck, head with ears, four legs in a gallop, mane, tail, saddle and bridle. They go up and down on their poles, neighbours not at the same height, and the poles stay upright and end at the roof and the platform.
- Two benches or a sleigh between the horses.
- Rows of light bulbs along the edge of the roof and the column that go round as a running light. The brightness suits the time of day.
- A button starts and stops the ride: the carousel gets up to speed gently within about 4 seconds and comes to rest just as gently, and the horses rest with it. A slider sets the time of day from afternoon to night; the sky, the light and the shadows go along, and at night the bulbs light up the platform and the ground around it.
- The place around it: paved ground, a ticket booth, a low fence with an entrance, a few trees and lamps. Soft shadows. Nothing floats or pokes through something else.
- The camera can be turned with the mouse and zoomed within limits, so that it never goes under the ground or into the carousel. At rest it moves very slowly.

It should look like a lovingly made model one would like to ride on, not like a test of basic shapes. At least 40 frames per second on an ordinary PC, usable at 375 px width, no errors in the console. Put data-testid="ride" on the button and data-testid="time-of-day" on the slider (a range input, 0 is afternoon, its maximum is night).
