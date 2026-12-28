# Strength experiments

Finite element tests of the real printed parts. Each part knows which way its layers lie, because a print is much weaker across its layers than along them.

```
uv venv .venv-fea --python 3.12
uv pip install --python .venv-fea -r fea/requirements.txt
.venv/Scripts/python fea/export.py          every part as a closed surface in its place (CAD Python)
.venv-fea/Scripts/python fea/bench.py       checks the toolbox against cases with a known answer, writes results/bench.json
.venv-fea/Scripts/python fea/band.py        stretching and twisting the headband
.venv-fea/Scripts/python fea/arm.py         pushing, pulling and tilting a cup
.venv-fea/Scripts/python fea/cup.py         everyday loads on a cup: thumb, buttons, plug, full bag
.venv-fea/Scripts/python fea/drop.py        dropping one cup on the floor
.venv-fea/Scripts/python fea/arm.py knock   how much the end of the hinge's swing takes in one knock. landing.py needs it
.venv/Scripts/python fea/landing.py         dropping the whole headset (beams and two heavy cups, one minute)
.venv/Scripts/python fea/landing.py high    the same from many heights: from where on does something break?
.venv-fea/Scripts/python fea/film.py        the films of all tests that are newer than their film
.venv-fea/Scripts/python fea/mesh.py band   the tests of band.py once more with larger elements, writes results/mesh.json (also hinge arm cup drop)
.venv/Scripts/python fea/page.py            writes STRENGTH.md from the results
```

The first line of every script says which tests it knows. A drop takes about 13 minutes and up to 12 GB of memory, every other test a few minutes and less memory. A test waits until 5 GB are free, `ROOM=3` lets it start with 3 GB, `PIECES=file.npz` takes other parts than the exported ones. `MESH=1.42` makes all elements 1.42 times as long and leaves the results in `cad/out/fea/mesh_1.42`. `MESH=1,.6,.6,.7` has one factor for each body of a test. `fea/mesh.py fine` uses that for the hinge, which is small and changes most.

Every result notes which state of the parts it was made with. After a change to a part, `page.py` and `site/check.py` name the tests that have to run again.

## The toolbox, `solid.py`

```python
from solid import *
m = Model([['shell_L', 'face_L'], ['arm_L']],                      # pieces in one list stick together, separate lists can slide on each other
          dict(push=lambda c, n, who: (who == 'face_L') & (n[:, 0] < -.9)),   # surfaces by name. c: centres, n: outward normals, who: name of the piece
          edge=3, eps=.08)                                         # size of the elements, how exactly they follow the surface, mm
r = m.press({'wall': 'xyz'}, {'push': (50, 0, 0)})                 # slow load in N. move={'push': (1, None, None)} moves a surface by mm instead
r = m.drop((0, 0, -1), 1200, add={'push': 36})                     # falls 1200 mm in this direction, 36 g ride on the surface
print(r); r.parts['shell_L']['use']; r.force; r.picture('a.png', view=(1, .6, .4), scale=5); r.save('key', 'Title', 'What it shows')
```

World: x to the right ear, y to the front, z up. Units: mm, N, MPa, grams. `cut`, `shift`, `rod` and `box` make halves, moved pieces, screws and stamps.

**What the result means.** "Uses 60 % of its strength": 100 % is where the plastic starts to bend for good (slow loads) or cracks from one single knock (drops). Data come from the filament makers' sheets for printed bars. PET-CF has two stiffnesses there, one from pulling (4730 MPa) and one from bending (5320 MPa). The tests use the one from bending, because every arm, hinge and shell here is bent. The strength between layers in shear is an estimate, 0.7 times the strength across the layers. The peak is the value that 0.5 mm³ of plastic goes beyond, so a single sharp corner does not decide.

## Good to know

- With contact, move a surface instead of loading it. The force is in `r.force`.
- Leave end faces out of the contact surfaces, and use `eps=.03` where a gap of 0.1 to 0.2 mm matters.
- Loose parts need a weak bond in the contact: `contact=[('a', 'b', .02)]`. `500` means wedged in.
- Glued lists have no gaps and no screws. A peak exactly on the edge where two parts are glued is often not real: look at the picture.
- Always repeat the worst case with a finer mesh (`edge` × 0.7). If the peak changes by more than 15 %, the first mesh was too coarse.
- Where two surfaces nearly touch, the mesh can lose a patch of a part, and the result means nothing. `tets()` looks for such holes after every mesh, tries again with finer settings, and stops when a patch is still missing. Let pieces overlap by 0.4 mm or more, or keep them that far apart.
- Every test uses 8 threads. Run one drop at a time.
- Dropping a stiffer part is not always better: it stops harder. Try it before you make a wall thicker.
