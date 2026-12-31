"""The arm and its hinge.   python fea/arm.py [name ...] [fine]      names: sideways pull stop clamp
  sideways  arm fully out, a cup pushed outwards, inwards and to the front (the arm slides in the shoulder with air round it: contact)
  pull      arm fully out, pulled down along itself against the stop screw
  stop      a cup turned past the end of its way, both ends
  knock     the same with a hard knock: how stiff the stop is and what it takes, for fea/landing.py
  clamp     the two screws of the hinge pressing its halves on the ball
"fine" repeats on a mesh of 0.7 times the size and saves nothing."""
import sys; from band import *
import trimesh
OUT_MAX = GEO['OUT'][1]-GEO['SHOW']                                      # from the arm as drawn to its longest position
turn = lambda c: np.arctan2(c[:, 0]-CENTRE[0], c[:, 2]-CENTRE[2]); off = lambda c: np.hypot(radius(c)-RHO, c[:, 1]); up = lambda c: (turn(at(0)[None])-turn(c))*RHO; cross = lambda c, n: abs(n[:, 0]*np.cos(turn(c))-n[:, 2]*np.sin(turn(c)))        # distance from the curved axis of the arm, way along it above the mouth of the shoulder, how far a face looks along it
def out(p, by):
    "the piece moved along the arc"
    V, F, z = pieces()[p]; return slide(V, by), F, slide(CENTRE+z[None], by)[0]-CENTRE, p
C = cup('R'); R, T = C[:, :3], C[:, 3]; to = lambda *p: R@np.array(p, float)+T; loc = lambda c: (c-T)@R            # cup frame (x front, y up, z away from the head)
BALL = np.array([0, 43., 16]); K = 1.; RB = 6.7                                    # middle of the hinge ball; mesh factor
def E_(*e): return tuple(q*K for q in e)
def scale(r, f):
    r.use = r.use*f; r.u = r.u*f; r.peak *= f
    for p in r.parts.values(): p['use'] = round(p['use']*f, 3); p['moves'] = round(p['moves']*f, 2); p['MPa'] = {k: round(v*f, 1) for k, v in p['MPa'].items()}
    return r
def run(m, size, **k):
    "press and keep every step with its load: size(result) -> N or N m"
    got = []; m.press(watch=lambda r, s: got.append((size(r), r)), **k); print('  steps: load', [round(float(f), 1) for f, r in got], 'peak %', [round(100*r.peak) for f, r in got]); return got
def close(got, want):
    "the step closest to the wanted load, scaled to it"
    f, r = min(got, key=lambda q: abs(q[0]-want)); r = scale(r, want/f); r.force0 = f; return r
def say(title, r):
    print(title)
    for n, p in r.parts.items():
        if p['use'] > .08: print(f"   {n:12s} {100*p['use']:4.0f} %  cup {loc(np.array(p['at'])).round(1).tolist()}  MPa {list(p['MPa'].values())}")
    sys.stdout.flush()
def longest(edge=(4, 2.5), extra=(), more={}, d=None):
    "the shoulder is held where the steel sits in it"
    d = OUT_MAX if d is None else d; ball = slide(BALL0[None], d)[0]
    return Model([['shoulder_R', 'cover_R', 'lid_screw_R', *extra], [out('arm_R', d)]], dict(held=grip()['slot'], **more, slide=lambda c, n, w: of(w, 'arm_R') & (up(c) > -1) & (off(c) > 2.6) & (cross(c, n) < .5),
      bore=lambda c, n, w: of(w, 'shoulder_R') & (off(c) < 5.2) & (up(c) < OPEN) & (up(c) > -1) & (cross(c, n) < .5), ball=lambda c, n, w: of(w, 'arm_R') & (np.linalg.norm(c-ball, axis=1) < 7.4) & (off(c) > 3)), edge=E_(*edge), eps=.04)
def sideways():
    m = longest(); done = {}
    for name, d in (('outwards', (3, None, None)), ('inwards', (-3, None, None)), ('front', (None, 3, None))):
        got = run(m, lambda r: np.linalg.norm(r.force['ball']), fix={'held': 'xyz'}, move={'ball': d}, contact=[('slide', 'bore', .02)], steps=[.2, .4, .6, .8, 1])
        f, r = got[-1]; full = f/r.peak; r = close(got, 25); done[name] = (r, full); say(f'{name}: at 25 N (from step {r.force0:.0f} N); 100 % at about {full:.0f} N', r)
    if K == 1:
        for key, names, title in (('arm_out', ('outwards', 'inwards'), 'Cup pushed sideways'), ('arm_front', ('front',), 'Cup pushed to the front')):
            r, full = max((done[n] for n in names), key=lambda q: q[0].peak)
            r.save(key, title, f'With the arm pulled all the way out, the cup was pushed with 25 N, about the weight of 2.5 kg. The most loaded spot used {100*r.peak:.0f} % of its strength; it would take about {full:.0f} N to damage it.', view=(.3, 1, .25))
