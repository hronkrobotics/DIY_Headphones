# Build

Take it one step at a time. Each step has a picture, the parts it needs, and a way to check that it worked. In the pictures, **orange parts are new in this step** and grey ones are already there.

**On the [website](https://rook.hronk.ca/build) you can tick off every step.**

1. [Get ready](#part-1-get-ready), steps 1 to 4
2. [Print](#part-2-print), steps 5 to 9
3. [Speakers and cushions](#part-3-speakers-and-cushions), steps 10 to 13
4. [Hinges](#part-4-hinges), steps 14 to 18
5. [Headband](#part-5-headband), steps 19 to 24
6. [Right cup](#part-6-right-cup), steps 25 to 30
7. [Left cup](#part-7-left-cup), steps 31 to 36
8. [Put it together](#part-8-put-it-together), steps 37 to 43
9. [Make it yours](#part-9-make-it-yours), steps 44 to 47

## Part 1: Get ready

Do this before you print anything big. Cups printed for boards that do not work together are wasted plastic.

### 1. Put your tools on the table

- 3D printer with a **hardened** 0.4 mm nozzle. Carbon fibre grinds a brass nozzle down.
- Soldering iron, with a fine tip for wires and a tip for M3 threaded inserts
- Hex keys 1.5, 2 and 2.5 mm
- Multimeter, calipers and a kitchen scale
- Wire stripper, side cutter, tweezers, flat pliers, and crimping pliers for PH 2.0 plugs
- Epoxy glue, sandpaper 240 and 400, a small brush

> Everything else is in the [parts list](BOM.md).

### 2. Measure the parts you bought

1. Measure every part in the table with calipers.
2. If a size is more than 0.2 mm off, change it in [cad/params.py](cad/params.py).
3. Run the commands from the [README](README.md#files). They make new print files and check that everything still fits.

| Part | Measure | Name | Drawn as, mm |
| --- | --- | --- | --- |
| Cushion | foam thickness, step from the fabric to the magnets | `CU_T CU_BOSS` | 21.5, 2.3 |
| | plastic plate around the magnets, half width and half height | `CU_FLANGE` | 35.4, 45.4 |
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

Start with one small part and test it. After that you know that your plastic and your settings are good.

### 5. Print one rail and test it

![Step 5: Print one rail and test it](docs/img/step_rail.webp)

**You need:** `rail`, PET-CF

1. Dry the PET-CF: 80 °C for 8 to 12 hours. Wet filament makes weak parts.
2. Print one `rail`. It lies on its side in the file, leave it like that. Then the layers run along the rail and it bends without breaking.
3. Stand it on a kitchen scale like a bridge, with both ends on paper, and press down on the top until it is 10 mm lower.
4. Let go and press again, twenty times.

**Check:** The scale shows about 1.2 kg, and the rail springs back to its shape every time.

> Nozzle 270 to 290 °C, bed 80 to 100 °C with glue stick, fan low, slower than 100 mm/s. 0.2 mm layers, 5 walls, 100 % infill for the rails.

### 6. Print the rest

![Step 6: Print the rest](docs/img/plate.webp)

1. Print all files from [cad/out/stl](cad/out/stl). They already lie the right way.
2. 0.2 mm layers, 4 walls, 40 % infill. Use 100 % for rails and arms.
3. Print two more rails as spares. In a hard fall they give way first.
4. Keep every filament dry while it prints.

| File | Qty | Plastic | Supports |
| --- | ---: | --- | --- |
| `rail` | 2 | PET-CF | none |
| `arm` | 2 | PET-CF | none |
| `shoulder` | 2 | PET-CF | yes |
| `socket`, the halves of the hinges | 4 | PET-CF | none |
| `cover_right` `cover_left`, the lids | 1 + 1 | PET-CF | under the two ears, with a brim |
| `cradle`, holds the battery | 1 | PET-CF | under the four ears |
| `usb_tray`, holds the charger | 1 | PET-CF | none |
| `clamp`, the rings for the speakers | 2 | PET-CF | none |
| `shell_right` `shell_left` | 1 + 1 | ASA or ASA-GF | inside only |
| `face_right` `face_left`, the outer plates | 1 + 1 | ASA or ASA-GF | none |
| `baffle`, the coloured ring | 2 | ASA or PETG | under the seat of the speaker |
| `mesh` | 1 | TPU 95A | none |
| `pad`, for the hinges | 4 | TPU 95A | none |
| `slide_ring` | 2 | TPU 95A | none |
| `light` | 1 | clear PETG | none |
| `test_plate`, for the sound tests | 1 | any | none |

**Check:** No part has a crack between its layers when you try to bend it by hand.

> **No carbon fibre for the right shell and its outer plate.** It can block Bluetooth.

### 7. Clean the parts and try how they fit

1. Cut off the supports. Sand the outside wet, first 240, then 400. Wet, because the fibres itch and you should not breathe them in.
2. Try every pair in the table with your hands, without glue.
3. Too tight? Sand a little off the part that is easier to reach. Too loose? Print that part again 0.1 mm bigger.

| Try this | It should feel like this |
| --- | --- |
| rail in a shoulder | slides in with a firm push, no wobble |
| arm in a shoulder, with its soft ring | slides with light friction, does not rattle |
| ball of the arm between two hinge halves with pads | turns smoothly, does not fall out |
| magnet on the step of the baffle | lies flat |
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

## Part 3: Speakers and cushions

Do this part twice, once for each side. Both sides are the same.

### 10. Let the magnets find their place

*Twice*

![Step 10: Let the magnets find their place](docs/img/step_magnets.webp)

**You need:** cushion, 13 magnets 5 × 2 mm

1. Lay a cushion on the table with its magnets up.
2. Put 13 round magnets on the magnetic band, spread evenly. Each one turns to its right side by itself and holds.
3. Keep them away from the six places where the screws will go. The picture shows them.

**Check:** All 13 magnets sit flat on the band.

> Keep the magnets away from children, and from bank cards.

### 11. Glue the magnets to the baffle

*Twice*

![Step 11: Glue the magnets to the baffle](docs/img/step_baffle.webp)

**You need:** `baffle`, epoxy

1. Mix a little epoxy and put a small drop on each magnet.
2. Lower the baffle straight onto the cushion. The magnets land on the flat step inside its rim.
3. Lay a book on top and leave it until the glue is hard.
4. Pull the cushion off. The magnets stay on the baffle.

**Check:** The cushion snaps on by itself and you need a real pull to take it off.

> Too much glue sticks the cushion to the baffle. A drop as big as a grain of rice is enough.

### 12. Fix the speaker with its ring

*Twice*

![Step 12: Fix the speaker with its ring](docs/img/step_driver.webp)

**You need:** 50 mm speaker, `clamp`, 1 mm foam tape, 4 screws M3 × 8

1. Stick thin foam tape on the round seat, as one closed ring.
2. Lay the speaker on it, with its front down, towards the ear.
3. Lay the clamp ring on the speaker. Its thin part goes to the top, two cables cross there later.
4. Turn in the four screws, crosswise, just until the speaker cannot move.

**Check:** Hold it against the light: no light comes through beside the speaker.

> An air leak here takes away the bass.

### 13. Solder the small plug to the speaker

*Twice*

![Step 13: Solder the small plug to the speaker](docs/img/step_speaker_plug.webp)

**You need:** small plug with 2 pins, heat-shrink tube

1. Solder the two wires of a small plug to the speaker, one to each contact. Mark plus.
2. Keep the iron on a contact for less than two seconds, or the thin wire of the speaker comes loose.
3. Pull heat-shrink tube over the contacts.

**Check:** The multimeter shows about 32 Ω at the plug.

## Part 4: Hinges

Do this part twice. The hinge is a ball, held between two printed halves. Two screws press them together, so you decide how easily the cup tilts.

### 14. Put the soft pads into the hinge halves

*Twice*

![Step 14: Put the soft pads into the hinge halves](docs/img/step_pads.webp)

**You need:** 2 `socket`, 2 `pad`

1. Bend a soft pad and press it into the round hollow of each half.
2. Its two small ears go into the notches at the sides.

**Check:** The pads stay in when you turn the halves over.

### 15. Lay the first half into the shell

*Twice*

![Step 15: Lay the first half into the shell](docs/img/step_half_out.webp)

**You need:** shell, 1 hinge half

1. Lay the shell on its outside, so the open side looks up.
2. Take one half with the pad looking at you. Turn it a little to get it past the rim.
3. Lay it on the two steps beside the slot. The short posts on them go into the hollows of the half.

**Check:** It lies flat and cannot slide sideways.

### 16. Push the arm through the slot

*Twice*

![Step 16: Push the arm through the slot](docs/img/step_arm.webp)

**You need:** `arm`, 3 mm foam

1. Push the small foam piece over the arm, down to the ball.
2. Hold the arm so that its **long groove looks at you**.
3. From inside, push its thin end out through the slot of the shell. Keep pulling until the ball drops into the hollow.
4. Press the foam against the slot from inside. It keeps dust and air out.

**Check:** The ball lies in the pad and the groove still looks at you.

### 17. Snap the soft ring onto the arm

*Twice*

![Step 17: Snap the soft ring onto the arm](docs/img/step_ring.webp)

**You need:** `slide_ring`

1. Stretch the soft ring over the upper end of the arm.
2. Let it snap into the shallow groove just below the end.

**Check:** The ring sits in its groove all around.

> This ring stops the arm from rattling in the headband.

### 18. Close the hinge

*Twice*

![Step 18: Close the hinge](docs/img/step_half_in.webp)

**You need:** 1 hinge half with its pad, 2 screws M3 × 16, 2 washers M3, 2 rubber rings 3 × 1.5 mm

1. Turn the second half upside down and lay it on the ball.
2. Push a washer and then a rubber ring on each of the two long screws, and turn them in.
3. Tighten them in turns, a quarter turn at a time.
4. Stop when the cup stays where you tilt it, but still moves with two fingers.

**Check:** Hold the arm. The cup does not sink down by itself.

> The small gap between the halves is right. If they touch, the pads are too thin.

## Part 5: Headband

The two rails are the springs. The four wires hide in their grooves, and the soft mesh covers them.

### 19. Lay the wires into the rails

![Step 19: Lay the wires into the rails](docs/img/step_wires.webp)

**You need:** 2 `rail`, 4 wires, 70 cm

1. Cut four wires of 70 cm: red, black, white and blue.
2. Lay both rails upside down on the table, with their grooves looking at each other.
3. Press red and black to the bottom of the groove in the **back** rail, white and blue into the **front** rail.
4. Leave the same length on both sides. A few strips of tape hold the wires for now.

**Check:** The wires lie below the edge of the groove everywhere.

### 20. Click in the mesh

![Step 20: Click in the mesh](docs/img/step_mesh.webp)

**You need:** `mesh`

1. Begin in the middle. Press the edge of the mesh into the groove, on top of the wires.
2. Work towards both ends, a few centimetres on one side, then on the other.
3. Take off the tape while you go.

**Check:** Pull at the mesh with one finger. Its edge stays in the groove.

### 21. Put on the first shoulder

![Step 21: Put on the first shoulder](docs/img/step_shoulder_R.webp)

**You need:** `shoulder`

1. Lead all four wires through the two openings into the hollow of the shoulder.
2. Put the ends of both rails into their slots. The rails are bent, so **swing the shoulder on along the curve**. It does not go on straight.
3. Push until 15 mm of each rail are inside.
4. Hang the ring at the end of the mesh over the small post.

**Check:** The notch in each rail shows in the hollow, at the place where the ears of the lid go.

### 22. Put on the second shoulder

![Step 22: Put on the second shoulder](docs/img/step_shoulder_L.webp)

**You need:** `shoulder`

1. Do the same on the other side.
2. Lay the headband on the table. Both shoulders must stand straight.

**Check:** The band does not rock on the table.

### 23. Pull the wires into the sleeve

![Step 23: Pull the wires into the sleeve](docs/img/step_sleeve.webp)

**You need:** 2 × 23 cm braided sleeve, 3 mm

1. Cut a piece of braided sleeve, 23 cm long. Melt its ends a little so they do not fray.
2. Pull all four wires through it.
3. Lead it from the hollow down through the hole for the arm, until its upper end sits in the hollow.
4. Fix this end in the hollow with a drop of glue.
5. Do the same on the other side.

**Check:** Pull gently at the sleeve below. Nothing moves in the hollow.

### 24. Close the shoulders

![Step 24: Close the shoulders](docs/img/step_lid.webp)

**You need:** `cover_right`, `cover_left`, 2 countersunk screws M3 × 6

1. The lids are marked **R** and **L** for the ear they belong to.
2. Bring the lid in from the side of the head. Its two ears drop into the notches of the rails. Now the rails cannot slide out.
3. Turn in one short screw until the lid lies flush. It cuts its own thread, so stop when it is snug.

**Check:** Pull the two shoulders 3 cm further apart and let go. Nothing clicks and nothing opens.

## Part 6: Right cup

Here sit the Bluetooth board, the amplifier and the three music buttons.

### 25. Lead the button wires into the cup

![Step 25: Lead the button wires into the cup](docs/img/step_button_wires.webp)

**You need:** 3 buttons, right shell

1. Take the nuts off three buttons.
2. From outside, push the wires of each button through its hole, and then through its nut.
3. Let the buttons hang outside for now. The Bluetooth board does not fit past them once they are in.

**Check:** Three buttons hang outside, three nuts hang inside on the wires.

### 26. Solder the wires to the Bluetooth board

![Step 26: Solder the wires to the Bluetooth board](docs/img/step_bluetooth_wires.webp)

**You need:** Bluetooth board, wire, heat-shrink tube

1. Lay the board beside the cup.
2. Join one wire of each button and solder them to hole **4** of the key row, counted from the USB end.
3. Solder the other wire of the middle button to hole **5**, of the back button to hole **6**, of the front button to hole **7**.
4. Solder a red wire of 13 cm to the output leg of the 78M05, and a black one to its metal tab. The 78M05 is the flat black part between the two blue capacitors.
5. Pull heat-shrink tube over every joint.

**Check:** Connect the 5 V from the table test. The middle button starts and stops the music.

> **Do not use the round power socket** of the board. That one wants 8 to 24 V.

### 27. Put in the outer plate and the board

![Step 27: Put in the outer plate and the board](docs/img/step_face_R.webp)

**You need:** `face_right`, 4 screws M3 × 5

1. Lay the outer plate into the shell from outside, with the name the right way up.
2. Bring in the board from inside: lower edge first, then lay the upper edge down behind the hinge.
3. Fasten the board with four short screws. They go through the board into the plate, and the shell is held in between.

**Check:** The edge of the plate stands out a little, the same all around, and nothing clicks when you press on it.

### 28. Fasten the buttons and the AUX socket

![Step 28: Fasten the buttons and the AUX socket](docs/img/step_buttons.webp)

**You need:** AUX socket

1. Pull the buttons into their holes.
2. Hold each nut with flat pliers and turn the button from outside until it is tight.
3. Push the AUX socket through its hole from inside. Its nut goes on from outside.
4. Push the spare wire down beside the buttons.

**Check:** Every button clicks and springs back.

### 29. Slide in the amplifier board

![Step 29: Slide in the amplifier board](docs/img/step_amplifier.webp)

**You need:** amplifier board

1. Hold the amplifier board with its parts towards the middle of the cup.
2. Slide it into the two rails at the front wall until it stops.
3. Solder the red and the black wire of the Bluetooth board to 5 V and ground.

**Check:** It does not rattle when you shake the cup.

> Loose in its rails? A dot of hot glue at the end of a rail holds it.

### 30. Plug in the two sound cables

![Step 30: Plug in the two sound cables](docs/img/step_plugs_FG.webp)

**You need:** cable that came with the board

1. Plug **F** goes from AUX OUT of the Bluetooth board to the amplifier.
2. Plug **G** goes from the AUX socket to AUX IN.
3. Both sockets on the board look the same. Measure which one is connected to the round AUX IN jack.

**Check:** The cables lie flat along the wall, clear of the middle where the speaker goes.

## Part 7: Left cup

Here sit the battery, the charger, the power switch and the battery lights.

### 31. Put in the battery lights

![Step 31: Put in the battery lights](docs/img/step_light.webp)

**You need:** `light`, battery gauge

1. Solder a red wire of 7 cm to plus of the small board with the lights, and a black one of 3 cm to minus.
2. Press the clear part into the four slots from inside.
3. Glue the small board behind it, with its lights looking out.

**Check:** From outside you see four bars inside a little battery sign.

> Later you press the small button beside the switch: four bars are full, one bar means charge soon.

### 32. Lay the battery into its holder

![Step 32: Lay the battery into its holder](docs/img/step_battery.webp)

**You need:** `cradle`, battery

1. Stick a strip of soft double-sided tape on the floor of the holder.
2. Lay in the battery. Its wires come out through the gap at the top.

**Check:** Nothing sharp touches the battery, and it cannot slide.

> Never bend, squeeze or pierce the battery. If it is swollen, do not use it.

### 33. Put in the outer plate and the battery

![Step 33: Put in the outer plate and the battery](docs/img/step_face_L.webp)

**You need:** `face_left`, 4 screws M3 × 5

1. Lay the outer plate into the shell from outside, with the name the right way up.
2. Bring in the holder from inside: lower edge first, then lay the upper edge down behind the hinge.
3. Fasten it with four short screws.

**Check:** The edge of the plate stands out a little, the same all around, and the battery wires are free.

### 34. Fasten the switch and the battery button

![Step 34: Fasten the switch and the battery button](docs/img/step_switch.webp)

**You need:** power switch, 1 button

1. The power switch goes into the middle hole, the fourth button into the front hole.
2. Lead the wires through the hole and the nut first, then push the part in and tighten the nut from inside.

**Check:** The switch stays pressed, the button springs back.

> The switch is long. It only goes in after the battery holder.

### 35. Solder the charger and slide it into its holder

![Step 35: Solder the charger and slide it into its holder](docs/img/step_charger.webp)

**You need:** USB-C charger, `usb_tray`, plugs A and B

1. Lay the charger beside the cup and solder on all wires of the [table for the left cup](WIRING.md#left-cup): battery plug, power switch, battery button and lights, and the plug to the headband.
2. Slide the charger into its holder, under the two small lips, until it meets the stop.

**Check:** The charger cannot move in the holder, only back out the way it came.

> Do this with the battery unplugged.

### 36. Screw the charger into the cup

![Step 36: Screw the charger into the cup](docs/img/step_charger_in.webp)

**You need:** 1 screw M3 × 8

1. Bring the holder in at the middle of the cup, below the screw post.
2. Slide it to the wall until the USB socket sits in its opening.
3. Fix it with one screw.

**Check:** Plug a USB-C cable in and out ten times. Nothing moves.

## Part 8: Put it together

Now the headband and the cups meet.

### 37. Slide the arms into the headband

*Both sides*

![Step 37: Slide the arms into the headband](docs/img/step_thread.webp)

1. Lead the sleeve with the four wires through the hole in the arm, from the top to the ball. It comes out inside the cup.
2. Slide the arm into the shoulder. The long groove looks to the head.
3. Right cup under the lid with the R, left cup under the L.

**Check:** The arm slides up and down and the cable follows.

### 38. Turn in the stop screw

*Both sides*

![Step 38: Turn in the stop screw](docs/img/step_stop_screw.webp)

**You need:** 2 set screws M3 × 3

1. Pull the arm about halfway out.
2. Turn the small screw into the shoulder from the side of the head, until it touches. Then turn it back a quarter turn.
3. Its tip now runs in the groove, so the arm cannot fall out.

**Check:** Pull hard. The arm stops at the end and still slides freely.

### 39. Tie down the cable

*Both sides*

![Step 39: Tie down the cable](docs/img/step_ties.webp)

**You need:** 4 cable ties, 2.5 mm

1. Pull the arm all the way out.
2. Leave a loop of 10 cm between the ball and the hole in the screw post. It needs this length to follow the arm and the tilting cup.
3. Push the cable through the hole and put one small cable tie on each side of it, tight.

**Check:** Pull at the arm and tilt the cup. Only the loop moves, never the plug.

### 40. Crimp the plugs of the headband

**You need:** 2 plugs PH 2.0 with 4 pins

1. Strip 2 mm of each wire, crimp on the contacts and click them into the plug. The colours are in [Wiring](WIRING.md#what-plugs-into-what).
2. Measure every wire from the left plug to the right plug.
3. Plug in **B** in the left cup and **D** in the right cup.

**Check:** Each wire beeps with its own colour on the other side, and with no other.

> Do this now and not earlier. The plug does not fit through the arm.

### 41. Listen before you close it

1. Plug in the speakers and the battery.
2. Turn the volume to the lowest step, switch on, connect your phone and play something.
3. Move both arms and tilt both cups while it plays.
4. Try every button, the AUX socket and the battery lights. Then plug in the charger.

**Check:** No crackling and no dropouts, whatever you move.

> If it is silent on one side, measure the plug of that side first.

### 42. Close the cups

*Both sides*

![Step 42: Close the cups](docs/img/step_close.webp)

**You need:** 12 countersunk screws M3 × 8, felt, 1 mm foam tape

1. Stick a small piece of felt over the vent hole, from inside.
2. Stick 1 mm foam tape into the small step on the rim of the shell, as one closed ring.
3. Plug in the speaker, fold its cable to the side, and lower the baffle. In the right cup the two sound cables lie under the thin place at the top of the clamp ring.
4. If the baffle touches something, lift it and look: move the cable, or bend the tall round part of the Bluetooth board a little away from the speaker. Never press.
5. Turn in the six countersunk screws, crosswise, until the baffle is flush.

**Check:** No gap around the baffle, and no wire is pinched.

### 43. Click on the cushions

*Both sides*

![Step 43: Click on the cushions](docs/img/step_cushion_on.webp)

**You need:** 2 cushions

1. Hold the cushion near the baffle. The magnets pull it into place.
2. The deeper side goes to the back, behind the ear.

**Check:** It holds when you shake the headphones.

> To clean or change them, just pull them off.

## Part 9: Make it yours

Ten minutes now make them comfortable for years.

### 44. Set the hinges

1. Put the headphones on. Both cups should lie flat against your head by themselves.
2. Too stiff or too loose? Take off the cushion and the baffle, and turn both hinge screws a little, the same amount.

**Check:** The cups follow your head, but stay in place when you take them off.

### 45. Set the pressure

1. Wear them for ten minutes without music.
2. If they press too much, print `rail_soft`. If they slip when you bow your head, print `rail_firm`. Only the two rails change.

**Check:** You forget that you wear them.

### 46. Check that everything holds

1. Pull each cup with 2 kg.
2. Pull both arms out halfway. Open the band until the cushions are 18 cm apart, and let it close again. Do this twenty times.
3. Charge them once completely and stay with them.

**Check:** Nothing slips, clicks or gets hot.

> Never pull the cushions further apart than 20 cm, or the rails may stay bent. Do not leave them stretched over something, and not in a hot car. PET-CF gets soft at about 75 °C.

### 47. Make them sound right

1. Follow [Sound tests](TESTS.md). It takes one evening and a cheap microphone.

**Check:** You want to listen to all your music again.
