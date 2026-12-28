"""Does anything hit when the cup swings on its hinge and the arm slides?   python cad/motion.py"""
import sys, time
from concurrent.futures import ProcessPoolExecutor
from parts import *
from fit import REST, REACH
LEANS, ARCS = (HINGE[0], 9., 20., HINGE[1]), (REACH[0], REST_E, REACH[1])
def solids(p): return [s for v in p.values() for s in v.solids()]
P = {}
def slid(e):
    "moves the right arm in its shoulder from where it is drawn to another length e of the arc"
    c = Pos(REST.centre[0], 0, REST.centre[1]); return c*Rot(0, math.degrees((e-REST.e)/ARC_R), 0)*c.inverse()
def load(): P.update({n: solids(p) for n, p in build(True, False).items()})
def hit(A, B):
    v = 0
    for a in A:
        x = a.bounding_box()
        for b in B:
            y = b.bounding_box()
            if any(getattr(x.max, q) <= getattr(y.min, q)+.01 or getattr(y.max, q) <= getattr(x.min, q)+.01 for q in 'XYZ'): continue
            r = a & b; v += sum(s.volume for s in (r.solids() if hasattr(r, 'solids') else r)) if r else 0
    return v
def job(j):
    kind, u, w, side_ = j; hinge = Pos(0, PIN_Y, PIN_Z); lean = hinge * Rot(-u, 0, 0); out = []
    if kind == 'swing':                                                      # the arm inside the cup
        other = ['shell', 'baffle', 'driver', 'clamp', 'socket_out', 'socket_in', 'pad_out', 'pad_in', 'screws', 'face']+{'R': ['bluetooth', 'audio_board', 'xh_A', 'xh_B', 'aux'], 'L': ['battery', 'cradle', 'charger', 'usb_tray', 'gauge', 'switch']}[side_]
        place = {n: (p, loc) for n, p, loc, c in layout() if c == side_}; back = CUP[side_].inverse()
        for m in ('arm',):
            X = [lean*s for s in P[m]]
            for o in other:
                p, loc = place[f'{o}_{side_}']; out.append((hit(X, [back*loc*s for s in P[p]]), m, o))
    if kind == 'low':                                                        # shoulder against the cup: arm pushed in, cup swung
        to = lean * (slid(w) * CUP['R'] * hinge * Rot(-LEAN, 0, 0)).inverse()
        for m in ('shoulder', 'cover_right', 'set_screw'):
            X = [to*s for s in P[m]]
            for o in ('shell_right', 'foam', 'baffle'): out.append((hit(X, P[o]), m, o))
    if kind == 'slide':                                                      # arm inside the shoulder
        X = [slid(w)*CUP['R']*hinge*Rot(-LEAN, 0, 0)*s for s in P['arm']]
        for o in ('shoulder', 'cover_right', 'set_screw', 'steel', 'mesh'): out.append((hit(X, P[o]), 'arm', o))
    return j, [q for q in out if q[0] > .3]
if __name__ == '__main__':
    t = time.time(); build(True, False); jobs = [('swing', a, 0, c) for a in LEANS for c in 'RL']+[('low', a, ARCS[0], 'R') for a in LEANS]+[('slide', 0, w, 'R') for w in ARCS]; bad = 0
    with ProcessPoolExecutor(int(os.environ.get('JOBS', 6)), initializer=load) as ex:
        for j, r in ex.map(job, jobs):
            for v, m, o in r: bad += 1; print(f'  {j[0]} {j[3]} lean {j[1]:.0f} arc {j[2]:.0f}: {m} hits {o}, {v:.1f} mm3')
    print(len(jobs), 'positions,', bad, 'hits,', round(time.time()-t), 's'); sys.exit(bool(bad))
