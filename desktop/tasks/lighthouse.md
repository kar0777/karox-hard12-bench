Build a 3D scene in one file, index.html, in this folder: a small rocky island with a lighthouse at dusk. It must open by double click in current Chrome, with no build step.

Use Three.js 0.160.0 from https://unpkg.com/three@0.160.0/ through an import map (three.module.js and OrbitControls only). Everything is made in code: no model files, no image files, no other libraries.

What I want to see:
- The island: irregular rocks, not a cone or a ball, with a wet dark band at the waterline and some grass on top. Stairs or a path lead from a small wooden jetty up to the lighthouse door.
- The lighthouse: a slightly tapering white tower with red bands, a door, at least three windows (lit from inside), a gallery with a railing under the lantern room, a glass lantern room with the lamp inside, and a domed roof with a rod. All parts sit on each other, nothing floats or pokes through.
- The lamp: two opposite light beams that turn slowly (one full turn in 8 to 12 seconds), look like light in haze and fade with distance.
- The sea: moving waves made from several directions, foam or lighter water around the rocks, reflections of the sky colour. The horizon has no visible edge of the water plane.
- A rowing boat tied to the jetty by a rope. It rocks with the waves; the rope stays attached to both ends.
- Five seagulls circling the tower on different paths. Each has a body, head, beak, tail and two wings that flap and sometimes glide, and it faces the way it flies.
- Sky: dusk gradient with a few stars, soft clouds.
- Camera: the whole island is in view at the start; drag to orbit, wheel to zoom, it never goes under water. A small button switches between dusk and night with a smooth change.

It fills the window, handles resizing, runs smoothly on an average PC and has no console errors. Put the Three.js objects on window.app = { scene, camera, controls, renderer } so that I can look around from the console.
