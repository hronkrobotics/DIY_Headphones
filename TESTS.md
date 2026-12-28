# Sound

The goal: left and right alike, clean bass, no harsh peak. Then an equaliser does the rest. Change **one thing at a time** and measure it five times, taking the headphones off and on again each time. A difference smaller than the spread of those five is not real.

## What you need

- A USB measurement microphone, for example miniDSP UMIK-1, and the free program [REW](https://www.roomeqwizard.com/).
- The printed `test_plate`. It stands in for the side of a head: headphone on one side, microphone in the other. Good for bass and for comparing, **not** for judging treble.
- For the final equaliser, an ear simulator with a rubber ear. Without one, tune by ear against headphones you know.

Do tests 1 to 6 with the drivers wired to a normal headphone jack. Then a problem in the electronics cannot confuse you.

## The tests

| # | Question | Change | Good if |
| --- | --- | --- | --- |
| 1 | Are the two drivers alike? | swap them in the same baffle | within 2 dB from 100 Hz to 5 kHz. If not, buy better drivers first. |
| 2 | Is the cup airtight? | tape over the hinge slot, buttons and seams | the tape changes nothing |
| 3 | Does the cushion seal? | normal, then with glasses | glasses cost less than 6 dB of bass |
| 4 | Felt on the vent hole? | one layer, two layers, closed with tape | most even bass, no hump at 100 to 300 Hz |
| 5 | Wool in the cup? | 0, 1, 2 g of polyester fill | smoothest from 200 Hz to 2 kHz |
| 6 | Harsh treble? | 0, 1, 2 felt rings in front of the driver edge | the peak between 3 and 9 kHz gets lower, voices stay clear |
| 7 | Distortion | 85 dB, then 95 dB | below 1 % above 100 Hz, below 3 % at 50 Hz |
| 8 | Do the electronics add anything? | headphone jack, then the full chain | same curve within 0.5 dB, no hiss in a quiet room |
| 9 | Better than the headphones you have now? | same songs, same loudness within 0.5 dB, a friend switches | you pick yours in at least 12 of 16 blind tries |

Write the results in [acoustics/log.csv](acoustics/log.csv).

## What to expect

![Calculated bass with a good seal, a leak, an open vent and a smaller cup](docs/img/bass.png)

A leaking cushion costs far more bass than anything else, so fix the seal first. An open vent gives more bass but a hole near 180 Hz. Felt closes that hole.

## The equaliser

Export the average of your measurements from REW as text, then:

```
python acoustics/fit_eq.py right_ear.txt
```

It writes nine filters. Put them into Equalizer APO on Windows or any parametric equaliser on your phone. The seller says the Bluetooth board has its own equaliser that you set over USB-C from a PC. If that works, use it: then the sound is right with every phone.