def pull(N=80):
    ax = outside(5.5); screw = pieces()['set_screw_R'][0]; tip = at(5.5)+ax*((screw-at(5.5))@ax).max(); d = OUT_MAX+.13; down = np.array([np.cos(turn(BALL0[None])[0]+d/RHO), 0, -np.sin(turn(BALL0[None])[0]+d/RHO)])
    side = lambda c: np.linalg.norm((c-tip)-np.outer((c-tip)@ax, ax), axis=1)                                           # distance from the axis of the stop screw
    m = longest((3, 2), ['set_screw_R'], dict(tip=lambda c, n, w: of(w, 'set_screw_R') & ((c-tip)@ax > -.9), end=lambda c, n, w: of(w, 'arm_R') & (side(c) < 2.4) & ((c-tip)@ax > -1.2) & ((c-tip)@ax < .6)), d)
    got = run(m, lambda r: abs(np.dot(r.force['ball'], down)), fix={'held': 'xyz'}, move={'ball': (down[0]*.4, None, down[2]*.4)}, contact=[('tip', 'end', 0), ('slide', 'bore', .02)], steps=[.25, .5, .75, 1], noise=.005, quiet='loud' not in sys.argv)          # noise: at the first touch the forces are almost zero and the contact flickers
    f, r = got[-1]; r = close(got, N); say(f'pull {N} N (from step {r.force0:.0f} N); 100 % at about {N/r.peak:.0f} N', r)
    if K == 1: r.save('arm_pull', 'Cup pulled down', f'With the arm fully out, the cup was pulled down with {N} N, about the weight of {N/9.81:.0f} kg, against the little stop screw. The most loaded spot used {100*r.peak:.0f} % of its strength.', view=(-.6, 1, .2))
def turned(lean, top):
    "the arm leaned to this angle, cut off at this height of the cup frame"
    V, F, z = pieces()['arm_R']; a = -np.radians(lean-GEO['LEAN']); M = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]); v = (loc(V)-BALL)@M.T+BALL
    return cut((v@R.T+T, F, R@M@R.T@z, 'arm_R'), to(0, top, 0), -R[:, 1])
def touch(shell, way):
    "the lean at which the arm just meets the end of its slot"
    import manifold3d as mf; M = lambda p: mf.Manifold(mf.Mesh(np.asarray(p[0], np.float32), np.asarray(p[1], np.uint32))); s = M(shell); a, b = GEO['LEAN'], GEO['LEAN']-way*45.
    for _ in range(12): c = (a+b)/2; hit = (M(turned(c, BALL[1]+35)) ^ s).volume() > .02; a, b = (a, c) if hit else (c, b)
    print(f'  the arm meets the end of the slot at {a:.1f} degrees'); return a
dist = lambda c: np.linalg.norm(loc(c)-BALL, axis=1)
def inward(c, n): v = BALL-loc(c); return ((n@R)*v).sum(1)/np.maximum(np.linalg.norm(v, axis=1), 1e-9)
HALVES = ('socket_in_R', 'socket_out_R', 'pad_in_R', 'pad_out_R')
JOINT = dict(ball=lambda c, n, w: of(w, 'arm_R') & (dist(c) < RB+.15) & (abs(loc(c)[:, 0]) < 4.3) & (inward(c, n) < -.8) & (dist(c) > RB-.3),
             cavity=lambda c, n, w: of(w, *HALVES) & (dist(c) < RB+.55) & (inward(c, n) > .8))
def floor(half, sign):
    "the hollows of a half where its screws press"
    return lambda c, n, w: of(w, half) & (sign*(n@R)[:, 2] > .9) & (np.hypot(abs(loc(c)[:, 0])-10.6, loc(c)[:, 1]-43) < 3.95) & (sign*(loc(c)[:, 2]-16) > 1) & (sign*(loc(c)[:, 2]-16) < 6.5)
