# ROOK

Bluetooth headphones you 3D print and build at home: 50 mm speakers, soft cushions that click on, USB-C charging, AUX, and nothing glued shut.

![The headphones](docs/img/readme.webp)

> **Designed and tested on the computer, not built yet.** Fit, strength, weight and loudness are calculated. Some bought parts are drawn from shop photos, so [measure yours](BUILD.md#2-measure-the-parts-you-bought) before you print.

**[See it in 3D](https://rook.hronk.ca)** · **[Build it](BUILD.md)** · [Parts and price](BOM.md) · [Wiring](WIRING.md) · [Sound](TESTS.md) · [Strength](STRENGTH.md) · [Fits and drawings](TOLERANCES.md)

## What you need

About **C$290** if you start with nothing, a lot less if you order from China. A 3D printer, a soldering iron, a small crimping tool, hex keys and a multimeter. No metal work.

## How it works

![Cut through the right cup](docs/img/cutaway_labels.webp)

- **The band is the spring.** Two printed rails press the cups on gently. If it is too tight or too loose for you, print the softer or the firmer rails.
- **The hinge is a ball.** The arm ends in a ball that sits between two printed halves, like a phone holder in a car. Two screws set how easily the cup tilts.
- **The cushion clicks on.** These common oval cushions have magnets on their back, and small round magnets in the cup catch them.
- **The whole cup is the air space behind the speaker.** That gives more bass than a small box inside the cup.
- **Both sides weigh nearly the same.** The boards sit in the right cup, the battery beside its charger in the left one. Four thin wires in the headband join them.
- **Everything opens with a hex key.** The screws hide under the cushions. Battery, speakers and headband have [plugs](WIRING.md#what-plugs-into-what).

![The cable from the battery in the left cup to the right cup](docs/img/cables.webp)

## Files

| Folder | What is in it |
| --- | --- |
| [cad/out/stl](cad/out/stl) | files to print, already turned the right way |
| [cad/out/step](cad/out/step) | the same parts for any CAD program, and the whole assembly as a zip file |
| [cad](cad) | the CAD source. Every size is in [params.py](cad/params.py) |
| [fea](fea) | the strength tests: stretching, dropping, twisting |
| [docs/drawings](docs/drawings) | drawings with tolerances of the parts that fit together |
| [electrical](electrical), [acoustics](acoustics) | loudness, battery life, bass model, equaliser tool |
| [render](render), [site](site), [docs](docs) | pictures and website |

```
pip install -r requirements.txt
python cad/parts.py             # build all parts after a change
python cad/wires.py             # find a way for every wire, measure the gaps
python cad/check.py             # does anything overlap, are the cables where they were planned?
python cad/motion.py            # does the hinge or the slide hit anything?
python cad/air.py               # where do two parts nearly touch? Runs with the Python of fea/
python render/steps.py --check  # can every part reach its place?
python cad/tolerances.py        # do the parts still fit when every size is a little off?
python cad/report.py --export   # weights, STL and STEP files
python cad/fit.py               # head sizes and clamp force
```

MIT license. The 3D view uses [three.js](https://threejs.org), also MIT.
