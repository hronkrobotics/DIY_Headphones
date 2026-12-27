"""The arm and its hinge.   python fea/arm.py [name ...] [fine]      names: sideways pull stop clamp
  sideways  arm fully out, a cup pushed outwards, inwards and to the front (the arm slides in the shoulder with air round it: contact)
  pull      arm fully out, pulled down along itself against the stop screw
  stop      a cup turned past the end of its way, both ends
  clamp     the two screws of the hinge pressing its halves on the ball
"fine" repeats on a mesh of 0.7 times the size and saves nothing."""
import sys; from band import *
import trimesh
OUT_MAX = 31.8                                                           # the arm is drawn 14 mm out, its longest position is 45.8 mm
off = lambda c: np.linalg.norm(np.cross(c-MOUTH, STEM), axis=1); up = lambda c: (c-MOUTH)@STEM                              # distance from the axis of the arm, height above the mouth of the shoulder
C = cup('R'); R, T = C[:, :3], C[:, 3]; to = lambda *p: R@np.array(p, float)+T; loc = lambda c: (c-T)@R            # cup frame (x front, y up, z away from the head)
BALL = np.array([0, 43., 16]); K = 1.                                    # middle of the hinge ball; mesh factor
def E_(*e): return tuple(q*K for q in e)
def scale(r, f):
    r.use = r.use*f; r.u = r.u*f; r.peak *= f
    for p in r.parts.values(): p['use'] = round(p['use']*f, 3); p['moves'] = round(p['moves']*f, 2); p['MPa'] = {k: round(v*f, 1) for k, v in p['MPa'].items()}
    return r
def run(m, size, **k):
    "press and keep every step with its load: size(result) -> N or N m"
    got = []; m.press(watch=lambda r, s: got.append((size(r), r)), **k); print('  steps: load', [round(float(f), 1) for f, r in got], 'peak %', [round(100*r.peak) for f, r in got]); return got
def at(got, want):
    "the step closest to the wanted load, scaled to it"
    f, r = min(got, key=lambda q: abs(q[0]-want)); r = scale(r, want/f); r.force0 = f; return r
def say(title, r):
    print(title)
    for n, p in r.parts.items():
        if p['use'] > .08: print(f"   {n:12s} {100*p['use']:4.0f} %  cup {loc(np.array(p['at'])).round(1).tolist()}  MPa {list(p['MPa'].values())}")
    sys.stdout.flush()
def longest(edge=(4, 2.5), extra=(), more={}, d=None):
    d = -STEM*OUT_MAX if d is None else d; ball = to(*BALL)+d
    return Model([['shoulder_R', 'cover_R', 'lid_screw_R', *extra], [shift('arm_R', d)]], dict(held=lambda c, n, w: of(w, 'shoulder_R') & (c[:, 2] > 119), **more, slide=lambda c, n, w: of(w, 'arm_R') & (up(c) > -1) & (off(c) > 2.6) & (abs(n@STEM) < .5),
      bore=lambda c, n, w: of(w, 'shoulder_R') & (off(c) < 5.2) & (up(c) < 49) & (up(c) > -1) & (abs(n@STEM) < .5), ball=lambda c, n, w: of(w, 'arm_R') & (np.linalg.norm(c-ball, axis=1) < 7.4) & (off(c) > 3)), edge=E_(*edge), eps=.04)
def sideways():
    m = longest(); out = {}
    for name, d in (('outwards', (3, None, None)), ('inwards', (-3, None, None)), ('front', (None, 3, None))):
        got = run(m, lambda r: np.linalg.norm(r.force['ball']), fix={'held': 'xyz'}, move={'ball': d}, contact=[('slide', 'bore', .02)], steps=[.2, .4, .6, .8, 1])
        f, r = got[-1]; full = f/r.peak; r = at(got, 25); out[name] = (r, full); say(f'{name}: at 25 N (from step {r.force0:.0f} N); 100 % at about {full:.0f} N', r)
    if K == 1:
        for key, names, title in (('arm_out', ('outwards', 'inwards'), 'Cup pushed sideways'), ('arm_front', ('front',), 'Cup pushed to the front')):
            r, full = max((out[n] for n in names), key=lambda q: q[0].peak)
            r.save(key, title, f'With the arm pulled all the way out, the cup was pushed with 25 N, about the weight of 2.5 kg. The most loaded spot used {100*r.peak:.0f} % of its strength; it would take about {full:.0f} N to damage it.', view=(.3, 1, .25))