def stop(far=3, steps=(.15, .3, .45, .6, .8, 1)):
    "both halves are loose pieces here. The outer one is held on the block of the shell by its two spacers and holds the arm with its nose. The inner one hangs on its two screws with their rubber rings, holds the arm with its groove and leans on the step of the baffle"
    done = {}; top = BALL[1]+35; axis = lambda n: (n@R)[:, 2]; half = lambda c, n, s: (s*axis(n) < -.3) & (dist(c) > RB+.55) & (loc(c)[:, 1] > 45.5) & (abs(loc(c)[:, 0]) < 4.95) & (s*(loc(c)[:, 2]-16) > 0)
    for name, way in [q for q in (('towards the head', -1), ('away from the head', 1)) if not {'in', 'out'} & set(sys.argv) or ('out' if q[1] > 0 else 'in') in sys.argv]:
        lean = touch(pieces()['socket_out_R' if way > 0 else 'socket_in_R'], way); shell, plate = cut('shell_R', to(0, 22, 0), R[:, 1]), shift(cut('baffle_R', to(0, 22, 0), R[:, 1]), -.07*R[:, 2]); held = [rod(to(k*SCREW[0], SCREW[1], .2), to(k*SCREW[0], SCREW[1], 8), 2.05, name='rod') for k in (1, -1)]
        m = Model([[shell, plate, *held], ['socket_in_R', 'pad_in_R'], ['socket_out_R', 'pad_out_R'], [turned(lean, top)]], dict(**JOINT, seat=floor('socket_in_R', -1), stud=lambda c, n, w: of(w, 'socket_out_R') & (axis(n) < -.9) & (np.hypot(abs(loc(c)[:, 0])-10.6, loc(c)[:, 1]-43) < 3.6) & (loc(c)[:, 2] > 18) & (loc(c)[:, 2] < 20),
            rim=lambda c, n, w: of(w, 'shell_R') & (axis(n) < -.9) & (loc(c)[:, 2] < 3.6), flange=lambda c, n, w: of(w, 'baffle_R') & (axis(n) > .9) & (loc(c)[:, 2] < 3.6) & (loc(c)[:, 2] > 2.4),
            foot=lambda c, n, w: of(w, 'socket_in_R') & (axis(n) < -.9) & (loc(c)[:, 2] < 5.4), step=lambda c, n, w: of(w, 'baffle_R') & (axis(n) > .9) & (loc(c)[:, 2] > 4.5) & (loc(c)[:, 2] < 5.2) & (abs(loc(c)[:, 0]) < 7.2) & (loc(c)[:, 1] > 36),
            wall=lambda c, n, w: of(w, 'shell_R', 'baffle_R') & (loc(c)[:, 1] < 22.1) & (n@R[:, 1] < -.9),
            end=lambda c, n, w: of(w, 'arm_R') & (loc(c)[:, 1] > top-.1) & (n@R[:, 1] > .9),
            stem=lambda c, n, w: of(w, 'arm_R') & (dist(c) >= RB+.15) & (loc(c)[:, 1] < top-1) & (loc(c)[:, 1] > 44),
            edge_=lambda c, n, w: of(w, 'shell_R') & (abs(loc(c)[:, 0]) < 5.3) & (loc(c)[:, 1] > 48) & (abs(loc(c)[:, 2]-16) < 13) | of(w, 'socket_out_R') & half(c, n, 1) | of(w, 'socket_in_R') & half(c, n, -1),
            back=lambda c, n, w: of(w, 'socket_out_R') & (dist(c) > RB+1.4) & ~half(c, n, 1) & (loc(c)[:, 2] > 20),
            block=lambda c, n, w: of(w, 'shell_R') & (abs(loc(c)[:, 0]) < 17.5) & (loc(c)[:, 1] > 36) & (loc(c)[:, 2] > 20) & (loc(c)[:, 2] < 27.4)), edge=E_(3.5, 2.5, 2.5, 2.5), eps=.06)
        lever = top-BALL[1]
        got = run(m, lambda r: abs(r.force['end'][0])*lever/1000, fix={'wall': 'xyz'}, move={'end': (way*(far if way < 0 or far > 3 else 2*far), 0, None)}, springs={'seat': RINGS, 'stud': STUDS}, contact=[('ball', 'cavity', 1.), ('stem', 'edge_', 0), ('back', 'block', 1.), ('rim', 'flange', 0), ('foot', 'step', .3)], steps=list(steps), tol=3e-2, noise=.12, hard=1e3, soft=.03, quiet='loud' not in sys.argv)
        if far > 3: done[name] = knocked(name, m, got, far, lever); continue
        P = [q.peak for _, q in got]; full = float(np.interp(1, P, [f for f, _ in got])) if P[-1] > 1 else got[-1][0]/P[-1]; r = close(got, .93); done[name] = (r, full); say(f'stop {name}: at 0.93 N m, 1 kg at the lower edge (from step {r.force0:.2f}); 100 % at about {full:.2f} N m', r)
    if far > 3: f = ROOT/'fea/results/hinge_knock.json'; USUAL and put(f, json.dumps({**(json.loads(f.read_text()) if f.exists() else {}), **done, 'model': model()}, indent=1).encode()); return
    if K == 1:
        r, full = max(done.values(), key=lambda q: q[0].peak)
        r.save('hinge_stop', 'Cup turned too far', f'The cup was pushed past the end of its swing with 1 kg at its lower edge, to both sides. The most loaded spot used {100*r.peak:.0f} % of its strength. It takes about {full/.93:.1f} kg to damage the hinge.', view=(.5, .9, .7), up=(0, 0, 1))
