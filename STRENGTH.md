# Strength tests

ROOK has not been built yet, so a computer did the stretching, twisting and dropping. It took the real shape of every printed part, its plastic, and the direction of its layers, because a print is much weaker across its layers than along them. The method is called finite element analysis, or FEA.

**How to read the numbers.** Every test looks for the spot that works hardest and says how much of its strength it uses there. Up to 100 % the part springs back. Above that it may stay bent or crack at this spot. In the pictures, dark red marks these places. The bending is drawn larger than it is where you would not see it otherwise. The soft mesh carries almost nothing, so it is left out of the calculation and drawn as a thin veil.

Where a test led to a change, its entry says so.

| Test | Strength used |
|---|---|
| **Every day** | |
| Worn on an average head | 35 % |
| Put on a wide head | 64 % |
| The steel in its slot | 40 % |
| Pulling at the steel | 83 % |
| Hinge screws tightened | 8 % |
| Buttons pressed hard | 18 % |
| Rough hands on the charging plug | 64 % |
| Cushion pulled off | 6 % |
| A screw done up tight | 24 % |
| **Rough use** | |
| Band twisted | 77 % |
| Cup pushed sideways | 31 % |
| Cup pushed to the front | 30 % |
| Cup pulled down | 88 % |
| Cup tilted too far | 101 % |
| A thumb on the outer plate | 19 % |
| Something heavy in the bag | 54 % |
| **Falls from 1.2 m** | |
| The pair lands on its headband | past the limit |
| The pair lands on its headband at a slant | past the limit |
| The pair lands flat on one cup | past the limit |
| The pair lands on both cups, band only | 66 % |
| One cup lands on its outer plate | 117 % |
| One cup lands on its front | 136 % |
| One cup lands on its upper corner | 186 % |
| One cup lands on its buttons | 199 % |


## Every day

### Worn on an average head

[![Worn on an average head](docs/img/test_band_worn.webp)](docs/video/test_band_worn.mp4)

**Load.** The band opens as far as an average head needs.

**Result.** Each cup presses with 4.2 N, as if 430 g lay on your ear. The steel uses 35 % of its strength and the shoulder 32 %.

**Changed after it.** The spring was a printed rail at first. It worked harder, and plastic slowly gives in when it stays bent. Now two strips of spring steel do this work.

`python fea/band.py stretch`

### Put on a wide head

[![Put on a wide head](docs/img/test_band_open.webp)](docs/video/test_band_open.mp4)

**Load.** Both cups are pulled as far apart as it takes to get over a wide head.

**Result.** The steel uses 64 % of its strength and the shoulder 55 %.

**Changed after it.** The steel sits in a slot of the shoulder. The walls beside this slot were 4.6 mm wide and nearly at their limit. They are 5 mm wide now.

`python fea/band.py large`

### The steel in its slot

[![The steel in its slot](docs/img/test_band_pocket.webp)](docs/video/test_band_pocket.mp4)

**Load.** The end of one strip lies loose in its slot, with the small gaps it really has, and is bent as far as when you put the pair on.

**Result.** The steel uses 40 % of its strength.

**Changed after it.** The mouth of the slot opens a little wider now, so the steel does not press on a sharp edge.

`python fea/band.py pocket`

### Pulling at the steel

[![Pulling at the steel](docs/img/test_band_lock.webp)](docs/video/test_band_lock.mp4)

**Load.** Two ears on the lid keep the strips from sliding out. Each strip is pulled with 30 N, about the weight of 3 kg, once outwards and once inwards.

**Result.** Pulled outwards, the ears use 83 % of their strength. They reach their limit at about 36 N. Pushed inwards, the strip rests on the bottom of its slot, which hardly notices.

**Changed after it.** A strip that is too short would push on the ears in both directions. The guide now says how long it has to be.

`python fea/band.py lock`

### Hinge screws tightened

