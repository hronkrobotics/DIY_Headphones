"""Dropping the left cup, the heavier one with the battery, 1.2 m onto a wooden floor.   python fea/drop.py [name ...] [fine] [glued]
names: face bottom front top. fine: smaller elements, to check a result"""
import sys, numpy as np, trimesh; from scipy.sparse.csgraph import connected_components; import scipy.sparse as sp; from solid import *
P = pieces(); C = cup('L'); I = lambda c: (c-C[:, 3])@C[:, :3]; N = lambda n: n@C[:, :3]; world = lambda d: C[:, :3]@np.array(d, float)            # between world and cup frame: x to the front, y up, z away from the head
at = lambda x, y, z: C@np.array([x, y, z, 1.])
def part(mesh, name, axis=None):
    "a piece made in the cup frame. axis: print direction, by default that of the part it is named after"
    V, F = np.array(mesh.vertices)@C[:, :3].T+C[:, 3], np.array(mesh.faces); F = F if np.linalg.det(C[:, :3]) > 0 else F[:, ::-1]
    return V, F, np.array(axis if axis is not None else P.get(name.split('_')[0]+'_L', (0, 0, C[:, 2]))[2], float), name
def cbox(x, y, z, name, axis=None): return part(trimesh.creation.box(bounds=[[x[0], y[0], z[0]], [x[1], y[1], z[1]]]), name, axis)
def cyl(x, y, z0, z1, r, name, n=32, axis=None): return part(trimesh.creation.cylinder(radius=r, segment=[[x, y, z0], [x, y, z1]], sections=n), name, axis)
def rod(o, a, z0, z1, r, name): o, a = np.array(o, float), np.array(a, float); return part(trimesh.creation.cylinder(radius=r, segment=[o+z0*a, o+z1*a], sections=24), name, (0, 0, 1))
heavy = lambda g, pieces, m=STEEL: dict(m, rho=g*1e-6/sum(abs(trimesh.Trimesh(p[0], p[1]).volume) for p in pieces))      # material that gives these pieces this weight
def riders(way):
    "what rides in the cup and has weight of its own: driver (28 g) under its clamp ring, battery (36 g), ball of the arm (25 g with part of the headband) in its soft pads, the hinge screws with their spacers and rubber rings, switch and button in their holes. They reach 0.5 mm into the printed parts that hold them, see gaps() in solid.py"
    side = way != 'face'                                                                   # falling on the outer plate the driver lifts off its seat and hangs in the ring, in the other ways it leans on the round wall of its seat
    drv = [cyl(0, 1, 15.0, 22.8, 25.7 if side else 24.6, 'driver', 48), cyl(0, 1, 21.6, 26.2, 15, 'driver_m')]
    ring = [cyl(28.8*np.cos(np.radians(a)), 1+28.8*np.sin(np.radians(a)), 21.4, 25.3, 2.7, 'screws_w%d' % i, 20) for i, a in enumerate((46, 134, 214, 326))]
    # landing on the outer plate the soft cell goes into that plate, in the other ways it sits on the floor of its holder
    bat = [cbox((-18, 18), (-33, 27), (29.0, 38.0) if way == 'face' else (28.0, 35.8), 'battery')]
    ball = trimesh.creation.icosphere(3, 7.2); ball.apply_translation((0, 43, 16)); ball = part(ball, 'ball', (0, 0, 1)); ball = cut(cut(ball, at(4.2, 43, 16), -C[:, 0]), at(-4.2, 43, 16), C[:, 0])[:3]+('ball',)
    hinge = [q for i, x in enumerate((-10.6, 10.6)) for q in (cyl(x, 43, 7.7, 10.25, 3.0, 'oring%d' % i, 16), cyl(x, 43, 5.0, 8.3, 3.4, 'screws_o%d' % i, 16), cyl(x, 43, 7.3, 14, 1.25, 'screws_s%d' % i, 12), cyl(x, 43, 13.2, 19.7, 2.7, 'screws_b%d' % i, 16), cyl(x, 43, 18.5, 23, 1.25, 'screws_u%d' % i, 12), cyl(x, 43, 22.2, 28, 2.6, 'screws_t%d' % i, 16))]
    knobs = []                                                                             # power switch and battery button: head outside, nut inside, the wall held between them
    for i, (o, a) in enumerate((((0, -49.56, 20), (0, 1, 0)), ((17.86, -46.65, 20), (-.383, .924, 0)))): knobs += [rod(o, a, z0, z1, r, f'knob_{i}{k}') for k, z0, z1, r in (('a', -1.9, .5, 6.85), ('b', -1.2, (20., 9.6)[i], 5.2), ('c', 2.1, 5.0, 7.2))]
    mats = {p[3]: heavy(28, drv) for p in drv}; mats.update({p[3]: heavy(9, knobs) for p in knobs}); mats['battery'] = heavy(36, bat, dict(ASA, E=6., Ez=6., nu=.3)); mats['ball'] = heavy(25, [ball]); mats['oring0'] = mats['oring1'] = dict(TPU, E=8., Ez=8., nu=.45)
    return [*drv, 'clamp_L', *ring, *bat, ball, 'pad_out_L', *(['pad_in_L'] if side else []), *hinge, *knobs], mats      # landing on the outer plate the ball only pushes on the outer pad
