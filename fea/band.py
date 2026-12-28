"""Stretching the headband.   python fea/band.py [name ...]      names: stretch heads far fine twist pocket lock
A quarter of the band is enough, because it is the same left and right, front and back. The steel strips start with the curve they were bent to. The soft mesh is left out: it adds a few percent."""
import sys; from solid import *
import trimesh, manifold3d as mf
GEO = json.loads((OUT/'geo.json').read_text()); HEADS = GEO['heads']; _P, _T, _S = (np.array(GEO[k]) for k in 'PTS'); END, OPEN = GEO['END'], GEO['OPEN']           # written by export.py
CENTRE, RHO = np.array(GEO['centre']), GEO['rho']; BALL0 = np.array(GEO['ball']); ON = 17.                                        # the shoulders and arms lie on one arc: its middle and radius. ON: to put the headphones on, the cups are pulled this much further apart
at = lambda s: np.array([np.interp(s, _S, _P[:, i]) for i in range(3)])                                                          # line in the middle of the band, s from the lower end of the right shoulder
def along(s): t = np.array([np.interp(s, _S, _T[:, i]) for i in range(3)]); return t/np.linalg.norm(t)
def outside(s): t = along(s); return np.array([t[2], 0, -t[0]])                                                                 # away from the head
radius = lambda c: np.hypot(c[:, 0]-CENTRE[0], c[:, 2]-CENTRE[2]); below = lambda c, s: (c-at(s))@along(s)                        # distance from the middle of that arc; height over the plane across the band at s
front = lambda p: cut(p, (0, 0, 0), (0, 1, 0)); of = lambda w, *n: np.isin(w.astype(str), n)
def slide(V, by):
    "moves something along the arc, as if the arm is pulled out this much further"
    a = by/RHO; x, z = V[:, 0]-CENTRE[0], V[:, 2]-CENTRE[2]; return np.c_[CENTRE[0]+x*np.cos(a)+z*np.sin(a), V[:, 1], CENTRE[2]-x*np.sin(a)+z*np.cos(a)]
def bar(head, r=5.15):
    "a stiff bent bar instead of arm and cup: from inside the shoulder along the arc to the ball of the hinge, then straight down to the height of the ear"
    P = [np.array(p) for p in HEADS[head]['bar']]; M = lambda m: mf.Manifold(mf.Mesh(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.uint32))); q = M(trimesh.creation.cylinder(radius=r, segment=P[:2], sections=24))
    for a, b in zip(P[1:], P[2:]): s = trimesh.creation.icosphere(subdivisions=2, radius=r); s.apply_translation(a); q = q+M(s)+M(trimesh.creation.cylinder(radius=r, segment=[a, b], sections=24))
    k = q.to_mesh(); return np.array(k.vert_properties[:, :3], float), np.array(k.tri_verts, int), np.array([0, 0, 1.]), 'rod'
def grip(*steel):
    "faces where steel and slot meet"
    return dict(tenon=lambda c, n, w: of(w, *steel) & (below(c, END) < -.3) & (abs((n*np.stack([-(c[:, 2]-CENTRE[2]), 0*c[:, 0], c[:, 0]-CENTRE[0]], 1)).sum(1)/radius(c)) < .5),
                slot=lambda c, n, w: of(w, 'shoulder_R', 'cover_R') & (abs(radius(c)-GEO['steel']) < .9) & (abs(abs(c[:, 1])-GEO['RAIL_Y']) < 4.7) & (below(c, END) < 0) & (below(c, END-GEO['GRIP']-1) > 0))
def quarter(head, edge=(3.6, 1.7)):
    "shoulder, lid and the stiff bar in one piece; half a steel strip wedged into the slot"
    low = HEADS[head]['bar'][-1][2]
    return Model([[front('shoulder_R'), front('cover_R'), front(bar(head))], [cut('steel_front', (0, 0, 0), (1, 0, 0))]],
      dict(mid=lambda c, n, w: of(w, 'steel_front') & (c[:, 0] < .2) & (n[:, 0] < -.9), half=lambda c, n, w: ~of(w, 'steel_front') & (c[:, 1] < .1) & (n[:, 1] < -.9), pull=lambda c, n, w: of(w, 'rod') & (c[:, 2] < low+1), **grip('steel_front')), edge=edge, eps=(.06, .02))
