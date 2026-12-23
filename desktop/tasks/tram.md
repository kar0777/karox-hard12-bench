Build a 3D scene in one file, index.html, in this folder: a street corner in an old town on a rainy night, with a tram. It must open by double click in current Chrome, with no build step.

Use Three.js 0.160.0 from https://unpkg.com/three@0.160.0/ through an import map (three.module.js and OrbitControls only). Everything is made in code: no model files, no image files, no other libraries.

What I want to see:
- The street: cobblestones, pavements with kerbs, and two rails set into the road that run through a gentle curve. Puddles and wet stone reflect the lights.
- Houses on both sides, at least six, each different in width, height, colour and roof. Windows have frames; some are lit, some are dark. One house has a cafe on the ground floor with a striped awning, a lit shop window and two tables outside.
- The tram: one car with a rounded body, doors, a row of windows with a warm light inside and seats visible through them, two headlights, wheels that stand on the rails and a pantograph that touches the overhead wire. It drives along the rails, turns with the curve, stops at the tram stop for a few seconds and drives on. It never leaves the rails.
- The tram stop: a shelter with a bench and a sign, and a street clock that shows the real local time of the computer.
- Street lamps, at least six, with visible pools of light on the ground, and the overhead wire hung from poles.
- Rain: falling drops that are easier to see near the lamps, and small rings where they hit the puddles.
- Three people with umbrellas: one waits at the stop, two walk on the pavement with moving legs and never walk through things.
- Camera: the corner with the tram stop is in view at the start; drag to orbit, wheel to zoom, it never goes under the ground. A small button switches the rain off and on with a smooth change.

It fills the window, handles resizing, runs smoothly on an average PC and has no console errors. Put the Three.js objects on window.app = { scene, camera, controls, renderer } so that I can look around from the console.