def knocked(name, m, got, far, lever):
    "rows of [angle in rad, N m, highest use of each part in one knock]. torn: the same without the places that are only squeezed, they get a dent but no crack. mm3: how much plastic is past its limit"
    rows = []
    for (M, r), s in zip(got, KNOCK):
        u, tear = np.zeros(len(r.st)), np.zeros(len(r.st)); q = {}
        for i, (t, C, Q) in enumerate(zip(m.mat, m.C, m.Q)):
            k = m.no == i; a, z, h = r.st[k].T; B, Bz = t.get('B', t['S']), t.get('Bz', t['Sz']); lay = np.sqrt((np.maximum(z, 0)/Bz)**2+(h/(.7*Bz))**2); u[k] = np.maximum(a/B, lay); tear[k] = lay
        for i, n in enumerate(m.names):
            k = np.flatnonzero(m.no == i); o = k[np.argsort(-u[k])]; j = o[min(np.searchsorted(np.cumsum(m.nw[o]), .5), len(o)-1)]; o2 = k[np.argsort(-tear[k])]; j2 = o2[min(np.searchsorted(np.cumsum(m.nw[o2]), .5), len(o2)-1)]
            q[n] = (round(float(u[j]), 2), loc(m.V[m.nv[j]][None])[0].round(1).tolist(), 'between layers', round(float(tear[j2]), 2), loc(m.V[m.nv[j2]][None])[0].round(1).tolist(), 'mm3 past the limit', round(float(m.nw[k][u[k] > 1].sum()), 1))
        rows.append([round(s*far/lever, 4), round(float(M), 3), {n: v[0] for n, v in q.items() if v[0] > .1}]); print(f'  {name}: {np.degrees(s*far/lever):.1f} degrees past the stop, {M:.2f} N m, one knock:', {n: v for n, v in q.items() if v[0] > .25}, flush=True)
    return rows
KNOCK = (.05, .15, .35, .65, 1)
SCREW = (19.95, 37.55)                                                   # the two screws of the baffle beside the hinge
RINGS = (600., 1500., 1500.)                                             # N/mm of both screws together: along them the rubber rings give way by about half a millimetre, sideways the screws hold
STUDS = (3e4, 1.5e4, 1.5e4)                                              # both spacers that hold the outer half on its posts
def knock(): stop(8, KNOCK)
def clamp():
    m = Model([list(HALVES), [turned(GEO['LEAN'], 56)]], dict(**JOINT, inner=floor('socket_in_R', -1), outer=floor('socket_out_R', 1), end=lambda c, n, w: of(w, 'arm_R') & (loc(c)[:, 1] > 55.9) & (n@R[:, 1] > .9)), edge=E_(2, 2), eps=.04)
    print('  areas of the screw seats', round(m.area['inner']), round(m.area['outer']), 'mm2')
    got = run(m, lambda r: (abs(r.force['inner'][0])+abs(r.force['outer'][0]))/2, fix={'end': 'xyz'}, move={'inner': (.12, 0, 0), 'outer': (-.12, 0, 0)}, contact=[('ball', 'cavity', .02)], steps=[.3, .6, 1])
    r = close(got, 32); say(f'clamp 2 x 16 N (from step {r.force0:.0f} N)', r)
    if K == 1: r.save('hinge_clamp', 'Hinge screws tightened', f'The two screws of the hinge press the halves onto the ball with about 16 N each. The most loaded spot used {100*r.peak:.0f} % of its strength.', view=(1, .2, .5), hide=('socket_out_R', 'pad_out_R'))
if __name__ == '__main__':
    if 'fine' in sys.argv: K = .7
    for n in [a for a in sys.argv[1:] if a not in ('fine', 'loud', 'in', 'out')] or ['sideways']: globals()[n]()