[![Hinge screws tightened](docs/img/test_hinge_clamp.webp)](docs/video/test_hinge_clamp.mp4)

**Load.** The two screws press the hinge halves onto the ball until the cup holds its angle, with about 16 N each.

**Result.** The inner half of the hinge uses 8 % of its strength.

`python fea/arm.py clamp`

### Buttons pressed hard

[![Buttons pressed hard](docs/img/test_cup_button.webp)](docs/video/test_cup_button.mp4)

**Load.** A thumb pushes a button with 30 N and the power switch with 40 N.

**Result.** The shell uses 18 % of its strength.

`python fea/cup.py button`

### Rough hands on the charging plug

[![Rough hands on the charging plug](docs/img/test_cup_usb.webp)](docs/video/test_cup_usb.mp4)

**Load.** The plug is pushed in with 40 N, and bent sideways and up with 20 N.

**Result.** The shell uses 64 % of its strength and the charger holder 42 %.

`python fea/cup.py usb`

### Cushion pulled off

[![Cushion pulled off](docs/img/test_cup_cushion.webp)](docs/video/test_cup_cushion.mp4)

**Load.** The 14 magnets are pulled with 60 N together. That is more than they can hold.

**Result.** The baffle uses 6 % of its strength.

**Changed after it.** The magnets used to lie on a step and were glued. Now each one is pressed into its own hole and ends flush.

`python fea/cup.py cushion`

### A screw done up tight

[![A screw done up tight](docs/img/test_cup_screw.webp)](docs/video/test_cup_screw.mp4)

**Load.** One screw presses the baffle onto its post with 300 N.

**Result.** The shell uses 24 % of its strength.

`python fea/cup.py screw`

## Rough use

### Band twisted

[![Band twisted](docs/img/test_band_twist.webp)](docs/video/test_band_twist.mp4)

**Load.** One cup is held, the other one is pushed to the front.

**Result.** The band gives way: the cup moves 31 mm with 14 N, and nothing uses more than 77 % of its strength.

`python fea/band.py twist`

### Cup pushed sideways

[![Cup pushed sideways](docs/img/test_arm_out.webp)](docs/video/test_arm_out.mp4)

**Load.** The arm is pulled all the way out, and the cup is pushed with 25 N, about the weight of 2.5 kg, outwards and inwards.

**Result.** The arm uses 31 % of its strength. It would take about 77 N to damage it.

**Changed after it.** The arms were 8 mm thick at first and are 9.6 mm thick now.

`python fea/arm.py sideways`

### Cup pushed to the front

[![Cup pushed to the front](docs/img/test_arm_front.webp)](docs/video/test_arm_front.mp4)

**Load.** The same push of 25 N, but to the front and to the back.

**Result.** The arm uses 30 % of its strength. It would take about 89 N to damage it.

`python fea/arm.py sideways`

### Cup pulled down

[![Cup pulled down](docs/img/test_arm_pull.webp)](docs/video/test_arm_pull.mp4)

**Load.** The arm is all the way out, and the cup is pulled down with 80 N, about the weight of 8 kg. Only the small stop screw holds it.

**Result.** The arm uses 88 % of its strength. It reaches its limit at about 91 N.

`python fea/arm.py pull`

### Cup tilted too far

[![Cup tilted too far](docs/img/test_hinge_stop.webp)](docs/video/test_hinge_stop.mp4)

**Load.** The cup is pushed past the end of its swing, with 1 kg at its lower edge, to both sides.

**Result.** The outer half of the hinge uses 101 % of its strength and the soft pads 80 %. That is as much as the hinge can take, so do not force a cup any further.

**Changed after it.** This is the weakest spot of the whole design, and it used to be weaker. The outer half got a nose that catches the arm, two metal spacers hold this half to the shell, and the ball got smaller so that the hollow around it could get thicker.

`python fea/arm.py stop`

### A thumb on the outer plate

