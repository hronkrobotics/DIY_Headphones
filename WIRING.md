# Wiring

![Wiring diagram](docs/img/wiring.svg)

The battery, its charger and the power switch sit together in the left cup. Only **four thin wires** go through the headband to the right cup: 5 V, ground, and the sound for the left speaker. Every wire and plug is drawn at its real size in the CAD, and there is room for all of them.

No datasheet exists for the Bluetooth board and the charger, only shop pages. So check every pin with a multimeter before you solder.

## What plugs into what

| Plug | Joins | Type |
| :---: | --- | --- |
| **A** | battery and charger | PH 2.0 mm, 2 pins |
| **B** | left cup and headband | PH 2.0 mm, 4 pins |
| **C** | left speaker | 1.25 mm, 2 pins |
| **D** | right cup and headband | PH 2.0 mm, 4 pins |
| **E** | right speaker | 1.25 mm, 2 pins |
| **F** | sound from the Bluetooth board to the amplifier | XH 2.54 mm, 3 pins, the cable comes with the board |
| **G** | AUX socket and Bluetooth board | XH 2.54 mm, 3 pins, already on the AUX socket |

So the battery, both speakers and the headband come off without a soldering iron.

## Left cup

![Left cup with all cables](docs/img/wiring_left.webp)

| From | To | Colour | Cut to |
| --- | --- | --- | ---: |
| Battery, plug **A** | charger B+ and B− | red, black | 6 cm |
| Charger 5 V output + | power switch, contact 1 | red | 3 cm |
| Power switch, contact 2 | plug **B**, 5 V | red | 3 cm |
| Charger output − | plug **B**, ground | black | 3 cm |
| Power switch, contact 2 | + of its light | red | 2 cm |
| Charger output − | − of its light | black | 4 cm |
| Charger B+ | battery button | red | 5 cm |
| Battery button | + of the battery lights | red | 7 cm |
| − of the battery lights | charger B− | black | 3 cm |
| Plug **B**, left + and left − | plug **C**, left speaker | white, blue | 8 cm |

- The switch sits behind the charger, because it is rated for only 0.3 A and charging needs up to 1 A.
- The battery lights get current only while you press the button, so they never empty the battery.
- Check the voltage of the switch light first: some are made for 5 V, some for 12 V.

## Right cup

![Right cup with all cables](docs/img/wiring_right.webp)

| From | To | Colour | Cut to |
| --- | --- | --- | ---: |
| Plug **D**, 5 V and ground | amplifier board, 5 V and ground | red, black | 7 cm |
| Plug **D**, left + and left − | amplifier board, left + and left − | white, blue | 7 cm |
| Amplifier board, 5 V and ground | Bluetooth board, output leg and metal tab of the 78M05 | red, black | 13 cm |
| Amplifier board, right + and right − | plug **E**, right speaker | yellow, green | 6 cm |
| Bluetooth board AUX OUT, plug **F** | amplifier board, sound in | | 6 cm |
| AUX socket | Bluetooth board AUX IN, plug **G** | | 9 cm |
| All three buttons, one wire each, joined | key row, hole 4 from the USB end | black | 5 cm |
| Middle button | hole 5: play and pause | red | 5 cm |
| Back button | hole 6: previous, hold for quieter | red | 5 cm |
| Front button | hole 7: next, hold for louder | red | 5 cm |

- **Do not use the round power socket** of the Bluetooth board, that one wants 8 to 24 V. The 78M05 is the flat black regulator between the two blue capacitors.
- The sockets for **F** and **G** look the same. Find out with a multimeter which one is connected to the AUX IN jack. Both cables reach either socket.
- Give each speaker its own two wires. Never join the minus wires of the two speakers.

## Amplifier board

![Amplifier board with its connections](docs/img/amplifier.webp)

A piece of perfboard with 14 × 9 holes carries the amplifier, six resistors and a capacitor. It slides into two rails at the front of the right cup.

| Point | Connect it with |
| --- | --- |
| 5 V | amplifier VCC, + of the 470 µF capacitor, wire to the Bluetooth board |
| Ground | amplifier GND and CTRL, − of the capacitor, wire to the Bluetooth board |
| Sound left | 10 kΩ, then amplifier L+ |
| Sound right | 10 kΩ, then amplifier R+ |
| Sound ground | 10 kΩ, then amplifier L−. Another 10 kΩ, then amplifier R− |
| Between L+ and L− | 2 kΩ |
| Between R+ and R− | 2 kΩ |
| Amplifier L and G | left + and left − |
| Amplifier R and G | right + and right − |

**The resistors protect your ears.** The Bluetooth board is far too loud for headphones. Without them these speakers could reach about 127 dB, which damages hearing at once. With them the loudest possible level is about 112 dB. If your speakers are not 106 dB, calculate again with `python electrical/levels.py`.

Do not connect the sound ground with the power ground on this board. The amplifier then cancels the noise between the boards.

## The cable through the headband

![The headphones with see-through plastic, the cable runs from cup to cup](docs/img/cables.webp)

- **In the headband** the wires lie on the steel strips inside the two edges of the soft mesh: red and black in the back edge, white and blue in the front edge.
- **In each shoulder** all four come together in a thin braided sleeve and go down through the printed arm.
- **In each cup** a loop of 10 cm gives the cable room when you pull the headband longer. Two small cable ties after the loop take every pull, so nothing ever pulls on the plug.

[Build, step 21](BUILD.md#21-lay-the-wires-on-the-steel) shows how to lay them in.

## Test on the table, in this order

Stop at the first failure.

| # | Do this | Good if |
| --- | --- | --- |
| 1 | Battery on the charger, nothing else | 4.9 to 5.2 V at the output, and less than 0.2 mA from the battery |
| 2 | 270 Ω at the output for 5 minutes | The 5 V stay on. Some chargers switch off when little current flows. If yours does, use another one. |
| 3 | 50 Ω, 5 W at the output for 10 minutes | nothing gets hotter than 50 °C |
| 4 | Charge the battery | at most 1 A, stops at 4.2 V |
| 5 | Add the Bluetooth board, connect a phone | it plays. Note the current. |
| 6 | Add the amplifier board, with 33 Ω resistors instead of speakers | less than 10 mV DC at each output |
| 7 | Loudest 1 kHz tone | about 0.4 V AC, never above 0.8 V |
| 8 | Add the speakers, **not on your head** | both play, no hiss, no loud pop |
| 9 | Play while charging | no whine. If there is, do not listen while charging. |
| 10 | Play until the battery is empty | note the hours. 10 hours need about 120 mA. |

## Safety

Use only a battery with protection. Shops do not agree on plus and minus in these plugs, so **measure the plug of your battery before you connect it**. Charge it the first time on a surface that cannot burn, and stay with it. Never charge the headphones while you wear them. Start every listening test at the lowest volume.
