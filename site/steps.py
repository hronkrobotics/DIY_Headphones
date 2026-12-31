"""The build guide, step by step. site/build.py makes BUILD.md and docs/build.html from it, so change the text here and nowhere else.

A step: id, title, what you need, what you do, how you know it is right. pic is a picture in docs/img, most come from render/steps.py.
Text may use Markdown: **bold**, `code`, [links](WIRING.md)."""
S = lambda id, title, do, need=(), check='', pic=None, note='', table='', times='': dict(id=id, title=title, do=do, need=need, check=check, pic=pic, note=note, table=table, times=times)

INTRO = 'Take it one step at a time. Each step has a picture, the parts it needs, and a way to check that it worked. In the pictures, **orange parts are new in this step** and grey ones are already there.'
PARTS = [
 ('Get ready', 'Do this before you print anything big. Cups printed for boards that do not work together are wasted plastic.', [
  S('tools', 'Put your tools on the table', [
    '3D printer with a **hardened** 0.4 mm nozzle. Carbon fibre grinds a brass nozzle down.',
    'Soldering iron, with a fine tip for wires and a tip for M3 threaded inserts',
    'Hex keys 1.5, 2 and 2.5 mm',
    'Multimeter, calipers and a kitchen scale',
    'Wire stripper, side cutter, tweezers, flat pliers, and crimping pliers for PH 2.0 plugs',
    'For the steel: a cutting disc or a triangular file, a flat file, safety glasses and work gloves',
    'Sandpaper 240 and 400, strong tape, superglue gel and cling film',
   ], pic='tools', note='Everything else is in the [parts list](BOM.md).'),
  S('measure', 'Measure the parts you bought', [
    'Measure every part in the table with calipers.',
    'If a size is more than 0.2 mm off, change it in [cad/params.py](cad/params.py).',
    'Run the commands from the [README](README.md#files). They make new print files and check that everything still fits.',
   ], pic='bought', check='Every line of the table is ticked off.', note='The sizes come from shop drawings and photos. The same board from another shop can be a millimetre bigger.', table='''| Part | Measure | Name | Drawn as, mm |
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
| Plugs, plugged together | width, thickness, length: 4 pins, 2 pins, small 2 pins | `PLUG4 PLUG2 PLUGM` | 10.2 × 5 × 15, 6.2 × 5 × 15, 5.4 × 3.8 × 11.5 |'''),
  S('amplifier_board', 'Solder the amplifier board', [
    'Cut a piece of perfboard with 14 × 9 holes.',
    'Solder on the amplifier, the six resistors and the capacitor as in [Wiring](WIRING.md#amplifier-board).',
    'Solder on the wires of the right speaker, the headband and the Bluetooth board. The lengths are in the [table for the right cup](WIRING.md#right-cup).',
   ], need=['MAX97220 amplifier', '4 resistors 10 kΩ', '2 resistors 2 kΩ', 'capacitor 470 µF', 'perfboard'], pic='amplifier',
   check='No connection between 5 V and ground when you measure with the multimeter.', note='**The resistors protect your ears.** Never leave them out.'),
  S('table_test', 'Make it play on the table', [
    'Connect battery, charger, Bluetooth board, amplifier board and speakers as in the picture. Use clips or thin solder joints that you can open again.',
    'Go through the [ten tests](WIRING.md#test-on-the-table-in-this-order) from top to bottom. Stop at the first one that fails.',
   ], pic='wiring.svg', check='Both speakers play from your phone, and the loudest tone stays below 0.8 V.', note='Measure plus and minus of your battery plug before you connect it. Shops do not agree on them.'),
 ]),
 ('Print', 'Start with one small part and measure it. After that you know that your plastic and your settings are good.', [
  S('first_part', 'Print one arm and measure it', [
    'Dry the PET-CF: 80 °C for 8 to 12 hours. Wet filament makes weak parts.',
    'Print one `arm`. It lies on its flat side in the file, leave it like that. Then the layers run along the arm and it is strong.',
    'Measure it with calipers in three places.',
    'Hold both ends and try to bend it, as hard as you can.',
   ], need=['`arm`', 'PET-CF'], pic='step_first_part', check='It is 9.5 to 9.7 mm thick, 8.3 to 8.5 mm across its flat sides, and no layer opens.',
   note='Nozzle 270 to 290 °C, bed 80 to 100 °C with glue stick, fan low, slower than 100 mm/s. Too big or too small? Change the flow of your printer first, all other parts will thank you.'),
  S('print_all', 'Print the rest', [
    'Print all files from [cad/out/stl](cad/out/stl). They already lie the right way.',
    '0.2 mm layers, 4 walls, 40 % infill. Use 100 % for the arms.',
    'Keep every filament dry while it prints.',
   ], pic='plate', check='No part has a crack between its layers when you try to bend it by hand.', table='''| File | Qty | Plastic | Supports |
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
| `test_ring`, to try the cushion and its magnets | 1 | any | none |''',
   note='**No carbon fibre for the right shell and its outer plate.** It can block Bluetooth. Print the spare hinge halves too: they are what [breaks first in a fall](STRENGTH.md#what-a-fall-really-does).'),
  S('fits', 'Clean the parts and try how they fit', [
    'Cut off the supports. Sand the outside wet, first 240, then 400. Wet, because the fibres itch and you should not breathe them in.',
    'Try every pair in the table with your hands.',
    'Too tight? Sand a little off the part that is easier to reach. Too loose? Print that part again 0.1 mm bigger.',
   ], pic='step_fits', check='Every pair feels like the table says.', table='''| Try this | It should feel like this |
| --- | --- |
| steel strip in the slot of a shoulder | slides in by hand, hardly any wobble |
| arm in a shoulder, with its soft ring | slides with light friction, does not rattle |
| ball of the arm between two hinge halves with pads | turns smoothly, does not fall out |
| magnet in one hole of the baffle | goes in with a light push, the glue comes later |
| baffle in a shell | drops in, no gap around it |
| outer plate in a shell | drops in, its edge stands out a little |
| charger in its holder | slides in to the stop |'''),
  S('inserts_shell', 'Melt the threads into the shells', [
    'Set the soldering iron to about 250 °C.',
    'Put an insert on its hole with the narrow end down. Press gently with the iron until it is level with the plastic. Do not push hard, let the heat do the work.',
    'Press it flat with something cold and metal while it sets.',
    'Six go into the rim and two into the posts for the hinge. The left shell gets one more for the charger.',
   ], need=['`shell_right`', '`shell_left`', '17 inserts M3'], pic='step_inserts_shell', check='A screw goes into each one straight and by hand.'),
  S('inserts_baffle', 'Melt the threads into the baffles', [
    'Turn a baffle so that the coloured rim lies on the table.',
    'Melt four inserts into the posts around the round opening.',
    'Do the same with the second baffle.',
   ], need=['2 `baffle`', '8 inserts M3'], pic='step_inserts_baffle', check='The inserts do not stick out. The speaker has to lie flat on its seat.'),
 ]),
 ('Bend the springs', 'Two strips of spring steel press the cups on. They come straight from the shop. A printed tool gives them their curve, and a printed gauge tells you when it is right. Wear glasses and gloves: the strip is sharp and it jumps.', [
  S('tool', 'Build the bending tool', [
    'Hold a bearing between the walls at the bottom. Push a bolt through from the back until its head sits in the hollow, and turn on a nut in front. Do the same on the other side.',
    'Fix the third bearing in the small arch with a bolt and a nut, and slide the arch into the window from the front.',
    'Push the last nut into its slot from the back. Turn the last bolt into it from above until its tip sits in the hollow of the arch.',
    'Press the knob onto the head of this bolt.',
    'Screw the foot to a board, or clamp it to the table.',
   ], need=['`tool_body`', '`tool_yoke`', '`tool_knob`', '3 bearings 608', '4 bolts M8 × 40 with nuts'], pic='step_tool', check='All three rollers turn easily, and the knob moves the middle one up and down.'),
  S('bend', 'Roll the first strip', [
    'Cut a piece of 24 cm from the strip. Scratch it deeply with the file or the cutting disc, then break it off.',
    'Push it through between the rollers. Turn the knob until the middle roller just touches it. Look at the mark on the knob: this is zero.',
    'Turn the knob **6 full turns** further.',
    'Hold the strip with pliers and pull it all the way through, in one slow move.',
    'Lay it into the curved slot of the gauge. Not round enough? Turn 3 marks deeper and pull it through again. Nearly right? Go on with 1 mark at a time. There are 12 marks around the knob.',
   ], need=['spring steel strip 8 × 0.8 mm', '`tool_gauge`'], pic='film_bend', check='The strip drops into the slot of the gauge by itself.',
   note='Hard steel needs up to 8 turns. The first and the last 3 cm stay straight, that is why the piece is longer. Too round? Turn the strip over and pull it through once, with the roller only lightly down. Do the second strip with the same setting.'),
  S('cut', 'Cut both strips to length', [
    'Lay a strip into the gauge. The curved part has to fill the slot.',
    'Mark the two ends where the walls of the gauge end, and the two notches where the walls have a gap.',
    'Cut it at the ends, a hair too long rather than too short. It has to be 139 to 139.5 mm long, measured along the curve. A shorter one would press on the lid instead of the shoulder.',
    'File the two notches into the **same** edge, 3 mm wide and 2 mm deep.',
    'Round all corners and edges with the file.',
   ], need=['2 bent strips'], pic='step_cut', check='Both strips look the same when you lay them on each other, and nothing scratches your finger.', note='Keep the strip cool while you grind: dip it into water. If the steel turns blue, it has lost its spring there.'),
 ]),
 ('Speakers and cushions', 'Do this part twice, once for each side. Both sides are the same.', [
  S('magnets', 'Glue the magnets into the baffle', [
    'Lay a cushion on the table with its magnets up, and put cling film over it. The film keeps the glue off.',
    'Try it without glue first: hold the baffle on the cushion. The basket goes through the opening, and the 14 holes lie over the magnetic band.',
    'Set 14 magnets on the film, one where each hole will be. The cushion turns each one to its right side by itself.',
    'Put a small drop of glue into each hole of the baffle.',
    'Lower the baffle onto the magnets and press it down until it lies flat. Let the glue dry, then lift it off and pull the film away.',
   ], need=['`baffle`', 'cushion', '14 magnets 5 × 2 mm', 'glue', 'cling film'], pic='step_magnets', check='No magnet stands out of the baffle and none comes loose. The cushion snaps on by itself.', times='twice',
   note='Use superglue gel or two-part glue. Three small ribs in each hole hold the magnet while it dries. To get a magnet out again, push a paper clip through the small hole behind it. Not sure about your cushion? Print `test_ring` first, a thin slice of the baffle, and try it on. Keep magnets away from children and from bank cards.'),
  S('driver', 'Fix the speaker with its ring', [
    'Stick thin foam tape on the round seat, as one closed ring.',
    'Lay the speaker on it, with its front down, towards the ear.',
    'Lay the clamp ring on the speaker. Its thin part goes to the top, two cables cross there later.',
    'Turn in the four screws, crosswise, just until the speaker cannot move.',
   ], need=['50 mm speaker', '`clamp`', '1 mm foam tape', '4 screws M3 × 8'], pic='step_driver', check='Hold it against the light: no light comes through beside the speaker.', times='twice',
   note='An air leak here takes away the bass.'),
  S('speaker_plug', 'Solder the small plug to the speaker', [
    'Solder the two wires of a small plug to the speaker, one to each contact. Mark plus.',
    'Keep the iron on a contact for less than two seconds, or the thin wire of the speaker comes loose.',
    'Pull heat-shrink tube over the contacts.',
   ], need=['small plug with 2 pins', 'heat-shrink tube'], pic='step_speaker_plug', check='The multimeter shows about 32 Ω at the plug.', times='twice'),
 ]),
 ('Hinges', 'Do this part twice. The hinge is a ball, held between two printed halves. Two screws press them together, so you decide how easily the cup tilts.', [
  S('pads', 'Put the soft pads into the hinge halves', [
    'Bend a soft pad and press it into the round hollow of each half.',
    'Its two small ears go into the notches at the sides.',
    'One half has a **nose**. This is the outer one.',
   ], need=['`socket_nose`', '`socket`', '2 `pad`'], pic='step_pads', check='The pads stay in when you turn the halves over.', times='twice'),
  S('half_out', 'Screw the outer half into the shell', [
    'Lay the shell on its outside, so the open side looks up.',
    'Take the half **with the nose**, with its pad looking at you. Bring it in from the middle of the cup.',
    'Push it up against the top of the shell, nose first, then lay it down. The short posts of the shell go into its hollows.',
    'Turn a spacer through each of its two holes into the post below. Tighten both with the flat pliers until they sit firmly.',
   ], need=['shell', '`socket_nose` with its pad', '2 spacers M3, 6 mm'], pic='step_half_out', check='The half lies flat and does not move. From outside you do not see its nose.', times='twice', note='The arm stops against this half. So the thin wall of the shell never has to hold it.'),
  S('arm', 'Push the arm through the slot', [
    'Push the small foam piece over the arm, down to the ball.',
    'Hold the arm so that its **long groove looks at you**.',
    'From inside, push its thin end out through the slot of the shell. Keep pulling until the ball drops into the hollow.',
    'Press the foam against the slot from inside. It keeps dust and air out.',
   ], need=['`arm`', '3 mm foam'], pic='step_arm', check='The ball lies in the pad and the groove still looks at you.', times='twice'),
  S('ring', 'Snap the soft ring onto the arm', [
    'Stretch the soft ring over the upper end of the arm.',
    'Let it snap into the shallow groove just below the end.',
   ], need=['`slide_ring`'], pic='step_ring', check='The ring sits in its groove all around.', times='twice', note='Try the arm in the headband before you put the ring on: it has to slide freely and may rattle a little. If it sticks, sand the part that goes in. The ring then takes the rattle away.'),
  S('half_in', 'Close the hinge', [
    'Lay the half without a nose on the ball. Its two holes go over the spacers.',
    'Push a washer and then a rubber ring on each of the two screws, and turn them into the spacers.',
    'Tighten them in turns, a quarter turn at a time.',
    'Stop when the cup stays where you tilt it, but still moves with two fingers.',
   ], need=['`socket` with its pad', '2 screws M3 × 8', '2 washers M3', '2 rubber rings 3 × 1.5 mm'], pic='step_half_in', check='Hold the arm. The cup does not sink down by itself.', times='twice',
   note='The small gap between the halves is right. If they touch, the pads are too thin.'),
 ]),
 ('Headband', 'The steel hides in the two thick edges of the soft mesh, and the four wires lie on it.', [
  S('wires', 'Lay the wires on the steel', [
    'Cut four wires of 70 cm: red, black, white and blue.',
    'Lay red and black side by side on the **inside** of the curve of one strip, white and blue on the other strip.',
    'Leave the same length on both sides. Hold them with two short pieces of thin tape, one at each end of the steel.',
   ], need=['2 bent strips', '4 wires, 70 cm'], pic='step_wires', check='The wires lie flat and do not cross.'),
  S('mesh', 'Push the steel into the mesh', [
    'The two thick edges of the mesh are hollow. The side that lay on the printer goes to the outside.',
    'Push a strip into one edge, with its wires on it and its **notches to the middle** of the mesh. It comes out on the other side.',
    'Do the same with the second strip: red and black go to the **back**.',
    'Take the tape off again. So the steel can come out later without the wires.',
   ], need=['`mesh`'], pic='step_mesh', check='15 mm of steel look out at each of the four ends.', note='Does it stick? A drop of soapy water helps. Let it dry before you go on.'),
  S('shoulder_R', 'Put on the first shoulder', [
    'Lead all four wires through the two openings into the hollow of the shoulder.',
    'Push the two ends of the steel into their slots. They are bent, so **swing the shoulder on along the curve**.',
    'Push until the mesh and the shoulder meet.',
   ], need=['`shoulder`'], pic='step_shoulder_R', check='The seam is closed all around, and the notch of each strip shows in the hollow.'),
  S('shoulder_L', 'Put on the second shoulder', [
    'Do the same on the other side.',
    'Lay the headband on the table. Both shoulders must stand straight.',
   ], need=['`shoulder`'], pic='step_shoulder_L', check='The band does not rock on the table.'),
  S('sleeve', 'Pull the wires into the sleeve', [
    'Cut a piece of braided sleeve, 23 cm long. Melt its ends a little so they do not fray.',
    'Pull all four wires through it.',
    'Lead it from the hollow down through the hole for the arm, until its upper end sits in the hollow.',
    'Wind tape around this end until it is 5 mm thick. So it cannot slip into the arm.',
    'Do the same on the other side.',
   ], need=['2 × 23 cm braided sleeve, 3 mm'], pic='step_sleeve', check='Pull gently at the sleeve below. Nothing moves in the hollow.'),
  S('lid', 'Close the shoulders', [
    'The lids are marked **R** and **L** for the ear they belong to.',
    'Bring the lid in from the side of the head. Its two ears drop into the notches of the steel. Now the strips cannot slide out.',
    'Turn in one short screw until the lid lies flush. It cuts its own thread, so stop when it is snug.',
   ], need=['`cover_right`', '`cover_left`', '2 countersunk screws M3 × 6'], pic='step_lid', check='Pull the two shoulders 3 cm further apart and let go. Nothing clicks and nothing opens.'),
 ]),
 ('Right cup', 'Here sit the Bluetooth board, the amplifier and the three music buttons.', [
  S('button_wires', 'Lead the button wires into the cup', [
    'Take the nuts off three buttons.',
    'From outside, push the wires of each button through its hole, and then through its nut.',
    'Let the buttons hang outside for now. The Bluetooth board does not fit past them once they are in.',
   ], need=['3 buttons', 'right shell'], pic='step_button_wires', check='Three buttons hang outside, three nuts hang inside on the wires.'),
  S('bluetooth_wires', 'Solder the wires to the Bluetooth board', [
    'Lay the board beside the cup.',
    'Join one wire of each button and solder them to hole **4** of the key row, counted from the USB end.',
    'Solder the other wire of the middle button to hole **5**, of the back button to hole **6**, of the front button to hole **7**.',
    'Solder a red wire of 13 cm to the output leg of the 78M05, and a black one to its metal tab. The 78M05 is the flat black part between the two blue capacitors.',
    'Pull heat-shrink tube over every joint.',
   ], need=['Bluetooth board', 'wire', 'heat-shrink tube'], pic='step_bluetooth_wires', check='Connect the 5 V from the table test. The middle button starts and stops the music.',
   note='**Do not use the round power socket** of the board. That one wants 8 to 24 V.'),
  S('face_R', 'Put in the outer plate and the board', [
    'Lay the outer plate into the shell from outside, with the name the right way up.',
    'Bring in the board from inside: lower edge first, then lay the upper edge down behind the hinge.',
    'Fasten the board with four short screws. They go through the board into the plate, and the shell is held in between.',
   ], need=['`face_right`', '4 screws M3 × 5'], pic='step_face_R', check='The edge of the plate stands out a little, the same all around, and nothing clicks when you press on it.'),
  S('buttons', 'Fasten the buttons and the AUX socket', [
    'Pull the buttons into their holes.',
    'Hold each nut with flat pliers and turn the button from outside until it is tight.',
    'Push the AUX socket through its hole from inside. Its nut goes on from outside.',
    'Push the spare wire down beside the buttons.',
   ], need=['AUX socket'], pic='step_buttons', check='Every button clicks and springs back.'),
  S('amplifier', 'Slide in the amplifier board', [
    'Hold the amplifier board with its parts towards the middle of the cup.',
    'Slide it into the two rails at the front wall until it stops.',
    'Solder the red and the black wire of the Bluetooth board to 5 V and ground.',
   ], need=['amplifier board'], pic='step_amplifier', check='It does not rattle when you shake the cup.', note='Loose in its rails? Put a strip of tape on the edge of the board.'),
  S('plugs_FG', 'Plug in the two sound cables', [
    'Plug **F** goes from AUX OUT of the Bluetooth board to the amplifier.',
    'Plug **G** goes from the AUX socket to AUX IN.',
    'Both sockets on the board look the same. Measure which one is connected to the round AUX IN jack.',
   ], need=['cable that came with the board'], pic='step_plugs_FG', check='The cables lie flat along the wall, clear of the middle where the speaker goes.'),
 ]),
 ('Left cup', 'Here sit the battery, the charger, the power switch and the battery lights.', [
  S('light', 'Put in the battery lights', [
    'Solder a red wire of 7 cm to plus of the small board with the lights, and a black one of 3 cm to minus.',
    'Press the clear part into the four slots from inside.',
    'Press the small board into the hollow behind it, with its lights looking out. A strip of tape holds it.',
   ], need=['`light`', 'battery gauge'], pic='step_light', check='From outside you see four bars inside a little battery sign.',
   note='Later you press the small button beside the switch: four bars are full, one bar means charge soon.'),
  S('battery', 'Lay the battery into its holder', [
    'Stick a strip of soft double-sided tape on the floor of the holder.',
    'Lay in the battery. Its wires come out through the gap at the top.',
   ], need=['`cradle`', 'battery'], pic='step_battery', check='Nothing sharp touches the battery, and it cannot slide.', note='Never bend, squeeze or pierce the battery. If it is swollen, do not use it.'),
  S('face_L', 'Put in the outer plate and the battery', [
    'Lay the outer plate into the shell from outside, with the name the right way up.',
    'Bring in the holder from inside: lower edge first, then lay the upper edge down behind the hinge.',
    'Fasten it with four short screws.',
   ], need=['`face_left`', '4 screws M3 × 5'], pic='step_face_L', check='The edge of the plate stands out a little, the same all around, and the battery wires are free.'),
  S('switch', 'Fasten the switch and the battery button', [
    'The power switch goes into the middle hole, the fourth button into the front hole.',
    'Lead the wires through the hole and the nut first, then push the part in and tighten the nut from inside.',
   ], need=['power switch', '1 button'], pic='step_switch', check='The switch stays pressed, the button springs back.', note='The switch is long. It only goes in after the battery holder.'),
  S('charger', 'Solder the charger and slide it into its holder', [
    'Lay the charger beside the cup and solder on all wires of the [table for the left cup](WIRING.md#left-cup): battery plug, power switch, battery button and lights, and the plug to the headband.',
    'Slide the charger into its holder, under the two small lips, until it meets the stop.',
   ], need=['USB-C charger', '`usb_tray`', 'plugs A and B'], pic='step_charger', check='The charger cannot move in the holder, only back out the way it came.', note='Do this with the battery unplugged.'),
  S('charger_in', 'Screw the charger into the cup', [
    'Bring the holder in at the middle of the cup, below the screw post.',
    'Slide it to the wall until the USB socket sits in its opening.',
    'Fix it with one screw.',
   ], need=['1 screw M3 × 8'], pic='step_charger_in', check='Plug a USB-C cable in and out ten times. Nothing moves.'),
 ]),
 ('Put it together', 'Now the headband and the cups meet.', [
  S('thread', 'Slide the arms into the headband', [
    'Lead the sleeve with the four wires through the hole in the arm, from the top to the ball. It comes out inside the cup.',
    'Slide the arm into the shoulder. The long groove looks to the head.',
    'Right cup under the lid with the R, left cup under the L.',
   ], pic='step_thread', check='The arm slides up and down and the cable follows.', times='both sides'),
  S('stop_screw', 'Turn in the stop screw', [
    'Pull the arm about halfway out.',
    'Turn the small screw into the shoulder from the side of the head, until it touches. Then turn it back a quarter turn.',
    'Its tip now runs in the groove, so the arm cannot fall out.',
   ], need=['2 set screws M3 × 3'], pic='step_stop_screw', check='Pull hard. The arm stops at the end and still slides freely.', times='both sides'),
  S('ties', 'Tie down the cable', [
    'Pull the arm all the way out.',
    'Leave a loop of 10 cm between the ball and the hole in the screw post. It needs this length to follow the arm and the tilting cup.',
    'Push the cable through the hole and put one small cable tie on each side of it, tight.',
   ], need=['4 cable ties, 2.5 mm'], pic='step_ties', check='Pull at the arm and tilt the cup. Only the loop moves, never the plug.', times='both sides'),
  S('plug_BD', 'Crimp the plugs of the headband', [
    'Strip 2 mm of each wire, crimp on the contacts and click them into the plug. The colours are in [Wiring](WIRING.md#what-plugs-into-what).',
    'Measure every wire from the left plug to the right plug.',
    'Plug in **B** in the left cup and **D** in the right cup.',
   ], pic='step_plug_BD', need=['2 plugs PH 2.0 with 4 pins'], check='Each wire beeps with its own colour on the other side, and with no other.', note='Do this now and not earlier. The plug does not fit through the arm.'),
  S('first_sound', 'Listen before you close it', [
    'Plug in the speakers and the battery.',
    'Turn the volume to the lowest step, switch on, connect your phone and play something.',
    'Move both arms and tilt both cups while it plays.',
    'Try every button, the AUX socket and the battery lights. Then plug in the charger.',
   ], pic='step_first_sound', check='No crackling and no dropouts, whatever you move.', note='If it is silent on one side, measure the plug of that side first.'),
  S('close', 'Close the cups', [
    'Stick a small piece of felt over the vent hole, from inside.',
    'Stick 1 mm foam tape into the small step on the rim of the shell, as one closed ring.',
    'Plug in the speaker, fold its cable to the side, and lower the baffle. In the right cup the two sound cables lie under the thin place at the top of the clamp ring.', 'If the baffle touches something, lift it and look: move the cable, or bend the tall round part of the Bluetooth board a little away from the speaker. Never press.',
    'Turn in the six countersunk screws, crosswise, until the baffle is flush.',
   ], need=['12 countersunk screws M3 × 8', 'felt', '1 mm foam tape'], pic='step_close', check='No gap around the baffle, and no wire is pinched.', times='both sides'),
  S('cushion_on', 'Click on the cushions', [
    'Hold the cushion near the baffle. The magnets pull it into place.',
    'The deeper side goes to the back, behind the ear.',
   ], need=['2 cushions'], pic='step_cushion_on', check='It holds when you shake the headphones.', times='both sides', note='To clean or change them, just pull them off.'),
 ]),
 ('Make it yours', 'Ten minutes now make them comfortable for years.', [
  S('tilt', 'Set the hinges', [
    'Put the headphones on. Both cups should lie flat against your head by themselves.',
    'Too stiff or too loose? Take off the cushion and the baffle, and turn both hinge screws a little, the same amount.',
   ], pic='film_hinge', check='The cups follow your head, but stay in place when you take them off.'),
  S('pressure', 'Set the pressure', [
    'Wear them for ten minutes without music.',
    'If they press too much, the strips need a slightly wider curve. If they slip when you bow your head, they need a tighter one.',
    'Open both lids, slide one shoulder off and pull the steel out. The wires stay in the mesh. Roll both strips again and put everything back. One mark on the knob changes the pressure by about a tenth.',
   ], pic='film_wear', check='You forget that you wear them.', note='Both strips need the same curve. Lay them on each other to compare.'),
  S('pull', 'Check that everything holds', [
    'Pull each cup with 2 kg.',
    'Pull both arms out halfway. Open the band until the cushions are 18 cm apart, and let it close again. Do this twenty times.',
    'Charge them once completely and stay with them.',
   ], pic='film_test_arm_pull', check='Nothing slips, clicks or gets hot.', note='Never pull the cushions further apart than 19 cm, or the steel may stay open a little. Do not leave them in a hot car. PET-CF gets soft at about 75 °C.'),
  S('sound', 'Make them sound right', [
    'Follow [Sound tests](TESTS.md). It takes one evening and a cheap microphone.',
   ], pic='bass.png', check='You want to listen to all your music again.'),
 ])]