def pull():
    screw = pieces()['set_screw_R'][0]; q = loc(screw); tip = to(0, (q[:, 1].max()+q[:, 1].min())/2, q[:, 2].max()); ax = R[:, 2]; d = -STEM*(OUT_MAX+.13)
    side = lambda c: np.linalg.norm((c-tip)-np.outer((c-tip)@ax, ax), axis=1)                                           # distance from the axis of the stop screw
    m = longest((3, 2), ['set_screw_R'], dict(tip=lambda c, n, w: of(w, 'set_screw_R') & ((c-tip)@ax > -.9), end=lambda c, n, w: of(w, 'arm_R') & (side(c) < 2.4) & ((c-tip)@ax > -1.2) & ((c-tip)@ax < .6)), d)
    got = run(m, lambda r: abs(np.dot(r.force['ball'], STEM)), fix={'held': 'xyz'}, move={'ball': tuple(-STEM*.3*np.array([1, 0, 1]))[:1]+(None, -STEM[2]*.3)}, contact=[('tip', 'end', 0), ('slide', 'bore', .02)], steps=[.25, .5, .75, 1])
    f, r = got[-1]; r = at(got, 100); say(f'pull 100 N (from step {r.force0:.0f} N)', r)
    if K == 1: r.save('arm_pull', 'Cup pulled down', f'With the arm fully out, the cup was pulled down with 100 N, about the weight of 10 kg, against the little stop screw. The most loaded spot used {100*r.peak:.0f} % of its strength.', view=(-.6, 1, .2))
def turned(lean, top):
    "the arm leaned to this angle (drawn at 4 degrees), cut off at this height of the cup frame"
    V, F, z = pieces()['arm_R']; a = -np.radians(lean-4); M = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]); v = (loc(V)-BALL)@M.T+BALL
    return cut((v@R.T+T, F, R@M@R.T@z, 'arm_R'), to(0, top, 0), -R[:, 1])
def touch(shell, way):
    "the lean at which the arm just meets the end of its slot"
    import manifold3d as mf; M = lambda p: mf.Manifold(mf.Mesh(np.asarray(p[0], np.float32), np.asarray(p[1], np.uint32))); s = M(shell); a, b = 4., 4-way*45.
    for _ in range(12): c = (a+b)/2; hit = (M(turned(c, BALL[1]+35)) ^ s).volume() > .02; a, b = (a, c) if hit else (c, b)
    print(f'  the arm meets the end of the slot at {a:.1f} degrees'); return a
dist = lambda c: np.linalg.norm(loc(c)-BALL, axis=1)
def inward(c, n): v = BALL-loc(c); return ((n@R)*v).sum(1)/np.maximum(np.linalg.norm(v, axis=1), 1e-9)
HALVES = ('socket_in_R', 'socket_out_R', 'pad_in_R', 'pad_out_R')
JOINT = dict(ball=lambda c, n, w: of(w, 'arm_R') & (dist(c) < 7.35) & (abs(loc(c)[:, 0]) < 4.3) & (inward(c, n) < -.8) & (dist(c) > 6.9),
             cavity=lambda c, n, w: of(w, *HALVES) & (dist(c) < 7.45) & (inward(c, n) > .8))
def apart(shell):
    "the hinge half only leans on the block behind it. Where the ball pulls away from there, a little more air keeps the elements from gluing the two"
    import manifold3d as mf; b = trimesh.creation.box(bounds=[[-7.05, 39, 25.5], [7.05, 48.6, 26.2]]); M = lambda v, f: mf.Manifold(mf.Mesh(np.asarray(v, np.float32), np.asarray(f, np.uint32))); r = (M(*shell[:2])-M(b.vertices@R.T+T, b.faces)).to_mesh()
    return np.array(r.vert_properties[:, :3], float), np.array(r.tri_verts, int), *shell[2:]
