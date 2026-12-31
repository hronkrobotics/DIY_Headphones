# Build

Take it one step at a time. Each step has a picture, the parts it needs, and a way to check that it worked. In the pictures, **orange parts are new in this step** and grey ones are already there.

**On the [website](https://rook.hronk.ca/build) you can tick off every step.**

1. [Get ready](#part-1-get-ready), steps 1 to 4
2. [Print](#part-2-print), steps 5 to 9
3. [Bend the springs](#part-3-bend-the-springs), steps 10 to 12
4. [Speakers and cushions](#part-4-speakers-and-cushions), steps 13 to 15
5. [Hinges](#part-5-hinges), steps 16 to 20
6. [Headband](#part-6-headband), steps 21 to 26
7. [Right cup](#part-7-right-cup), steps 27 to 32
8. [Left cup](#part-8-left-cup), steps 33 to 38
9. [Put it together](#part-9-put-it-together), steps 39 to 45
10. [Make it yours](#part-10-make-it-yours), steps 46 to 49

## Part 1: Get ready

Do this before you print anything big. Cups printed for boards that do not work together are wasted plastic.

### 1. Put your tools on the table

![Step 1: Put your tools on the table](docs/img/tools.webp)

- 3D printer with a **hardened** 0.4 mm nozzle. Carbon fibre grinds a brass nozzle down.
- Soldering iron, with a fine tip for wires and a tip for M3 threaded inserts
- Hex keys 1.5, 2 and 2.5 mm
- Multimeter, calipers and a kitchen scale
- Wire stripper, side cutter, tweezers, flat pliers, and crimping pliers for PH 2.0 plugs
- For the steel: a cutting disc or a triangular file, a flat file, safety glasses and work gloves
- Sandpaper 240 and 400, strong tape, superglue gel and cling film

> Everything else is in the [parts list](BOM.md).

### 2. Measure the parts you bought

![Step 2: Measure the parts you bought](docs/img/bought.webp)

1. Measure every part in the table with calipers.
2. If a size is more than 0.2 mm off, change it in [cad/params.py](cad/params.py).
3. Run the commands from the [README](README.md#files). They make new print files and check that everything still fits.

| Part | Measure | Name | Drawn as, mm |
| --- | --- | --- | --- |
| Cushion | foam thickness, step from the fabric to the magnets | `CU_T CU_BOSS` | 21.5, 2.3 |
| | plastic plate around the magnets, half width and half height | `CU_FLANGE` | 35.4, 45.4 |
| | middle of the magnet band, half width and half height | `MAG_AT` in `cad/made.py` | 28.0, 38.3 |
| | basket: half size at the top, at its floor, depth | `BK_TOP BK_END BK_D` | 25.5 × 35.5, 19.8 × 30, 11.2 |
| Speaker | diameter, height of the rim | `DR_D DR_FRAME` | 50, 7.7 |
| | front mesh: diameter, how far it stands out | `DR_MESH_D DR_PROUD` | 46, 2.6 |
| Amplifier, charger | width, height, thickness | `AMP CHG` | 22 × 18.5 × 1.6, 12 × 16 × 1.2 |
| Buttons | head, hole, depth behind the wall, nut | `BTN_…` | 13.8, 12.2, 13.7, 13.8 |
| Power switch | head, depth behind the wall, nut | `SW_…` | 13.7, 24.5, 14 |
| AUX socket | hole, depth | `AUX_…` | 6.2, 14 |
| Plugs, plugged together | width, thickness, length: 4 pins, 2 pins, small 2 pins | `PLUG4 PLUG2 PLUGM` | 10.2 × 5 × 15, 6.2 × 5 × 15, 5.4 × 3.8 × 11.5 |

**Check:** Every line of the table is ticked off.

> The sizes come from shop drawings and photos. The same board from another shop can be a millimetre bigger.

### 3. Solder the amplifier board

![Step 3: Solder the amplifier board](docs/img/amplifier.webp)

**You need:** MAX97220 amplifier, 4 resistors 10 kΩ, 2 resistors 2 kΩ, capacitor 470 µF, perfboard

1. Cut a piece of perfboard with 14 × 9 holes.
2. Solder on the amplifier, the six resistors and the capacitor as in [Wiring](WIRING.md#amplifier-board).
3. Solder on the wires of the right speaker, the headband and the Bluetooth board. The lengths are in the [table for the right cup](WIRING.md#right-cup).

**Check:** No connection between 5 V and ground when you measure with the multimeter.

> **The resistors protect your ears.** Never leave them out.

### 4. Make it play on the table

![Step 4: Make it play on the table](docs/img/wiring.svg)

1. Connect battery, charger, Bluetooth board, amplifier board and speakers as in the picture. Use clips or thin solder joints that you can open again.
2. Go through the [ten tests](WIRING.md#test-on-the-table-in-this-order) from top to bottom. Stop at the first one that fails.

**Check:** Both speakers play from your phone, and the loudest tone stays below 0.8 V.

> Measure plus and minus of your battery plug before you connect it. Shops do not agree on them.

## Part 2: Print

Start with one small part and measure it. After that you know that your plastic and your settings are good.

### 5. Print one arm and measure it

![Step 5: Print one arm and measure it](docs/img/step_first_part.webp)

**You need:** `arm`, PET-CF

1. Dry the PET-CF: 80 °C for 8 to 12 hours. Wet filament makes weak parts.
2. Print one `arm`. It lies on its flat side in the file, leave it like that. Then the layers run along the arm and it is strong.
3. Measure it with calipers in three places.
4. Hold both ends and try to bend it, as hard as you can.

**Check:** It is 9.5 to 9.7 mm thick, 8.3 to 8.5 mm across its flat sides, and no layer opens.

> Nozzle 270 to 290 °C, bed 80 to 100 °C with glue stick, fan low, slower than 100 mm/s. Too big or too small? Change the flow of your printer first, all other parts will thank you.

### 6. Print the rest

![Step 6: Print the rest](docs/img/plate.webp)

1. Print all files from [cad/out/stl](cad/out/stl). They already lie the right way.
2. 0.2 mm layers, 4 walls, 40 % infill. Use 100 % for the arms.
3. Keep every filament dry while it prints.

| File | Qty | Plastic | Supports |
| --- | ---: | --- | --- |
| `arm` | 2 | PET-CF | none |
| `shoulder` | 2 | PET-CF | yes |
| `socket_nose`, the outer halves of the hinges | 2 + 2 spare | PET-CF | under the two ears |
| `socket`, the inner halves of the hinges | 2 + 2 spare | PET-CF | under the two ears |
| `cover_right` `cover_left`, the lids | 1 + 1 | PET-CF | under the two ears, with a brim |
| `cradle`, holds the battery | 1 | PET-CF | under the four ears |
| `usb_tray`, holds the charger | 1 | PET-CF | under the raised half |
| `clamp`, the rings for the speakers | 2 | PET-CF | none |
| `shell_right` `shell_left` | 1 + 1 | ASA or ASA-GF | inside only |
| `face_right` `face_left`, the outer plates | 1 + 1 | ASA or ASA-GF | none |
| `baffle`, the coloured ring | 2 | ASA or PETG | under the flat ring and the seat of the speaker |
| `mesh` | 1 | TPU 95A | none |
| `pad`, for the hinges | 4 | TPU 95A | none |
| `slide_ring` | 2 | TPU 95A | none |
| `light` | 1 | clear PETG | none |
| `tool_body` `tool_yoke` `tool_knob` `tool_gauge`, to bend the steel | 1 each | PETG or PLA | none |
| `test_plate`, for the sound tests | 1 | any | none |
| `test_ring`, to try the cushion and its magnets | 1 | any | none |

**Check:** No part has a crack between its layers when you try to bend it by hand.

> **No carbon fibre for the right shell and its outer plate.** It can block Bluetooth. Print the spare hinge halves too: they are what [breaks first in a fall](STRENGTH.md#what-a-fall-really-does).

### 7. Clean the parts and try how they fit

![Step 7: Clean the parts and try how they fit](docs/img/step_fits.webp)

1. Cut off the supports. Sand the outside wet, first 240, then 400. Wet, because the fibres itch and you should not breathe them in.
2. Try every pair in the table with your hands.
3. Too tight? Sand a little off the part that is easier to reach. Too loose? Print that part again 0.1 mm bigger.

| Try this | It should feel like this |
| --- | --- |
| steel strip in the slot of a shoulder | slides in by hand, hardly any wobble |
| arm in a shoulder, with its soft ring | slides with light friction, does not rattle |
| ball of the arm between two hinge halves with pads | turns smoothly, does not fall out |
| magnet in one hole of the baffle | goes in with a light push, the glue comes later |
| baffle in a shell | drops in, no gap around it |
| outer plate in a shell | drops in, its edge stands out a little |
| charger in its holder | slides in to the stop |

**Check:** Every pair feels like the table says.

### 8. Melt the threads into the shells

![Step 8: Melt the threads into the shells](docs/img/step_inserts_shell.webp)

**You need:** `shell_right`, `shell_left`, 17 inserts M3

1. Set the soldering iron to about 250 °C.
2. Put an insert on its hole with the narrow end down. Press gently with the iron until it is level with the plastic. Do not push hard, let the heat do the work.
3. Press it flat with something cold and metal while it sets.
4. Six go into the rim and two into the posts for the hinge. The left shell gets one more for the charger.

**Check:** A screw goes into each one straight and by hand.

### 9. Melt the threads into the baffles

![Step 9: Melt the threads into the baffles](docs/img/step_inserts_baffle.webp)

**You need:** 2 `baffle`, 8 inserts M3

1. Turn a baffle so that the coloured rim lies on the table.
2. Melt four inserts into the posts around the round opening.
3. Do the same with the second baffle.

**Check:** The inserts do not stick out. The speaker has to lie flat on its seat.

## Part 3: Bend the springs

Two strips of spring steel press the cups on. They come straight from the shop. A printed tool gives them their curve, and a printed gauge tells you when it is right. Wear glasses and gloves: the strip is sharp and it jumps.

### 10. Build the bending tool

![Step 10: Build the bending tool](docs/img/step_tool.webp)

**You need:** `tool_body`, `tool_yoke`, `tool_knob`, 3 bearings 608, 4 bolts M8 × 40 with nuts

1. Hold a bearing between the walls at the bottom. Push a bolt through from the back until its head sits in the hollow, and turn on a nut in front. Do the same on the other side.
2. Fix the third bearing in the small arch with a bolt and a nut, and slide the arch into the window from the front.
3. Push the last nut into its slot from the back. Turn the last bolt into it from above until its tip sits in the hollow of the arch.
4. Press the knob onto the head of this bolt.
5. Screw the foot to a board, or clamp it to the table.

**Check:** All three rollers turn easily, and the knob moves the middle one up and down.

### 11. Roll the first strip

[![Step 11: Roll the first strip](docs/img/film_bend.webp)](docs/video/bend.mp4)

**You need:** spring steel strip 8 × 0.8 mm, `tool_gauge`

1. Cut a piece of 24 cm from the strip. Scratch it deeply with the file or the cutting disc, then break it off.
2. Push it through between the rollers. Turn the knob until the middle roller just touches it. Look at the mark on the knob: this is zero.
3. Turn the knob **6 full turns** further.
4. Hold the strip with pliers and pull it all the way through, in one slow move.
5. Lay it into the curved slot of the gauge. Not round enough? Turn 3 marks deeper and pull it through again. Nearly right? Go on with 1 mark at a time. There are 12 marks around the knob.

**Check:** The strip drops into the slot of the gauge by itself.

> Hard steel needs up to 8 turns. The first and the last 3 cm stay straight, that is why the piece is longer. Too round? Turn the strip over and pull it through once, with the roller only lightly down. Do the second strip with the same setting.

### 12. Cut both strips to length

![Step 12: Cut both strips to length](docs/img/step_cut.webp)

**You need:** 2 bent strips

1. Lay a strip into the gauge. The curved part has to fill the slot.
2. Mark the two ends where the walls of the gauge end, and the two notches where the walls have a gap.
3. Cut it at the ends, a hair too long rather than too short. It has to be 139 to 139.5 mm long, measured along the curve. A shorter one would press on the lid instead of the shoulder.
4. File the two notches into the **same** edge, 3 mm wide and 2 mm deep.
5. Round all corners and edges with the file.

**Check:** Both strips look the same when you lay them on each other, and nothing scratches your finger.

> Keep the strip cool while you grind: dip it into water. If the steel turns blue, it has lost its spring there.

## Part 4: Speakers and cushions

Do this part twice, once for each side. Both sides are the same.

### 13. Glue the magnets into the baffle

*Twice*

![Step 13: Glue the magnets into the baffle](docs/img/step_magnets.webp)

**You need:** `baffle`, cushion, 14 magnets 5 × 2 mm, glue, cling film

1. Lay a cushion on the table with its magnets up, and put cling film over it. The film keeps the glue off.
2. Try it without glue first: hold the baffle on the cushion. The basket goes through the opening, and the 14 holes lie over the magnetic band.
3. Set 14 magnets on the film, one where each hole will be. The cushion turns each one to its right side by itself.
4. Put a small drop of glue into each hole of the baffle.
5. Lower the baffle onto the magnets and press it down until it lies flat. Let the glue dry, then lift it off and pull the film away.

**Check:** No magnet stands out of the baffle and none comes loose. The cushion snaps on by itself.

> Use superglue gel or two-part glue. Three small ribs in each hole hold the magnet while it dries. To get a magnet out again, push a paper clip through the small hole behind it. Not sure about your cushion? Print `test_ring` first, a thin slice of the baffle, and try it on. Keep magnets away from children and from bank cards.

### 14. Fix the speaker with its ring

*Twice*

![Step 14: Fix the speaker with its ring](docs/img/step_driver.webp)

**You need:** 50 mm speaker, `clamp`, 1 mm foam tape, 4 screws M3 × 8

1. Stick thin foam tape on the round seat, as one closed ring.
2. Lay the speaker on it, with its front down, towards the ear.
3. Lay the clamp ring on the speaker. Its thin part goes to the top, two cables cross there later.
4. Turn in the four screws, crosswise, just until the speaker cannot move.

**Check:** Hold it against the light: no light comes through beside the speaker.

> An air leak here takes away the bass.

### 15. Solder the small plug to the speaker

*Twice*

![Step 15: Solder the small plug to the speaker](docs/img/step_speaker_plug.webp)

**You need:** small plug with 2 pins, heat-shrink tube

1. Solder the two wires of a small plug to the speaker, one to each contact. Mark plus.
2. Keep the iron on a contact for less than two seconds, or the thin wire of the speaker comes loose.
3. Pull heat-shrink tube over the contacts.

**Check:** The multimeter shows about 32 Ω at the plug.

## Part 5: Hinges

Do this part twice. The hinge is a ball, held between two printed halves. Two screws press them together, so you decide how easily the cup tilts.

### 16. Put the soft pads into the hinge halves

*Twice*

![Step 16: Put the soft pads into the hinge halves](docs/img/step_pads.webp)

**You need:** `socket_nose`, `socket`, 2 `pad`

1. Bend a soft pad and press it into the round hollow of each half.
2. Its two small ears go into the notches at the sides.
3. One half has a **nose**. This is the outer one.

**Check:** The pads stay in when you turn the halves over.

### 17. Screw the outer half into the shell

*Twice*

![Step 17: Screw the outer half into the shell](docs/img/step_half_out.webp)

**You need:** shell, `socket_nose` with its pad, 2 spacers M3, 6 mm

1. Lay the shell on its outside, so the open side looks up.
2. Take the half **with the nose**, with its pad looking at you. Bring it in from the middle of the cup.
3. Push it up against the top of the shell, nose first, then lay it down. The short posts of the shell go into its hollows.
4. Turn a spacer through each of its two holes into the post below. Tighten both with the flat pliers until they sit firmly.

**Check:** The half lies flat and does not move. From outside you do not see its nose.

> The arm stops against this half. So the thin wall of the shell never has to hold it.

### 18. Push the arm through the slot

*Twice*

![Step 18: Push the arm through the slot](docs/img/step_arm.webp)

**You need:** `arm`, 3 mm foam

1. Push the small foam piece over the arm, down to the ball.
2. Hold the arm so that its **long groove looks at you**.
3. From inside, push its thin end out through the slot of the shell. Keep pulling until the ball drops into the hollow.
4. Press the foam against the slot from inside. It keeps dust and air out.

**Check:** The ball lies in the pad and the groove still looks at you.

### 19. Snap the soft ring onto the arm

*Twice*

![Step 19: Snap the soft ring onto the arm](docs/img/step_ring.webp)

**You need:** `slide_ring`

1. Stretch the soft ring over the upper end of the arm.
2. Let it snap into the shallow groove just below the end.

**Check:** The ring sits in its groove all around.

> Try the arm in the headband before you put the ring on: it has to slide freely and may rattle a little. If it sticks, sand the part that goes in. The ring then takes the rattle away.

### 20. Close the hinge

*Twice*

![Step 20: Close the hinge](docs/img/step_half_in.webp)

**You need:** `socket` with its pad, 2 screws M3 × 8, 2 washers M3, 2 rubber rings 3 × 1.5 mm

1. Lay the half without a nose on the ball. Its two holes go over the spacers.
2. Push a washer and then a rubber ring on each of the two screws, and turn them into the spacers.
3. Tighten them in turns, a quarter turn at a time.
4. Stop when the cup stays where you tilt it, but still moves with two fingers.

**Check:** Hold the arm. The cup does not sink down by itself.

> The small gap between the halves is right. If they touch, the pads are too thin.

## Part 6: Headband

The steel hides in the two thick edges of the soft mesh, and the four wires lie on it.

### 21. Lay the wires on the steel

![Step 21: Lay the wires on the steel](docs/img/step_wires.webp)

**You need:** 2 bent strips, 4 wires, 70 cm

1. Cut four wires of 70 cm: red, black, white and blue.
2. Lay red and black side by side on the **inside** of the curve of one strip, white and blue on the other strip.
3. Leave the same length on both sides. Hold them with two short pieces of thin tape, one at each end of the steel.

**Check:** The wires lie flat and do not cross.

### 22. Push the steel into the mesh

![Step 22: Push the steel into the mesh](docs/img/step_mesh.webp)

**You need:** `mesh`

1. The two thick edges of the mesh are hollow. The side that lay on the printer goes to the outside.
2. Push a strip into one edge, with its wires on it and its **notches to the middle** of the mesh. It comes out on the other side.
3. Do the same with the second strip: red and black go to the **back**.
4. Take the tape off again. So the steel can come out later without the wires.

**Check:** 15 mm of steel look out at each of the four ends.

> Does it stick? A drop of soapy water helps. Let it dry before you go on.

### 23. Put on the first shoulder

![Step 23: Put on the first shoulder](docs/img/step_shoulder_R.webp)

**You need:** `shoulder`

1. Lead all four wires through the two openings into the hollow of the shoulder.
2. Push the two ends of the steel into their slots. They are bent, so **swing the shoulder on along the curve**.
3. Push until the mesh and the shoulder meet.

**Check:** The seam is closed all around, and the notch of each strip shows in the hollow.

### 24. Put on the second shoulder

![Step 24: Put on the second shoulder](docs/img/step_shoulder_L.webp)

**You need:** `shoulder`

1. Do the same on the other side.
2. Lay the headband on the table. Both shoulders must stand straight.

**Check:** The band does not rock on the table.

### 25. Pull the wires into the sleeve

![Step 25: Pull the wires into the sleeve](docs/img/step_sleeve.webp)

**You need:** 2 × 23 cm braided sleeve, 3 mm

1. Cut a piece of braided sleeve, 23 cm long. Melt its ends a little so they do not fray.
2. Pull all four wires through it.
3. Lead it from the hollow down through the hole for the arm, until its upper end sits in the hollow.
4. Wind tape around this end until it is 5 mm thick. So it cannot slip into the arm.
5. Do the same on the other side.

**Check:** Pull gently at the sleeve below. Nothing moves in the hollow.

### 26. Close the shoulders

![Step 26: Close the shoulders](docs/img/step_lid.webp)

**You need:** `cover_right`, `cover_left`, 2 countersunk screws M3 × 6

1. The lids are marked **R** and **L** for the ear they belong to.
2. Bring the lid in from the side of the head. Its two ears drop into the notches of the steel. Now the strips cannot slide out.
3. Turn in one short screw until the lid lies flush. It cuts its own thread, so stop when it is snug.

**Check:** Pull the two shoulders 3 cm further apart and let go. Nothing clicks and nothing opens.

## Part 7: Right cup

Here sit the Bluetooth board, the amplifier and the three music buttons.

### 27. Lead the button wires into the cup

![Step 27: Lead the button wires into the cup](docs/img/step_button_wires.webp)

**You need:** 3 buttons, right shell

1. Take the nuts off three buttons.
2. From outside, push the wires of each button through its hole, and then through its nut.
3. Let the buttons hang outside for now. The Bluetooth board does not fit past them once they are in.

**Check:** Three buttons hang outside, three nuts hang inside on the wires.

### 28. Solder the wires to the Bluetooth board

![Step 28: Solder the wires to the Bluetooth board](docs/img/step_bluetooth_wires.webp)

**You need:** Bluetooth board, wire, heat-shrink tube

1. Lay the board beside the cup.
2. Join one wire of each button and solder them to hole **4** of the key row, counted from the USB end.
3. Solder the other wire of the middle button to hole **5**, of the back button to hole **6**, of the front button to hole **7**.
4. Solder a red wire of 13 cm to the output leg of the 78M05, and a black one to its metal tab. The 78M05 is the flat black part between the two blue capacitors.
5. Pull heat-shrink tube over every joint.

**Check:** Connect the 5 V from the table test. The middle button starts and stops the music.

> **Do not use the round power socket** of the board. That one wants 8 to 24 V.

### 29. Put in the outer plate and the board

![Step 29: Put in the outer plate and the board](docs/img/step_face_R.webp)

**You need:** `face_right`, 4 screws M3 × 5

1. Lay the outer plate into the shell from outside, with the name the right way up.
2. Bring in the board from inside: lower edge first, then lay the upper edge down behind the hinge.
3. Fasten the board with four short screws. They go through the board into the plate, and the shell is held in between.

**Check:** The edge of the plate stands out a little, the same all around, and nothing clicks when you press on it.

### 30. Fasten the buttons and the AUX socket

![Step 30: Fasten the buttons and the AUX socket](docs/img/step_buttons.webp)

**You need:** AUX socket

1. Pull the buttons into their holes.
2. Hold each nut with flat pliers and turn the button from outside until it is tight.
3. Push the AUX socket through its hole from inside. Its nut goes on from outside.
4. Push the spare wire down beside the buttons.

**Check:** Every button clicks and springs back.

### 31. Slide in the amplifier board

![Step 31: Slide in the amplifier board](docs/img/step_amplifier.webp)

**You need:** amplifier board

1. Hold the amplifier board with its parts towards the middle of the cup.
2. Slide it into the two rails at the front wall until it stops.
3. Solder the red and the black wire of the Bluetooth board to 5 V and ground.

**Check:** It does not rattle when you shake the cup.

> Loose in its rails? Put a strip of tape on the edge of the board.

### 32. Plug in the two sound cables

![Step 32: Plug in the two sound cables](docs/img/step_plugs_FG.webp)

**You need:** cable that came with the board

1. Plug **F** goes from AUX OUT of the Bluetooth board to the amplifier.
2. Plug **G** goes from the AUX socket to AUX IN.
3. Both sockets on the board look the same. Measure which one is connected to the round AUX IN jack.

**Check:** The cables lie flat along the wall, clear of the middle where the speaker goes.

## Part 8: Left cup

Here sit the battery, the charger, the power switch and the battery lights.

### 33. Put in the battery lights

![Step 33: Put in the battery lights](docs/img/step_light.webp)

**You need:** `light`, battery gauge

1. Solder a red wire of 7 cm to plus of the small board with the lights, and a black one of 3 cm to minus.
2. Press the clear part into the four slots from inside.
3. Press the small board into the hollow behind it, with its lights looking out. A strip of tape holds it.

**Check:** From outside you see four bars inside a little battery sign.

> Later you press the small button beside the switch: four bars are full, one bar means charge soon.

### 34. Lay the battery into its holder

![Step 34: Lay the battery into its holder](docs/img/step_battery.webp)

**You need:** `cradle`, battery

1. Stick a strip of soft double-sided tape on the floor of the holder.
2. Lay in the battery. Its wires come out through the gap at the top.

**Check:** Nothing sharp touches the battery, and it cannot slide.

> Never bend, squeeze or pierce the battery. If it is swollen, do not use it.

### 35. Put in the outer plate and the battery

![Step 35: Put in the outer plate and the battery](docs/img/step_face_L.webp)

**You need:** `face_left`, 4 screws M3 × 5

1. Lay the outer plate into the shell from outside, with the name the right way up.
2. Bring in the holder from inside: lower edge first, then lay the upper edge down behind the hinge.
3. Fasten it with four short screws.

**Check:** The edge of the plate stands out a little, the same all around, and the battery wires are free.

### 36. Fasten the switch and the battery button

![Step 36: Fasten the switch and the battery button](docs/img/step_switch.webp)

**You need:** power switch, 1 button

1. The power switch goes into the middle hole, the fourth button into the front hole.
2. Lead the wires through the hole and the nut first, then push the part in and tighten the nut from inside.

**Check:** The switch stays pressed, the button springs back.

> The switch is long. It only goes in after the battery holder.

### 37. Solder the charger and slide it into its holder

![Step 37: Solder the charger and slide it into its holder](docs/img/step_charger.webp)

**You need:** USB-C charger, `usb_tray`, plugs A and B

1. Lay the charger beside the cup and solder on all wires of the [table for the left cup](WIRING.md#left-cup): battery plug, power switch, battery button and lights, and the plug to the headband.
2. Slide the charger into its holder, under the two small lips, until it meets the stop.

**Check:** The charger cannot move in the holder, only back out the way it came.

> Do this with the battery unplugged.

### 38. Screw the charger into the cup

![Step 38: Screw the charger into the cup](docs/img/step_charger_in.webp)

**You need:** 1 screw M3 × 8

1. Bring the holder in at the middle of the cup, below the screw post.
2. Slide it to the wall until the USB socket sits in its opening.
3. Fix it with one screw.

**Check:** Plug a USB-C cable in and out ten times. Nothing moves.

## Part 9: Put it together

Now the headband and the cups meet.

### 39. Slide the arms into the headband

*Both sides*

![Step 39: Slide the arms into the headband](docs/img/step_thread.webp)

1. Lead the sleeve with the four wires through the hole in the arm, from the top to the ball. It comes out inside the cup.
2. Slide the arm into the shoulder. The long groove looks to the head.
3. Right cup under the lid with the R, left cup under the L.

**Check:** The arm slides up and down and the cable follows.

### 40. Turn in the stop screw

*Both sides*

![Step 40: Turn in the stop screw](docs/img/step_stop_screw.webp)

**You need:** 2 set screws M3 × 3

1. Pull the arm about halfway out.
2. Turn the small screw into the shoulder from the side of the head, until it touches. Then turn it back a quarter turn.
3. Its tip now runs in the groove, so the arm cannot fall out.

**Check:** Pull hard. The arm stops at the end and still slides freely.

### 41. Tie down the cable

*Both sides*

![Step 41: Tie down the cable](docs/img/step_ties.webp)

**You need:** 4 cable ties, 2.5 mm

1. Pull the arm all the way out.
2. Leave a loop of 10 cm between the ball and the hole in the screw post. It needs this length to follow the arm and the tilting cup.
3. Push the cable through the hole and put one small cable tie on each side of it, tight.

**Check:** Pull at the arm and tilt the cup. Only the loop moves, never the plug.

### 42. Crimp the plugs of the headband

![Step 42: Crimp the plugs of the headband](docs/img/step_plug_BD.webp)

**You need:** 2 plugs PH 2.0 with 4 pins

1. Strip 2 mm of each wire, crimp on the contacts and click them into the plug. The colours are in [Wiring](WIRING.md#what-plugs-into-what).
2. Measure every wire from the left plug to the right plug.
3. Plug in **B** in the left cup and **D** in the right cup.

**Check:** Each wire beeps with its own colour on the other side, and with no other.

> Do this now and not earlier. The plug does not fit through the arm.

### 43. Listen before you close it

![Step 43: Listen before you close it](docs/img/step_first_sound.webp)

1. Plug in the speakers and the battery.
2. Turn the volume to the lowest step, switch on, connect your phone and play something.
3. Move both arms and tilt both cups while it plays.
4. Try every button, the AUX socket and the battery lights. Then plug in the charger.

**Check:** No crackling and no dropouts, whatever you move.

> If it is silent on one side, measure the plug of that side first.

### 44. Close the cups

*Both sides*

![Step 44: Close the cups](docs/img/step_close.webp)

**You need:** 12 countersunk screws M3 × 8, felt, 1 mm foam tape

1. Stick a small piece of felt over the vent hole, from inside.
2. Stick 1 mm foam tape into the small step on the rim of the shell, as one closed ring.
3. Plug in the speaker, fold its cable to the side, and lower the baffle. In the right cup the two sound cables lie under the thin place at the top of the clamp ring.
4. If the baffle touches something, lift it and look: move the cable, or bend the tall round part of the Bluetooth board a little away from the speaker. Never press.
5. Turn in the six countersunk screws, crosswise, until the baffle is flush.

**Check:** No gap around the baffle, and no wire is pinched.

### 45. Click on the cushions

*Both sides*

![Step 45: Click on the cushions](docs/img/step_cushion_on.webp)

**You need:** 2 cushions

1. Hold the cushion near the baffle. The magnets pull it into place.
2. The deeper side goes to the back, behind the ear.

**Check:** It holds when you shake the headphones.

> To clean or change them, just pull them off.

## Part 10: Make it yours

Ten minutes now make them comfortable for years.

### 46. Set the hinges

[![Step 46: Set the hinges](docs/img/film_hinge.webp)](docs/video/hinge.mp4)

1. Put the headphones on. Both cups should lie flat against your head by themselves.
2. Too stiff or too loose? Take off the cushion and the baffle, and turn both hinge screws a little, the same amount.

**Check:** The cups follow your head, but stay in place when you take them off.

### 47. Set the pressure

[![Step 47: Set the pressure](docs/img/film_wear.webp)](docs/video/wear.mp4)

1. Wear them for ten minutes without music.
2. If they press too much, the strips need a slightly wider curve. If they slip when you bow your head, they need a tighter one.
3. Open both lids, slide one shoulder off and pull the steel out. The wires stay in the mesh. Roll both strips again and put everything back. One mark on the knob changes the pressure by about a tenth.

**Check:** You forget that you wear them.

> Both strips need the same curve. Lay them on each other to compare.

### 48. Check that everything holds

[![Step 48: Check that everything holds](docs/img/film_test_arm_pull.webp)](docs/video/test_arm_pull.mp4)

1. Pull each cup with 2 kg.
2. Pull both arms out halfway. Open the band until the cushions are 18 cm apart, and let it close again. Do this twenty times.
3. Charge them once completely and stay with them.

**Check:** Nothing slips, clicks or gets hot.

> Never pull the cushions further apart than 19 cm, or the steel may stay open a little. Do not leave them in a hot car. PET-CF gets soft at about 75 °C.

### 49. Make them sound right

![Step 49: Make them sound right](docs/img/bass.png)

1. Follow [Sound tests](TESTS.md). It takes one evening and a cheap microphone.

**Check:** You want to listen to all your music again.
