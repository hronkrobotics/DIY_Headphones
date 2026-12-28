"""Do any two parts sit in the same place?   python cad/check.py          parts and cables
    python cad/check.py parts     only the parts, does not need the cables of wires.py      python cad/check.py cables     only the cables
    python cad/check.py parts mesh cover     only pairs with one of these parts"""
import sys, time, itertools
from concurrent.futures import ProcessPoolExecutor
from parts import *
# touching on purpose: threads, press fits, things that are glued or slide in each other
SKIP = [('foam', 'frame'), ('foam', 'magnets'), ('foam', 'basket'), ('frame', 'magnets'), ('frame', 'basket'), ('driver_screws', 'baffle'), ('screws', 'shell'), ('screws', 'face'), ('slide_ring', 'shoulder'), ('lid_screw', 'shoulder'), ('foam', 'baffle'), ('slot_seal', 'arm'), ('set_screw', 'shoulder'), ('slot_seal', 'shell'), ('inserts', 'shell'), ('inserts', 'baffle'), ('inserts', 'screws'), ('inserts', 'driver_screws'), ('tray_screw', 'inserts'), ('tie', 'tie')]
PRESS = {('holders', 'baffle'): 4.}                                          # mm3: the three small ribs in each pocket hold the magnet and give way for it
def whole(p): return Compound(children=[s for v in p.values() for s in v.solids()])
SOL, T = {}, {}
def load():
    P = build(True, False)
    for n, p, loc, c in layout():
        if not p.startswith('cable_'): SOL[n] = [(s, s.bounding_box()) for s in (loc*q for q in whole(P[p]).solids())]
def apart(a, b): return any(getattr(a.max, q) <= getattr(b.min, q)+.01 or getattr(b.max, q) <= getattr(a.min, q)+.01 for q in 'XYZ')
def job(j):
    a, b, i, k = j; (sa, ba), vol, at = SOL[a][i], 0, None; t0 = time.time()
    for sb, bb in SOL[b][k::4]:
        if apart(ba, bb): continue
        r = sa & sb
        if r:
            v = sum(s.volume for s in (r.solids() if hasattr(r, 'solids') else r))
            if v > .02: at = [round(q, 1) for q in (r if hasattr(r, 'bounding_box') else r[0]).bounding_box().center()]
            vol += v
    return a, b, vol, at, time.time()-t0
def cables():
    "wires.py checks the gaps along the planned way of every wire. This makes sure that the solids really follow it"
    P, worst = build(True), (0, '')
    for q in WIRES:
        for m, s in P['cable_'+q['id']].items():
            V = np.array([[v.X, v.Y, v.Z] for v in s.tessellate(.02, .25)[0]]); w = [(cKDTree(spline(w[2], 3000)).query(V)[0], w[1]) for w in q['wires'] if w[0] == m]; worst = max(worst, (float((np.min([a for a, _ in w], 0)-w[0][1]/2).max()), q['id']+' '+m))
    print(f'cables leave their planned way by {worst[0]:.2f} mm at most ({worst[1]})'); return worst[0] > .06
def main():
    t = time.time(); build(True, 'parts' not in sys.argv); off = 'parts' not in sys.argv and cables()
    if 'cables' in sys.argv: return off
    load(); near, jobs = 0, []; names = [q for q in sys.argv[1:] if q not in ('parts', '-t')]
    for a, b in itertools.combinations(SOL, 2):
        if a.startswith('cable_') or b.startswith('cable_'): continue                                      # wires.py checks these, see cables()
        if names and not any(q.startswith(n) for q in (a, b) for n in names): continue
        x, y = a.rsplit('_', 1)[0], b.rsplit('_', 1)[0]
        if a[-2:] == b[-2:] == '_L' and x in same and y in same: continue                                  # both cups hold the same parts here
        if any({x, y} == set(s) for s in SKIP): continue
        if len(SOL[a]) > len(SOL[b]): a, b = b, a
        hit = [(a, b, i, k) for i in range(len(SOL[a])) for k in range(min(4, len(SOL[b]))) if any(not apart(SOL[a][i][1], q[1]) for q in SOL[b][k::4])]; near += bool(hit); jobs += hit
    heavy = ('shell', 'mesh', 'shoulder', 'baffle', 'bluetooth'); jobs.sort(key=lambda j: -sum(j[0].startswith(h)+j[1].startswith(h) for h in heavy)); tot = {}
    with ProcessPoolExecutor(int(os.environ.get('JOBS', 10)), initializer=load) as ex:
        for a, b, v, w, dt in ex.map(job, jobs): q = tot.setdefault((a, b), [0, None]); q[0] += v; q[1] = w or q[1]; T[a, b] = T.get((a, b), 0)+dt
    bad = sorted([(a, b, *q) for (a, b), q in tot.items() if q[0] > .3+sum(v for s, v in PRESS.items() if {a.rsplit('_', 1)[0], b.rsplit('_', 1)[0]} == set(s))], key=lambda r: -r[2]); print(near, 'close pairs checked,', len(bad), 'clashes,', round(time.time()-t), 's')
    for a, b, v, w in bad: print(f'  {a} / {b}: {v:.1f} mm3 at {w}')
    if '-t' in sys.argv: print('slowest', [(k, round(v, 1)) for k, v in sorted(T.items(), key=lambda q: -q[1])[:12]], 'sum', round(sum(T.values())))
    return bad or off
same = {'foam', 'frame', 'magnets', 'basket', 'holders', 'baffle', 'driver', 'clamp', 'driver_screws', 'oring', 'socket_out', 'socket_in', 'pad_out', 'pad_in', 'arm', 'slide_ring', 'slot_seal'}
if __name__ == '__main__': sys.exit(bool(main()))
