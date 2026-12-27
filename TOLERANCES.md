# How exact your prints need to be

A *tolerance* is how far a size may be off and still work. Most parts of ROOK are easy. The fits below are the ones to check.

The numbers assume a tuned printer: sizes within 0.1 mm, holes coming out about 0.1 mm small, flat faces within 0.15 mm over 100 mm. Print a test cube and a test hole first. Measure with a caliper (a sliding ruler that reads to 0.01 mm). Measure each size twice, turned a quarter.

| Fit | How exact | How to measure it | Too tight: do this | Too loose: do this |
|---|---|---|---|---|
| Arm in shoulder | arm 9.5 to 9.7 round, 8.3 to 8.5 across the flats | arm at three places; hole with the inside jaws | sand the arm along its length; check it is not bent | fore and aft rocking of the cup is normal (about 2 mm at the ear with the arm far out). More than 3 mm: print the arm again |
| Ball in the hinge | ball 14.3 to 14.5; flat faces of the halves truly flat | ball between the jaws; halves on a flat table | halves touch before the cup holds: sand the pad, or check the ball | add a strip of thin tape behind a pad, or print thicker pads |
| Hinge half in the shell | half 31.9 to 32.1 long, its two ears 6.4 to 6.6 thick | it drops in by itself and does not rock on the two steps | sand its rounded corners | it rocks: a strip of tape under the loose ear |
| Rail end in shoulder | rail 7.4 to 7.6 wide, 2.9 to 3.1 thick | rail end; pocket with the inside jaws | file the rail end a little at a time | a little play goes away when worn. A lot: wrap one turn of thin tape on the end |
| Wires and mesh in the rail groove | groove 1.25 to 1.45 high, mouth 0.85 to 1.05 | the mesh edge should click in; a 1.2 mm wire presses in with a fingernail | clean the groove with a folded strip of sandpaper | mesh edge slips out: a few small dots of soft glue |
| Baffle on shell | both joint faces flat within 0.15 per 100 mm; 1 mm foam tape in the step of the rim | lay the part on glass; no gap wider than a sheet of paper or two | screw will not start: open the baffle hole with a 3.6 mm drill | air leak (weak bass): check the tape goes all the way round, or use slightly thicker tape |
| Magnets on their step | step 2.0 to 2.2 deep | depth rod of the caliper | magnet stands proud: sand the step or use less glue | cushion holds weakly: a disc of paper under the magnet |
| Outer plate in its recess | plate 0.3 smaller than the recess, its edge stands out by 0.4 | width of plate and recess | sand the plate edge | a gap up to 0.3 is only looks |
| Buttons side by side | hole 12.0 to 12.2 | inside jaws | open the hole with a round file | the nut takes up the play |
| Lid in shoulder | 0.15 gap on each side, step under 0.2 | feel it with a fingernail | sand the lid edges | a step: check that nothing is trapped under the lid |
| USB-C plug | plug must go fully in and click | try your own cable | grip of the plug does not enter the hollow: file the hollow wider | plug does not stay in: push the charger board forward |

**Turn the screws the same way every time.** Start all six baffle screws before you tighten any, then tighten them crosswise. Countersunk screws (flat heads that sit level) pull the part into place.

**Speaker clamp ring.** It holds the speaker by its rim. Tighten its four screws evenly until the ring is snug; do not bend it.

**If your printer is off by 0.2 mm**, the foam tape may not seal everywhere, the rail ends need some filing and the four screws of the outer plate may go in slightly crooked. Tune the printer first.

## Drawings

Sizes are in mm. A size written as two numbers gives the smallest and largest the printed part may measure. A boxed size is the exact target; the small frame next to it says how far off it may be. A letter in a square marks the face that the others are measured from.

![Arm](docs/drawings/arm.svg)
![Hinge half](docs/drawings/socket.svg)
![Shoulder](docs/drawings/shoulder.svg)
![Rail](docs/drawings/rail.svg)
![Baffle](docs/drawings/baffle.svg)
![Shell, right](docs/drawings/shell_right.svg)
![Outer plate, right](docs/drawings/outer_plate_right.svg)
![Speaker clamp ring](docs/drawings/clamp.svg)

The full sums behind these limits: `python cad/tolerances.py`. To redraw the sheets after a change: `python cad/drawings.py`.