[![A thumb on the outer plate](docs/img/test_cup_thumb.webp)](docs/video/test_cup_thumb.mp4)

**Load.** A thumb presses on the middle of the plate with 50 N.

**Result.** The outer plate uses 19 % of its strength.

`python fea/cup.py thumb`

### Something heavy in the bag

[![Something heavy in the bag](docs/img/test_cup_bag.webp)](docs/video/test_cup_bag.mp4)

**Load.** A cup lies on its cushion, and 30 kg lie on its outer plate.

**Result.** The outer plate uses 54 % of its strength and the shell 48 %.

**Changed after it.** The first plate would have cracked. It is thicker now.

`python fea/cup.py bag`

## Falls from 1.2 m

In the films of the whole pair, the fall is about 80 times slower than for real. The cups are see-through, so that you can watch the hinges.

### The pair lands on its headband

[![The pair lands on its headband](docs/img/test_landing_top.webp)](docs/video/test_landing_top.mp4)

**Load.** The whole pair falls onto a hard floor with the headband first. Both cups swing on and pull the band open.

**Result.** The cups reach the end of their hinges so hard that a hinge half is likely to crack. The steel may stay bent. That starts at a height of about 25 cm.

**Changed after it.** The first arms, 8 mm thick, would have snapped. They are 9.6 mm thick now.

`python fea/landing.py top`

### The pair lands on its headband at a slant

[![The pair lands on its headband at a slant](docs/img/test_landing_tilt.webp)](docs/video/test_landing_tilt.mp4)

**Load.** The same fall, but turned a little, so one side has to stop both cups.

**Result.** The cups reach the end of their hinges so hard that a hinge half is likely to crack. The steel may stay bent. That starts at a height of about 10 cm.

`python fea/landing.py tilt`

### The pair lands flat on one cup

[![The pair lands flat on one cup](docs/img/test_landing_side.webp)](docs/video/test_landing_side.mp4)

**Load.** The pair falls on its side. The upper cup keeps falling and lands on the lower one.

**Result.** The cups reach the end of their hinges so hard that a hinge half is likely to crack. The steel stays as it is. That starts at a height of about 20 cm.

**Changed after it.** We tried hinge halves that are printed on their side, so that their layers run the other way. They gave way at the same angle, so they stay flat.

`python fea/landing.py side`

### The pair lands on both cups

[![The pair lands on both cups](docs/img/test_landing_upright.webp)](docs/video/test_landing_upright.mp4)

**Load.** The pair falls the way you would put it down.