def pull(m, steps, watch=None): return m.press({'mid': 'xyz', 'half': 'y'}, {'pull': (10, 0, 0)}, contact=[('tenon', 'slot', 500.)], large=True, steps=steps, watch=watch)
def worn(rows, head): "force and use when the headphones sit on this head"; q = [r[4] for r in rows]; return [float(np.interp(HEADS[head]['move'], q, [r[i] for r in rows])) for i in (1, 2)]
def on(rows, head): "force and use while putting them on"; q = [r[4] for r in rows]; return [float(np.interp(HEADS[head]['move']+ON, q, [r[i] for r in rows])) for i in (1, 2)]
def curve(head, edge=(3.6, 1.7), to=None):
    "rows of [ear moves out mm, force on a cup N, share of strength used, {piece: use}, hinge moves out mm, result] until the cups are as far apart as while putting on. The steps go to the forces that cad/fit.py expects"
    m = quarter(head, edge); h = HEADS[head]; P = np.array(h['bar'][-2:]); ear = m.V[:, 2] < P[1][2]+1; pin = np.linalg.norm(m.V-P[0], axis=1) < 5.3; assert pin.any() and ear.any(); rows = [[0., 0., 0., {}, 0., None]]
    class Enough(Exception): pass
    def see(r, f):
        r.parts.pop('rod'); [r.parts[n].update(use=v[0], at=v[1]) for n, v in inner(m, r).items()]; r.peak = max(p['use'] for p in r.parts.values()); u = {n: p['use'] for n, p in r.parts.items()}
        rows.append([round(float(r.u[ear, 0].mean()), 1), round(20*f, 2), r.peak, u, round(float(r.u[pin, 0].mean()), 1), r]); print(f'  {head}: ear out {rows[-1][0]} mm, hinge {rows[-1][4]} mm, {rows[-1][1]} N, use', u, {n: p['at'] for n, p in r.parts.items()}, flush=True)
        if rows[-1][4] >= (to or h['move']+ON) or r.peak >= 1: raise Enough
    a, b = h['force'], h['open']; steps = [q/20 for q in ((a/2, a, (a+b)/2, b, 1.06*b, 1.15*b, 1.3*b) if to is None else (a, b, 1.3*b, 1.6*b, 1.9*b, 2.2*b, 2.5*b, 2.8*b))]
    try: pull(m, steps, see)
    except Enough: pass
    return m, rows
CUPS = ('shell', 'face', 'baffle', 'foam')
def rest(m, r, head, upright=False, mirror=True):
    "arm and cups, only for the picture: they follow the end of the stiff bar. upright: the cup stays flat on the head, else it turns with the arm"
    P_ = pieces(); k = np.unique(m.nv[m.no == m.names.index('rod')]); a, b = m.V[k], m.V[k]+r.u[k]; ca, cb = a.mean(0), b.mean(0); U, _, W = np.linalg.svd((a-ca).T@(b-cb)); Q = W.T@np.diag([1, 1, np.sign(np.linalg.det(W.T@U.T))])@U.T
    go = lambda V: (V-ca)@Q.T+cb; ball = np.array(HEADS[head]['bar'][-2]); out = []
    for n in ('arm_R', 'slide_ring_R', *(c+'_R' for c in CUPS)):
        V, F, _ = P_[n]; V = V+ball-BALL0 if n[:-2] in CUPS else slide(V, HEADS[head]['out']-GEO['SHOW']) if n == 'arm_R' else V; out.append((V+go(ball)-ball if upright and n[:-2] in CUPS else go(V), F, V))
    return out+[(V*[-1, 1, 1], F[:, ::-1], V0*[-1, 1, 1]) for V, F, V0 in out]*mirror