def carve(piece, *tools):
    "a piece minus other pieces"
    import manifold3d as mf; q = lambda p: mf.Manifold(mf.Mesh(np.asarray(p[0], np.float32), np.asarray(p[1], np.uint32))); a = P[piece] if isinstance(piece, str) else piece; r = q(a)
    for t in tools: r = r - q(t)
    r = r.to_mesh(); return np.array(r.vert_properties[:, :3], float), np.array(r.tri_verts, int), a[2], piece if isinstance(piece, str) else piece[3]
def loose(way):
    "parts that lie within a few tenths of each other without being fastened there. Elements would glue them and show a crack that is not there, so the model keeps them apart"
    shell = carve('shell_L', *[cyl(28.8*np.cos(np.radians(a)), 1+28.8*np.sin(np.radians(a)), 9.3, 23, 4.6, 'rod') for a in (214, 326)])     # posts of the outer shell, next to two driver posts
    V, F, z = P['face_L']; v = I(V)*[1+.35/27, 1+.35/40, 1]+[0, 0, .05]; shell = carve(shell, (v@C[:, :3].T+C[:, 3], F, z, 'face_L'))               # the outer plate rests on its ledge, but has air all around
    if way != 'face': shell = carve(shell, cbox((-7.05, 7.05), (39, 48.6), (25.5, 26.2), 'face_L'))                                              # the hinge half only leans on the block behind it when the ball pushes that way
    return shell, carve('socket_in_L', shift(P['shell_L'][:3]+('x',), -.45*C[:, 1]))                                                          # corners of the inner hinge half, next to the shell wall
STUFF = ('driver', 'battery', 'ball', 'pad', 'screws', 'oring', 'knob')                     # not printed parts of the cup, left out of the results
def left_cup(way='face', edge=5, extra=(), eps=.15):
    "printed parts of the cup, held together where they touch, with the things that ride in it. extra: more pieces that stick to them (cbox, cyl, part), to try a rib or a thicker wall"
    more, mats = riders(way)
    shell, inner = loose(way)
    rides, prints = ([p for p in more if isinstance(p, str) == k] for k in (False, True))                                                          # a printed part keeps its shape, because the later piece wins where two overlap
    return Model([[*rides, shell, 'baffle_L', 'face_L', 'cradle_L', 'socket_out_L', inner, 'usb_tray_L', *prints, *extra]], dict(
      rim=lambda c, n, w: (w == 'baffle_L') & (N(n)[:, 2] < -.9) & (I(c)[:, 2] < -1.8)), edge=edge, eps=eps, mats=mats)
