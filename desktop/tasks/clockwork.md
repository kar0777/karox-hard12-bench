Build an interactive 3D model of a mechanical clock movement in one file, index.html, in this folder. It must open by double click in current Chrome, with no build step.

Use Three.js 0.160.0 from https://unpkg.com/three@0.160.0/ through an import map (three.module.js and OrbitControls only). Everything is made in code: no model files, no image files, no other libraries.

What I want to see:
- A brass and steel movement between two plates joined by pillars, seen from the front at a three-quarter angle. The front plate is a skeleton (cut out), so the gears behind it are visible.
- A train of at least five gears on their own arbors, with real teeth (not smooth discs) and spokes. Meshing gears have the same tooth size, their teeth interlock without overlapping, they turn in opposite directions, and their speeds follow the tooth counts.
- An escape wheel with an anchor that rocks in step with a swinging pendulum. The escape wheel moves in steps, one tooth per full swing, not smoothly.
- A dial ring with 12 hour marks and three hands (hour, minute, second) that show the real local time of the computer.
- A stand or case that carries the movement, on a table surface, with soft shadows and metal that reflects its surroundings (make the reflections in code).
- Controls in a small clean panel: speed (1x, 10x, 60x), pause, "explode" (a slider that moves the parts apart along the axis and back), and a button that returns to the real time.
- Hovering a part highlights it and shows its name; for a gear also its number of teeth.
- Camera: drag to orbit, wheel to zoom, sensible limits.

It fills the window, handles resizing, runs smoothly on an average PC and has no console errors. Put the Three.js objects on window.app = { scene, camera, controls, renderer } so that I can look around from the console.
