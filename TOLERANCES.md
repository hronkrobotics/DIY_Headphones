# How exact your prints need to be

A *tolerance* is how far a size may be off and still work. Most parts of ROOK are easy. The fits below are the ones to check.

The numbers assume a tuned printer: sizes within 0.1 mm, holes coming out about 0.1 mm small, flat faces within 0.15 mm over 100 mm. Print a test cube and a test hole first. Measure with a caliper (a sliding ruler that reads to 0.01 mm). Measure each size twice, turned a quarter.

| Fit | How exact | How to measure it | Too tight: do this | Too loose: do this |
|---|---|---|---|---|
| Arm in shoulder | the part that slides 9.2 to 9.4 round, 8.0 to 8.2 across the flats | arm at three places; hole with the inside jaws | sand the arm along its length; check it is not bent | some rocking of the cup is normal before the soft ring is on: about 1 mm at the ear with the arm pushed in, about 5 mm with the arm far out. More than 7 mm: print the arm again |
| Ball in the hinge | ball 13.3 to 13.5; flat faces of the halves truly flat | ball between the jaws; halves on a flat table | halves touch before the cup holds: sand the pad, or check the ball | add a strip of thin tape behind a pad, or print thicker pads |
| Hinge halves in the shell | both 31.9 to 32.1 long, their ears 6.4 to 6.6 thick; nose of the outer one 9.6 to 9.8 wide | the outer half drops in by itself, lies flat and does not rock | sand its rounded corners, or the sides of the nose | it rocks: a strip of tape under the loose ear |
| Steel in the shoulder | strip 7.9 to 8.1 wide, 0.77 to 0.83 thick; slot 8.1 to 8.3 wide, 0.85 to 1.05 high | caliper on the strip; push the strip into the slot by hand | a few strokes with a thin file in the slot, never on the steel | a little play is normal and goes away when worn. A lot: one turn of thin tape on the end |
| Length of the steel | 139 to 139.5 along the curve | lay it into the gauge: both ends reach the ends of the walls, or stand out by a hair | file one end | one that is more than 0.5 short presses on the lid instead of the shoulder: cut a new one |
| Notches in the steel, for the ears of the lid | 2.7 to 3.3 wide, 1.7 to 2.3 deep | lay the lid on: both ears drop in | file the notch wider | nothing to do, the notch only stops the steel from sliding out |
| Steel and wires in the edge of the mesh | hollow 8.1 to 8.3 wide, 2.2 to 2.4 high | the strip with two wires on it slides through | a drop of soapy water, or thinner tape around the wires | nothing to do |
| Mesh against the shoulder | ridge 0.85 to 0.95 high, groove 0.95 to 1.05 deep | push them together: no step under your fingernail | clean the groove with a needle | the seam stays open: check that the steel sits all the way in |
| Baffle on shell | both joint faces flat within 0.15 per 100 mm; 1 mm foam tape in the step of the rim | lay the part on glass; no gap wider than a sheet of paper or two | screw will not start: open the baffle hole with a 3.6 mm drill | air leak (weak bass): check the tape goes all the way round, or use slightly thicker tape |
| Magnets in the baffle | hole 5.1 to 5.3, between its three ribs 4.6 to 4.8 | a magnet goes in with a light push and ends just below the surface | scrape the ribs a little | nothing to do, the glue holds it |
| Outer plate in its recess | plate 0.3 smaller than the recess, its edge stands out by 0.4 | width of plate and recess | sand the plate edge | a gap up to 0.3 is only looks |
| Buttons side by side | hole 12.0 to 12.2 | inside jaws | open the hole with a round file | the nut takes up the play |
| Lid in shoulder | 0.15 gap on each side, step under 0.2 | feel it with a fingernail | sand the lid edges | a step: check that nothing is trapped under the lid |
| USB-C plug | plug must go fully in and click | try your own cable | grip of the plug does not enter the hollow: file the hollow wider | plug does not stay in: push the charger board forward |

**Turn the screws the same way every time.** Start all six baffle screws before you tighten any, then tighten them crosswise. Countersunk screws (flat heads that sit level) pull the part into place.

**Speaker clamp ring.** It holds the speaker by its rim. Tighten its four screws evenly until the ring is snug; do not bend it.

**If your printer is off by 0.2 mm**, the foam tape may not seal everywhere, the slots for the steel may need some filing and the four screws of the outer plate may go in slightly crooked. Tune the printer first.

## Drawings

Sizes are in mm. A size written as two numbers gives the smallest and largest the printed part may measure. A boxed size is the exact target; the small frame next to it says how far off it may be. A letter in a square marks the face that the others are measured from.

![Arm](docs/drawings/arm.svg)

![Hinge halves](docs/drawings/socket.svg)

![Shoulder](docs/drawings/shoulder.svg)

![Steel strip](docs/drawings/steel.svg)

![Baffle](docs/drawings/baffle.svg)

![Shell, right](docs/drawings/shell_right.svg)

![Outer plate, right](docs/drawings/outer_plate_right.svg)

![Speaker clamp ring](docs/drawings/clamp.svg)

The full sums behind these limits: `python cad/tolerances.py`. To redraw the sheets after a change: `python cad/drawings.py`.