def stop():
    out = {}; top = BALL[1]+35
    for name, way in (('towards the head', -1), ('away from the head', 1)):
        shell = cut('shell_R', to(0, 15, 0), R[:, 1]); lean = touch(shell, way); shell = apart(shell) if way > 0 else shell; plate = cut('baffle_R', to(0, 15, 0), R[:, 1]); screws = cut('screws_R', to(0, 35, 0), R[:, 1])
        m = Model([[shell, plate, screws, *HALVES], [turned(lean, top)]], dict(**JOINT,
            wall=lambda c, n, w: of(w, 'shell_R', 'baffle_R') & (loc(c)[:, 1] < 15.1) & (n@R[:, 1] < -.9),
            end=lambda c, n, w: of(w, 'arm_R') & (loc(c)[:, 1] > top-.1) & (n@R[:, 1] > .9),
            stem=lambda c, n, w: of(w, 'arm_R') & (dist(c) >= 7.35) & (loc(c)[:, 1] < top-1) & (loc(c)[:, 1] > 44),
            edge_=lambda c, n, w: of(w, 'shell_R', *HALVES) & (abs(loc(c)[:, 0]) < 5.3) & (loc(c)[:, 1] > 43) & (abs(loc(c)[:, 2]-16) < 13) & (dist(c) > 7.45)), edge=E_(3.5, 2.5), eps=.08)
        lever = top-BALL[1]
        got = run(m, lambda r: abs(r.force['end'][0])*lever/1000, fix={'wall': 'xyz'}, move={'end': (way*3, 0, None)}, contact=[('ball', 'cavity', 100), ('stem', 'edge_', 0)], steps=[.15, .3, .45, .6, .8, 1], tol=3e-2, noise=.12, hard=1e3, soft=.03, quiet='loud' not in sys.argv)
        P = [q.peak for _, q in got]; full = float(np.interp(1, P, [f for f, _ in got])) if P[-1] > 1 else got[-1][0]/P[-1]; r = at(got, .93); out[name] = (r, full); say(f'stop {name}: at 0.93 N m, 1 kg at the lower edge (from step {r.force0:.2f}); 100 % at about {full:.2f} N m', r)
    if K == 1:
        r, full = max(out.values(), key=lambda q: q[0].peak)
        r.save('hinge_stop', 'Cup turned too far', f'The cup was pushed past the end of its swing with 1 kg at its lower edge, to both sides. The most loaded spot used {100*r.peak:.0f} % of its strength. From about {full/.93:.1f} kg the edge of the arm slot starts to dent.', view=(.5, .9, .7), up=(0, 0, 1))
def clamp():
    def floor(half, sign): return lambda c, n, w: of(w, half) & (abs(n@R[:, 2]) > .9) & (np.hypot(abs(loc(c)[:, 0])-10.6, loc(c)[:, 1]-43) < 3.95) & (sign*(loc(c)[:, 2]-16) > 1) & (sign*(loc(c)[:, 2]-16) < 6.5)
    m = Model([list(HALVES), [turned(4, 56)]], dict(**JOINT, inner=floor('socket_in_R', -1), outer=floor('socket_out_R', 1), end=lambda c, n, w: of(w, 'arm_R') & (loc(c)[:, 1] > 55.9) & (n@R[:, 1] > .9)), edge=E_(2, 2), eps=.04)
    print('  areas of the screw seats', round(m.area['inner']), round(m.area['outer']), 'mm2')
    got = run(m, lambda r: (abs(r.force['inner'][0])+abs(r.force['outer'][0]))/2, fix={'end': 'xyz'}, move={'inner': (.12, 0, 0), 'outer': (-.12, 0, 0)}, contact=[('ball', 'cavity', .02)], steps=[.3, .6, 1])
    r = at(got, 32); say(f'clamp 2 x 16 N (from step {r.force0:.0f} N)', r)
    if K == 1: r.save('hinge_clamp', 'Hinge screws tightened', f'The two screws of the hinge press the halves onto the ball with about 16 N each. The most loaded spot used {100*r.peak:.0f} % of its strength.', view=(1, .2, .5), hide=('socket_out_R', 'pad_out_R'))
if __name__ == '__main__':
    if 'fine' in sys.argv: K = .7
    for n in [a for a in sys.argv[1:] if a not in ('fine', 'loud')] or ['sideways']: globals()[n]()