def shot(m, rows, head, N, key, title, text, use):
    "picture and numbers of the step closest to this force"
    r = min(rows[1:], key=lambda q: abs(q[1]-N))[5]; r.peak = use; r.save(key, title, text, view=(.35, 1, .22), hide=('rod',), mirror='xy', extra=rest(m, r, head, key == 'band_worn'), zoom=1.35); print(key, 'peak', r.peak); print(r)
def run(head):
    "force and strength used while worn and while putting on, beside the forces from cad/fit.py"
    m, rows = curve(head); a, b, h = worn(rows, head), on(rows, head), HEADS[head]; assert rows[-1][4] >= h['move']+ON-.5, 'the load steps end too early'
    print(f'RESULT {head}: worn {a[0]:.2f} N {100*a[1]:.0f} %, putting on {b[0]:.2f} N {100*b[1]:.0f} % (expected {h["force"]} and {h["open"]} N; run ends at {rows[-1][4]} mm, {rows[-1][2]})', flush=True); return m, rows, a, b
def stretch():
    "the average head, and on until the steel starts to bend for good"
    m, rows, a, b = run('average'); USUAL and put(ROOT/'fea/results/band_curve.json', json.dumps(dict(model=model(), normal=[[r[4], r[1], round(r[2], 3)] for r in rows])).encode())
    shot(m, rows, 'average', a[0], 'band_worn', 'Headband on an average head', f'We spread the band as far as an average head does. Each cup presses with about {a[0]:.1f} N. The steel uses {100*a[1]:.0f} % of its strength.', a[1])
def small(): run('small')
def large():
    m, rows, a, b = run('large')
    shot(m, rows, 'large', b[0], 'band_open', 'Putting it on a wide head', f'We pulled the cups as far apart as it takes to put them on a wide head. The steel uses {100*b[1]:.0f} % of its strength.', b[1])
def far():
    "how far the band can be opened before the steel starts to bend for good"
    rows = curve('average', to=1000.)[1]; use = [r[2] for r in rows]; k = [float(np.interp(1., use, [r[i] for r in rows])) for i in (4, 1)]; print(f'RESULT far: 100 % when each cup is {k[0]:.0f} mm further out, at {k[1]:.1f} N (last step {rows[-1][:3]})', flush=True)
def fine():
    "the worst stretching case with the usual and with a finer mesh"
    for edge in ((3.6, 1.7), (2.6, 1.2)): rows = curve('large', edge)[1]; a, b = worn(rows, 'large'), on(rows, 'large'); print(f'RESULT edge {edge}: worn {a[0]:.2f} N {100*a[1]:.0f} %, putting on {b[0]:.2f} N {100*b[1]:.0f} %', rows[-1][3], flush=True)
def inner(m, r, x=6.):
    "highest use of every strip away from the clamped middle of the band, where the clamp itself makes a false peak"
    P = m.V[m.nv]; out = {}
    for i, n in enumerate(m.names):
        if n.startswith('steel'): k = np.flatnonzero((m.no == i) & (P[:, 0] > x)); o = k[np.argsort(-r.use[k])]; j = o[min(np.searchsorted(np.cumsum(m.nw[o]), .5), len(o)-1)]; out[n] = (round(float(r.use[j]), 3), P[j].round(1).tolist())
    return out