**Result.** The steel uses 66 % of its strength and the arm 17 %. The headband and the hinges hold, and nothing stays bent. But both cups hit the floor with their lower edges, and this test does not look at their shells. [The test with a single cup](#one-cup-lands-on-its-buttons) does: a shell can crack there from a height of about 30 cm.

`python fea/landing.py upright`

### One cup lands on its outer plate

[![One cup lands on its outer plate](docs/img/test_drop_face.webp)](docs/video/test_drop_face.mp4)

**Load.** The left cup, the heavier one, falls on a wooden floor with its battery, speaker and buttons inside.

**Result.** The outer plate uses 117 % of its strength and the shell 98 %. That starts at a height of about 85 cm.

**Changed after it.** The outer plate stands out by 0.4 mm, so it meets the floor and not the thin rim around it.

`python fea/drop.py face`

### One cup lands on its front

[![One cup lands on its front](docs/img/test_drop_front.webp)](docs/video/test_drop_front.mp4)

**Load.** The same cup, falling on its front edge.

**Result.** The shell uses 136 % of its strength and the baffle 134 %. That starts at a height of about 65 cm.

`python fea/drop.py front`

### One cup lands on its upper corner

[![One cup lands on its upper corner](docs/img/test_drop_top.webp)](docs/video/test_drop_top.mp4)

**Load.** The same cup, falling on the corner beside the hinge.

**Result.** The shell uses 186 % of its strength and the baffle 120 %. That starts at a height of about 35 cm.

**Changed after it.** The hinge used to sit on two free posts that would have broken off. It sits on a solid block now.

`python fea/drop.py top`

### One cup lands on its buttons

[![One cup lands on its buttons](docs/img/test_drop_bottom.webp)](docs/video/test_drop_bottom.mp4)

**Load.** The same cup, falling on its lower edge with the switch and the button.

**Result.** The shell uses 199 % of its strength and the outer half of the hinge 87 %. That starts at a height of about 30 cm.

**Changed after it.** The arm pulls at the corner behind the hinge in this fall. This corner was sharp and would have cracked. It has a slope now.

`python fea/drop.py bottom`

## What a fall really does

**The hinges give way first.** The cups are heavy, and each one hangs on a ball. When the band stops on the floor, the cups swing on and hit the end of their hinges. A hinge half can crack from a height of about 25 cm when the pair lands on its headband, 20 cm when it lands flat on one cup, and 10 cm when it lands at a slant. When it lands upright, the headband and the hinges hold. Then the cups hit the floor with their lower edges, and that is where a cup is weakest.

The arms hold in all four falls. A hinge half is a small print behind the cushion and quick to change, so make two spare ones of each kind while the printer is set up. A stronger hinge is the next thing to work on.

**The steel may stay bent.** It takes most of the hit when the band lands first. Take the strips out and roll them again.

**A single cup** goes past its limit too when it falls 1.2 m. It is weakest when it lands on its buttons or on the upper corner beside the hinge. There the shell can crack from a height of about 30 to 35 cm, on the buttons first at the end of the charging slot. On its front a cup takes about 65 cm, on the outer plate about 85 cm. A cracked shell is no lost cup. Print a new one and move everything over with a hex key and a soldering iron.

The model glues parts together where they touch. In reality they can slide a little, so the numbers leave out the places right beside such a joint.

## What failed on the way

These designs did not survive their test. They are the reason why the parts look the way they do now.

| First design | What happened | What came after it |
|---|---|---|
| The first arms, 8 mm thick | A fall on the headband snapped them | Arms of 9.6 mm |
| A thin outer plate | It cracked under 30 kg | A thicker plate |
| Hinge screws in two free posts | They broke off when a cup fell on its lower edge | A solid block under the hinge |
| A sharp corner behind the hinge | It cracked when a cup fell on its buttons | A slope in this corner |
| Springs printed from plastic | They worked well at first, but bent plastic slowly gives in | Two strips of spring steel |
| The arm stops at the thin edge of the shell | The edge used all of its strength | A nose on the outer half of the hinge catches the arm first |
| A hinge half held by the screws alone | It tipped when the arm pushed on its nose | Two metal spacers hold it to the shell |
| Hinge halves printed on their side | In a fall they gave way at the same angle | Printed flat, as before |
| Mesh edges of 4.6 mm | The wall beside the steel used 99 % when the band was knocked open | Edges of 5 mm and a wider mouth |

## What the computer cannot know

- The last few percent. The computer cuts every part into small blocks. All 20 tests ran a second time with larger blocks. Half of the numbers moved by less than 5 %, and all but one by at most 10 %. The cup that is tilted too far moved most, from 101 to 82 %. With smaller blocks it gave 96 %.
- How good your print is. Wet filament or a cold nozzle can halve the strength between the layers. Dry PET-CF for 8 hours before you print.
- What happens after years of use. Do not leave the pair in a hot car, and never pull the cushions further apart than 19 cm.
- The exact strength between the layers when they slide on each other. Nobody publishes it, so the tests use an estimate on the low side.
- Anything harder than one fall. Look the pair over after a bad one: arms, hinges, and the shell around the arm.

## Run the tests yourself

The scripts and their results are in [fea](fea). [How to set it up](fea/README.md).
