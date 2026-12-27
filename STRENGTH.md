# How strong it is

ROOK has not been built yet, so a computer did the stretching, twisting and dropping. It got the real shape of every printed part, which plastic it is made of and which way its layers lie, because a print is much weaker across its layers than along them. The method is called finite element analysis, or FEA.

**How to read the numbers.** Every test looks for the spot with the highest load and says how much of the strength of the plastic it uses there. Up to 100 % the part springs back. Above that it may stay bent or crack at that spot.

## Wearing it and putting it on

| Test | Strength used |
|---|---|
| Worn on an average head | 45 % |
| Pulled open to put it on a wide head | 74 % |
| One cup turned to the front by 45 mm | 97 % |
| The end of a rail pressing in its pocket | 64 % |

![Pulled open to put it on. The darker the colour, the higher the load.](docs/img/test_band_open.webp)
*Pulled open to put it on. The darker the colour, the higher the load.*

The headband presses each cup against an average head with about 4.6 N, as if a weight of half a kilogram lay on it. If that is too much for you, print the softer pair of rails. There is a firmer pair as well.

## Arm and hinge

| Test | Strength used |
|---|---|
| Cup pushed sideways with 2.5 kg, arm all the way out | 33 % |
| Cup pushed to the front with 2.5 kg, arm all the way out | 40 % |
| Cup pulled down with 10 kg | 97 % |
| Cup tilted past the end of its swing, 1 kg at its lower edge | 68 % |
| Hinge screws tightened | 10 % |

![The arm pulled all the way out and the cup pushed sideways.](docs/img/test_arm_out.webp)
*The arm pulled all the way out and the cup pushed sideways.*

## Everyday life of a cup

| Test | Strength used |
|---|---|
| 30 kg on one cup, as in a full bag | 54 % |
| A thumb on the outer plate, 5 kg | 19 % |
| Charging plug pushed with 4 kg and bent with 2 kg | 70 % |
| Buttons and switch pressed with 3 to 4 kg | 20 % |
| A screw done up tight | 25 % |
| Cushion pulled off with 6 kg | 6 % |

![30 kg on one cup, which lies on its cushion.](docs/img/test_cup_bag.webp)
*30 kg on one cup, which lies on its cushion.*

## Falling from 1.2 m onto a wooden floor

| Test | Strength used |
|---|---|
| The whole headset, onto the headband | 85 % |
| The whole headset, onto the headband at a slant | 90 % |
| The whole headset, flat onto one cup | 58 % |
| The whole headset, onto the lower edges of both cups | 19 % |
| One cup, onto its outer plate | 128 % |
| One cup, onto its front | 148 % |
| One cup, onto its upper corner | 148 % |
| One cup, onto its buttons | 164 % |

![The hardest fall of the whole headset, shown at the moment when the headband bends the most.](docs/img/test_landing_tilt.webp)
*The hardest fall of the whole headset, shown at the moment when the headband bends the most.*

![One cup lands on its outer plate.](docs/img/test_drop_face.webp)
*One cup lands on its outer plate.*

In a fall on the headband nothing should snap, but the two rails may stay a little bent. They are the part that gives way first, on purpose: a new pair costs a few cents. Print a spare pair while the printer is set up.

When a cup hits the floor with a corner, the small spot that touches the floor goes past 100 %. The plastic there is stretched by 3 to 5 %. The data sheet says it tears at 5 % across its layers and at 9 % along them. So expect a dent or a white mark, and with bad luck a crack in the shell. You can print a new shell and move everything over with a hex key and a soldering iron.

In a flat fall onto the outer plate the outer half of the hinge gets a hard knock too. After such a fall, check that the cup still tilts evenly.

The model glues touching parts together. In reality they can slide a little, so the numbers leave out the places right beside such a joint.

## What we changed because of the tests

- **Thicker arms.** With the first ones, 8 mm thick, a fall on the headband would have snapped an arm. They now measure 9.6 mm.
- **A thicker outer plate.** The first one would have cracked under 30 kg.
- **The outer plate stands out by 0.4 mm.** In a flat fall the plate meets the floor now, and not the thin rim around it.
- **The hinge sits on a solid block.** Its two screw posts used to stand free and would have broken off when a cup fell on its lower edge.
- **A slope in the corner behind the hinge.** When a cup falls onto its buttons, the arm pulls hardest at this corner. It was sharp, and a crack there would have taken the hinge off.
- **A frame around the slot for the arm.** The edge of the slot was too thin for a cup that is tilted too far. The ends of the slot are now as round as the arm and lean with it, so the push spreads over a face and not over a sharp edge.
- **More air around the hinge.** One corner of the inner half was only 0.02 mm away from the shell. A printed one would have jammed.
- **A thicker shell, taken out again.** With 1 mm more at the places that meet the floor the cup stopped harder, and the corner fared worse.
- **Rails left as they were.** At 3 mm they are strong enough, and thicker ones would press harder on your head.

## What the computer cannot know

- How good your print is. Wet filament or a cold nozzle can halve the strength between the layers. Dry PET-CF for 8 hours before you print.
- What happens after years of use. A headband that sits stretched in a hot car slowly loses its force. Don't store ROOK stretched over something, and don't pull the cushions further apart than 20 cm.
- The exact strength between the layers when they slide on each other. Nobody publishes it, so we used an estimate on the low side.
- Anything harder than one fall. Look the headset over after a bad one: rails, arms, hinges, and the shell around the arm.

## Run the tests yourself

The scripts and their results are in [fea](fea). [How to set it up](fea/README.md).