def twist(edge=(3.6, 1.8, 1.8)):
    "one cup grabbed and turned: the lower end of the arm is pushed to the front with up to 12 N, until something is near its limit"
    head = 'average'; P = np.array(HEADS[head]['bar'][-1])
    m = Model([['shoulder_R', 'cover_R', bar(head)], [cut('steel_front', (0, 0, 0), (1, 0, 0))], [cut('steel_back', (0, 0, 0), (1, 0, 0))]],
      dict(mid=lambda c, n, w: (c[:, 0] < .2) & (n[:, 0] < -.9), push=lambda c, n, w: of(w, 'rod') & (c[:, 2] < P[2]+1), **grip('steel_front', 'steel_back')), edge=edge, eps=(.06, .02, .02))
    rows = [(0., 0., 0.)]; last = []
    class Enough(Exception): pass
    def see(r, f):
        r.parts.pop('rod'); [r.parts[n].update(use=v[0], at=v[1]) for n, v in inner(m, r).items()]; r.peak = max(p['use'] for p in r.parts.values()); rows.append((round(float(r.u[m.V[:, 2] < P[2]+1, 1].mean()), 1), round(20*f, 2), r.peak)); last[:] = [r]
        print(f'  twist: moved {rows[-1][0]} mm, {rows[-1][1]} N, use', {n: p['use'] for n, p in r.parts.items()}, {n: p['at'] for n, p in r.parts.items()}, flush=True)
        if r.peak >= .9 or rows[-1][0] > 60: raise Enough
    try: m.press({'mid': 'xyz'}, {'push': (0, 20, 0)}, contact=[('tenon', 'slot', 500.)], large=True, steps=[.08, .16, .24, .32, .4, .48, .56, .64, .72], watch=see)
    except Enough: pass
    r = last[0]; go, N, use = rows[-1]
    if use > .9: go, N = (float(np.interp(.9, [q[2] for q in rows], [q[i] for q in rows])) for i in (0, 1))
    print(f'RESULT twist: {go:.0f} mm at {N:.1f} N, use {100*min(use, .9):.0f} %'); print(r)
    r.save('band_twist', 'Twisting one cup', f'We grabbed one cup and turned it to the front. The band gives way: the cup moves {go:.0f} mm with {abs(N):.0f} N, and nothing uses more than {100*min(use, .9):.0f} % of its strength.', view=(.45, 1, .35), hide=('rod',), zoom=1.35,
      extra=rest(m, r, head, mirror=False)+[pieces()[n][:2] for n in ('shoulder_L', 'cover_L', 'arm_L', *(c+'_L' for c in CUPS))]+[cut(n, (0, 0, 0), (-1, 0, 0))[:2] for n in ('steel_front', 'steel_back')])