WEIGHTS = dict(rim=16)                                                     # g: plastic ring of the cushion and the magnets, on the rim of the baffle. Its foam is soft and does not count in the first moments
WAYS = dict(face=(.05, -.05, 1), bottom=(.05, -1, .05), front=(1, .05, .05), top=(.6, .8, .1))                                              # which side of the cup points to the floor
NAMES = dict(face=('its outer plate', 'shell'), bottom=('its lower edge', ''), front=('its front', ''), top=('the top corner by the hinge', ''))
WORDS = dict(shell='the outer shell', baffle='the plate that holds the driver', face='the outer plate', cradle='the battery holder', socket_out='a hinge half', socket_in='a hinge half', clamp='the ring that holds the driver', usb='the charger holder')
def judge(r, d):
    "leaves only the printed parts in the result and says for each how close its peak lies to a glued joint, and what it uses 1.5 mm and more away from every joint"
    m = r.m; h = m.V@d; h = h.max()-h; count = np.bincount(m.nv, minlength=len(m.V)); joint = np.flatnonzero(count > 1); tree = cKDTree(m.V[joint])
    n = len(m.V); A = sp.coo_matrix((np.ones(3*len(m.T)), (np.repeat(m.T[:, 0], 3), m.T[:, 1:].ravel())), (n, n)); k, lab = connected_components(A, False)
    if k > 1: print('  LOOSE bodies:', [sorted({m.names[o] for o in m.own[lab[m.T[:, 0]] == i]}) for i in range(k)])
    keep = {}
    for i, name in enumerate(m.names):
        if name.startswith(STUFF): continue
        o = np.flatnonzero(m.no == i); o = o[np.argsort(-r.use[o])]; d, j = tree.query(m.V[m.nv[o]])
        def value(q): return (float(r.use[q[min(np.searchsorted(np.cumsum(m.nw[q]), .5), len(q)-1)]]), q[0]) if len(q) else (0., o[0])
        u, top = value(o); far, ft = value(o[d > 1.5]); p = r.parts[name]; near = joint[tree.query(m.V[m.nv[top]])[1]]; p.update(cup=I(m.V[m.nv[top]]).round(1).tolist(), joint=round(float(tree.query(m.V[m.nv[top]])[0]), 1), to=sorted({m.names[q] for q in m.no[m.nv == near]}-{name}), away=round(far, 3), away_at=I(m.V[m.nv[ft]]).round(1).tolist(), floor=bool(h[m.nv[ft]] < 2)); keep[name] = p
    r.parts = keep; r.peak = max(p['use'] for p in keep.values()); return r
def fall(way, m=None, show=.45, **k):
    m = m or left_cup(way, **k); d = world(WAYS[way]); r = judge(m.drop(d, 1200., add=WEIGHTS, dt=2e-5), d/np.linalg.norm(d))
    print(f'{way}: {r.force:.0f} N, {len(m.T)} elements, {r.time:.1f} ms')
    for n, p in sorted(r.parts.items(), key=lambda q: -q[1]['use']):
        if p['use'] > show: print(f"  {n:13s}{100*p['use']:4.0f}% at {p['cup']} joint {p['joint']} mm {','.join(p['to'])} | away {100*p['away']:.0f}% {p['away_at']}{' FLOOR' if p['floor'] else ''}")
    sys.stdout.flush(); return r
def save(way, r, fine=False):
    worst = max(r.parts, key=lambda n: r.parts[n]['away']); r.peak = r.parts[worst]['away']                # peaks right at a joint come from the gluing in the model
    r.save('drop_'+way, f"Dropped on {NAMES[way][0]}", f"One cup fell 1.2 m onto a wooden floor and landed on {NAMES[way][0]}. The part hit hardest is {WORDS.get(worst.rsplit('_', 1)[0], worst)}, at {100*r.peak:.0f} % of what it can take in one knock.", view=tuple(world((.6, .3, 1))), size=(900, 660))
if __name__ == '__main__':
    fine = 'fine' in sys.argv; ways = [a for a in sys.argv[1:] if a in WAYS] or list(WAYS)
    if len(ways) > 1:                                                    # each fall on its own, so that its memory is free again for the next one
        import subprocess
        for w in ways: subprocess.run([sys.executable, '-u', __file__, w]+['fine']*fine)
    else:
        r = fall(ways[0], edge=3.75 if fine else 5)
        if not fine: save(ways[0], r)