W_EL = GEO['STEEL'][0]*GEO['STEEL'][1]**2/6                              # a strip starts to bend for good at strength x W_EL, and gives way completely at 1.5 times that
def pocket(edge=(2.4, 1.3)):
    "end of one strip lying loose in its slot with the real gaps, and bent: opened as much as on a wide head while putting it on, and in a fall, both ways, until the steel itself gives way"
    s1 = END+50; C, t = at(s1), along(s1); most = max(h['open_stress'] for h in HEADS.values())*W_EL; give = 1500*W_EL; fall = {}; keep = None
    m = Model([[front('shoulder_R'), front('cover_R')], [cut('steel_front', C, -t)]],
      dict(hold=lambda c, n, w: of(w, 'shoulder_R') & (below(c, 33) < 0), half=lambda c, n, w: ~of(w, 'steel_front') & (c[:, 1] < .1) & (n[:, 1] < -.9), end=lambda c, n, w: of(w, 'steel_front') & (abs((c-C)@t) < 2.5) & (n@outside(s1) < -.8), **grip('steel_front')), edge=edge, eps=(.03, .012))
    for way, d in [q for q in (('opened', 9.), ('closed', -9.)) if not {'opened', 'closed'} & set(sys.argv) or q[0] in sys.argv]:
        v = outside(s1)*d
        for i, (bond, tol, steps) in enumerate(((.02, 5e-3, [.15, .3, .5, .75, 1.]), (.02, 1e-2, [.1, .2, .3, .45, .6, .8, 1.]), (.2, 1e-2, [.1, .2, .3, .45, .6, .8, 1.]))):
            try: r = m.press({'hold': 'xyz', 'half': 'y'}, move={'end': (float(v[0]), None, float(v[2]))}, contact=[('tenon', 'slot', bond)], steps=steps, tol=tol)
            except RuntimeError as e: print('  try', i, e, flush=True); continue
            f = np.array(r.force['end']); M = abs(np.cross(C-at(END), f)[1]); print(f'  {way}, try {i}: end moved {d:.1f} mm, force {f.round(2)} N, bending at the seam {M:.0f} Nmm, wanted {most:.0f} and {give:.0f}', flush=True); break
        once = m.load_of(r.g, once=True)[0]; hard = {}
        for i, n in enumerate(m.names): k = np.flatnonzero(m.no == i); o = k[np.argsort(-once[k])]; j = o[min(np.searchsorted(np.cumsum(m.nw[o]), .5), len(o)-1)]; hard[n] = round(float(once[j])*give/M, 2); print(f'     {n}: {hard[n]} in one knock at {m.V[m.nv[j]].round(1).tolist()}, {below(m.V[m.nv[j]][None], END)[0]:.1f} mm from the seam', flush=True)
        fall[way] = hard; print(f'RESULT pocket {way}: with {give:.0f} Nmm on each strip in one knock {hard}', flush=True)
        if way == 'opened':
            k = most/M; r.use = r.use*k; r.u = r.u*k; [q.update(use=round(q['use']*k, 3), moves=round(q['moves']*k, 2), MPa={a: round(b*k, 1) for a, b in q['MPa'].items()}) for q in r.parts.values()]; r.peak = max(q['use'] for q in r.parts.values()); keep = r       # nearly linear: scaled to the wanted bending
    f = OUT/'pocket.json'; old = json.loads(f.read_text()) if f.exists() else {}; old = {**old, 'knock': {**old.get('knock', {}), **fall}, 'Nmm': give}
    if keep:
        r = keep; wall = max(r.parts[n]['use'] for n in ('shoulder_R', 'cover_R')); play = max(0, GEO['SLOT'][1]+.05-GEO['STEEL'][1]-GEO['BOW'])/GEO['GRIP']*(at(END)[2]); print(f'RESULT pocket: walls {100*wall:.0f} % while putting on; play {play:.1f} mm at the cup'); print(r); old['wall'] = wall
        r.save('band_pocket', 'The steel in its slot', f'We let the end of a strip lie loose in its slot with the real small gaps and bent it as far as when putting it on. The walls of the slot used {100*wall:.0f} % of their strength.', view=(.3, 1, .2))
    f.write_text(json.dumps(old))
def lock(N=30.):
    "along the band, with this force on each strip. Outwards the two ears of the lid hold them, inwards the bottom of their slots: it is 0.3 mm away, the ears are 0.37 mm away"
    a, b = GEO['KEY']; y = GEO['RAIL_Y']-GEO['STEEL'][0]/2; t = along((a+b)/2); deep = END-GEO['GRIP']-.3; d = along(deep)
    pull = Model([['cover_R']], dict(ear=lambda c, n, w: (abs(c[:, 1]) > y) & (n@t < -.7) & (abs(radius(c)-GEO['steel']) < 1.2), seat=lambda c, n, w: np.hypot(c[:, 1], below(c, GEO['BOSS'])) < 3.3), edge=1.1, eps=.03).press({'seat': 'xyz'}, {'ear': tuple(float(q) for q in 2*N*t)})
    push = Model([['shoulder_R']], dict(bottom=lambda c, n, w: (abs(below(c, deep)) < .2) & (n@d > .9) & (abs(radius(c)-GEO['steel']) < .9), hold=lambda c, n, w: below(c, 33) < 0), edge=2.6, eps=.06).press({'hold': 'xyz'}, {'bottom': tuple(float(-q) for q in 2*N*d)})
    for name, r in (('outwards', pull), ('inwards', push)): print(f'RESULT lock {name}: {100*r.peak:.0f} %'); print(r)
    r = pull if pull.peak > push.peak else push; r.save('band_lock', 'Pulling at the steel', f'We pulled each strip with {N:.0f} N, about the weight of {N/9.81:.0f} kg. The ears of the lid used {100*pull.peak:.0f} % of their strength; pushed inwards, the shoulder used {100*push.peak:.0f} %.', view=(-.5, .6, -.6))
if __name__ == '__main__': [globals()[n]() for n in [a for a in sys.argv[1:] if a not in ('opened', 'closed')] or ['stretch', 'small', 'large']]
