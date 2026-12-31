"""Everyday loads on the cups.   python fea/cup.py <name> [name ...] [fine]      names: thumb button usb bag cushion screw
thumb: 50 N on the outer plate.  button: 30 N on the middle button, 40 N on the power switch.  usb: plug pushed in (40 N) and bent sideways and up (20 N).
bag: 300 N on a cup lying on its cushion.  cushion: cushion pulled off with 60 N.  screw: one baffle screw tightened with 300 N.
fine: elements 0.7 times as big, to check the peak; nothing is saved then."""
import sys, math, numpy as np
from solid import *
sys.path.insert(0, str(ROOT/'cad')); from params import *; from solid import STEEL            # params has a STEEL of its own: the size of the strip
FINE = 'fine' in sys.argv; K = .7 if FINE else 1.
class Cup:
    "surfaces and directions in the cup frame: x to the front, y up, z away from the head"
    def __init__(s, side): s.s = side; s.C = cup(side); s.R, s.o = s.C[:, :3], s.C[:, 3]
    def at(s, p): return s.R@np.array(p, float)+s.o
    def d(s, v): return s.R@np.array(v, float)
    def face(s, who, f): return lambda c, n, w: (w == who) & f((c-s.o)@s.R, n@s.R)
def show(r, c, label):
    print(f'--- {label}{" (fine)" if FINE else ""}: highest {100*r.peak:.0f} %, held with {np.round(sum(np.array(v) for v in r.force.values()), 1)} N', flush=True)
    for n, p in r.parts.items(): print(f'  {n:13s}{100*p["use"]:4.0f} % at {((np.array(p["at"])-c.o)@c.R).round(1).tolist()} al/ac/sh {list(p["MPa"].values())} moves {p["moves"]}')
def save(r, c, key, title, text, view, up=(0, 1, 0), scale=5, hide=()):
    if not FINE: r.save(key, title, text, view=tuple(c.d(view)), up=tuple(c.d(up)), scale=scale, hide=hide, size=(900, 660))
def rim(c): return c.face(f'shell_{c.s}', lambda p, n: (p[:, 2] < PLATE+.15) & (n[:, 2] < -.9))
def solve(m, fixed, F, rest=None, up=None):
    "one linear solution with nodal forces F (dofs). rest: points that only press onto a support and may lift off, up: the direction away from the support"
    import pypardiso
    fes = m._space({k: 'xyz' for k in fixed}, {}); u, v = fes.TnT(); K = ng.BilinearForm(fes, symmetric=False); K += ng.InnerProduct(m.CC*m.strain(u), m.strain(v))*ng.dx
    with ng.TaskManager(): K.Assemble()
    i, j, x = K.mat.COO(); K = sp.csr_matrix((np.array(x), (np.array(i), np.array(j))), shape=(fes.ndof,)*2); free = np.flatnonzero(np.array(list(fes.FreeDofs()), bool)); n1 = fes.ndof//3; U = np.zeros(fes.ndof); k = 0
    if rest is not None:
        q, area = rest; on = np.ones(len(q), bool); at = np.stack([q+n1*i for i in range(3)], 1); k = 500*area; side = np.linalg.svd(up[None])[2][1:]
    for it in range(40):
        A = K
        if rest is not None:
            B = k[:, None, None]*(on[:, None, None]*np.outer(up, up)+2e-5*side.T@side); A = K+sp.csr_matrix((B.ravel(), (np.repeat(at, 3, 1).ravel(), np.tile(at, 3).ravel())), shape=K.shape)
        U[free] = pypardiso.spsolve(A[free][:, free].tocsr(), F[free])
        if rest is None: break
        new = U[at]@up < 0
        if (new == on).all(): break
        on = new
    g = ng.GridFunction(fes); g.vec.FV().NumPy()[:] = U; r = Result(m, g, False); r.force = {}
    if rest is not None: r.push = (k*on*-(U[at]@up))[:, None]*up; r.points = m.V[q]; r.force = dict(ledge=r.push.sum(0))
    return r
def plate(c, spot, F, bodies, fixed, edge, extra=()):
    "F N on a spot of the outer plate, which only rests on the ledge of the shell. Then the same forces press on the ledge of the shell"
    at = lambda p: abs(p[:, 2]-(Z_FACE-FACE_T)) < .15; who = f'face_{c.s}'
    z = (Z_FACE-8)/38; q_ = (1-z*z)**(1/3.6); a, b, k = 42*q_-FACE_RIM-1.6, 52*q_**.55-FACE_RIM-1.6, 2.5+.5*(1-q_)                        # inner edge of the ledge, as in cad/made.py
    m = Model([[who, *extra]], dict(under=c.face(who, lambda p, n: at(p) & (n[:, 2] < -.9) & ((np.abs(p[:, 0]/a)**k+np.abs(p[:, 1]/b)**k)**(1/k) > .99)), spot=c.face(who, spot)), edge=edge*.75, eps=.1); n1 = m._space({}, {}).ndof//3
    q, inv = np.unique(m.F[m.tag == 'under'], return_inverse=True); T = m.V[m.F[m.tag == 'under']]; A = np.linalg.norm(np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]), axis=1)/2; area = np.bincount(inv.ravel(), np.repeat(A/3, 3))
    fes = m._space({}, {}); v = fes.TestFunction(); f = ng.LinearForm(fes); f += ng.InnerProduct(ng.CF(tuple(float(t) for t in c.d((0, 0, -F))))/m.area['spot'], v)*ng.ds('spot'); f.Assemble()
    r = solve(m, [], np.array(f.vec.FV().NumPy()), (q, area), c.d((0, 0, 1)))
    s = Model([bodies], dict(fixed, ledge=c.face(f'shell_{c.s}', lambda p, n: at(p) & (n[:, 2] > .9))), edge=edge, eps=.1); w = np.unique(s.F[s.tag == 'ledge']); j = w[cKDTree(s.V[w]).query(r.points)[1]]; near = cKDTree(s.V[w]).query_ball_point(r.points, 3.); ns = s._space({}, {}).ndof//3; G_ = np.zeros(3*ns)
    for k_, n in enumerate(near):                                                                       # spread over 3 mm: the plate does not rest on single points
        to = w[n] if len(n) else j[k_:k_+1]
        for i in range(3): np.add.at(G_, to+ns*i, -r.push[k_, i]/len(to))
    return r, solve(s, list(fixed), G_)
def join(r, t):
    "both results in one: the picture shows the outer plate"
    r.parts.update(t.parts); r.peak = max(p['use'] for p in r.parts.values()); return r
def thumb():
    c = Cup('R'); r, t = plate(c, lambda p, n: (np.hypot(p[:, 0], p[:, 1]) < 7.5) & (n[:, 2] > .9) & (p[:, 2] > Z_FACE-.6), 50, ['shell_R'], dict(rim=rim(c)), 4*K); r = join(r, t); show(r, c, 'thumb 50 N')
    save(r, c, 'cup_thumb', 'A firm thumb on the outer plate', f'We pressed with 5 kg in the middle of the outer plate. It moves {r.parts["face_R"]["moves"]:.1f} mm and uses {100*r.peak:.0f} % of its strength.', (.5, .5, 1))
def button():
    out = []
    for side_, F, what in (('R', 30, 'middle button'), ('L', 40, 'power switch')):
        c = Cup(side_); ring = lambda p, n: (n[:, 1] < -.95) & (np.hypot(p[:, 0], p[:, 2]-Z_BTN) > BTN_HOLE/2+.02) & (np.hypot(p[:, 0], p[:, 2]-Z_BTN) < 7.3) & (p[:, 1] < -40)
        m = Model([[f'shell_{side_}', f'face_{side_}']], dict(rim=rim(c), seat=c.face(f'shell_{side_}', ring)), edge=4*K, eps=.1)
        r = m.press(dict(rim='xyz'), dict(seat=c.d((0, F, 0)))); show(r, c, f'{what} {F} N'); out.append((r, c))
    r, c = max(out, key=lambda q: q[0].peak); move = max(q[0].parts[f'shell_{q[1].s}']['moves'] for q in out)
    save(r, c, 'cup_button', 'Pressing the buttons hard', f'We pushed a button with 3 kg and the power switch with 4 kg. The wall moves at most {move:.1f} mm and uses {100*r.peak:.0f} % of its strength.', (.3, -1, .5), up=(0, 0, 1))
def usb():
    c = Cup('L'); P = pieces()
    a = math.radians(244); r_ = (1-((Z_BTN-8)/38)**2)**(1/3.6); A_, B_, N_ = 42*r_, 52*r_**.55, 2.5+.5*(1-r_); q = (abs(math.cos(a)/A_)**N_+abs(math.sin(a)/B_)**N_)**(-1/N_); x, y = q*math.cos(a), q*math.sin(a)       # USB_AT as in cad/made.py and shapes.py
    g = np.array([math.copysign(abs(x/A_)**(N_-1)/A_, x), math.copysign(abs(y/B_)**(N_-1)/B_, y)]); v = -g/np.linalg.norm(g); o = np.array([x+.7*v[0], y+.7*v[1], Z_BTN]); U = np.array([[-v[1], v[0], 0], [0, 0, 1], [v[0], v[1], 0]])       # rows: along the wall, up to the face plate, into the cup
    D = lambda d: c.d(np.array(d, float)@U)
    W = lambda p: c.at(o+np.array(p, float)@U); loc = lambda p: ((p-c.o)@c.R-o)@U.T
    def face(who, f): return lambda p, n, w: (w == who) & f(loc(p), (n@c.R)@U.T)
    shell = cut(cut('shell_L', c.at((0, -14, 0)), c.d((0, -1, 0))), c.at((6, 0, 0)), c.d((-1, 0, 0)))                                  # only the corner of the wall around the socket
    plug = rod(W((0, 0, -10.4)), W((0, 0, 3.2)), 1.6, 24); board = shift('charger_L', D((0, 0, .3)))                                   # board against the stop of the holder, clear of the wall
    m = Model([[shell, 'usb_tray_L', 'tray_screw_L', board, plug]], dict(
        held=lambda p, n, w: (w == 'shell_L') & (((abs((p-c.o)@c.R[:, 1]+14) < .15) & (abs(n@c.R[:, 1]) > .9)) | ((abs((p-c.o)@c.R[:, 0]-6) < .15) & (abs(n@c.R[:, 0]) > .9))),
        tip=face('rod', lambda p, n: p[:, 2] < -10.2),
        sock=lambda p, n, w: np.isin(w.astype(str), ['charger_L', 'rod']) & (loc(p)[:, 2] > 1.) & (loc(p)[:, 2] < 2.6) & (abs(loc(p)[:, 1]) < 1.8) & (abs((n@c.R)@U[2]) < .5), hole=face('shell_L', lambda p, n: (abs(p[:, 0]) < 5.1) & (abs(p[:, 1]) < 2.2) & (p[:, 2] > .9) & (p[:, 2] < 2.6) & (abs(n[:, 2]) < .5))), edge=2.5*K, eps=.08, mats=dict(charger_L=STEEL))
    near = lambda who, z0, z1, rx, ry: np.unique(m.nv[(m.no == m.names.index(who))&(lambda l: (l[:, 2] > z0) & (l[:, 2] < z1) & (abs(l[:, 0]) < rx) & (abs(l[:, 1]) < ry))(loc(m.V[m.nv]))])
    S, H = near('charger_L', 1.6, 3., 4.7, 1.8), near('shell_L', .9, 2.6, 5.2, 2.3)
    def run(loads, label): r = m.press(dict(held='xyz'), {k: D(f) for k, f in loads.items()}); show(r, c, label); return r
    res = [('pushed in 40 N, holder alone', run(dict(tip=(0, 0, 40)), 'push in 40 N'))]
    for i, name in enumerate(('sideways', 'up')):
        e = np.eye(3)[i]; gap = lambda r: float((r.u[S].mean(0)-r.u[H].mean(0))@D(e))
        free = run(dict(tip=20*e), f'{name} 20 N, wall not touched'); unit = run(dict(sock=-10*e, hole=10*e), f'{name}: 10 N between socket and wall')
        R = max(0., (gap(free)-.2)/-gap(unit))*10; print(f'  {name}: socket moves {gap(free):.2f} mm in the opening; wall takes {R:.0f} N')
        both = run(dict(tip=20*e, sock=-R*e, hole=R*e), f'{name} 20 N with the wall') if R > 0 else free; res.append((name, both)); res.append((name+', holder alone', free))
    real = [q for q in res if 'alone' not in q[0] or q[0].startswith('pushed')]; name, r = max(real, key=lambda q: q[1].peak); print('worst:', name)
    r.peak = max(r.parts[n]['use'] for n in ('shell_L', 'usb_tray_L'))                                           # the board and the stand-in plug are not judged
    save(r, c, 'cup_usb', 'Rough handling of the charging plug', f'We pushed the plug in with 4 kg and bent it sideways and up with 2 kg. The plug holder and the wall around it move at most {r.parts["usb_tray_L"]["moves"]:.1f} mm and use at most {100*max(r.parts["shell_L"]["use"], r.parts["usb_tray_L"]["use"]):.0f} % of their strength.', (-v[1]*.3-v[0], v[0]*.3-v[1], .5), up=(0, 0, 1), hide=())
def bag():
    c = Cup('R'); r, t = plate(c, lambda p, n: (abs(p[:, 0]) < 20) & (abs(p[:, 1]) < 20) & (n[:, 2] > .9) & (p[:, 2] > Z_FACE-.6), 300, ['shell_R', 'baffle_R'], dict(seat=c.face('baffle_R', lambda p, n: (abs(p[:, 2]) < .12) & (n[:, 2] < -.9))), 4*K); r = join(r, t); show(r, c, 'bag 300 N')
    save(r, c, 'cup_bag', 'Something heavy on top in a bag', f'We laid 30 kg on one cup resting on its cushion. The plate sinks {r.parts["face_R"]["moves"]:.1f} mm and the most loaded spot uses {100*r.peak:.0f} % of its strength.', (.5, .5, 1))
def cushion():
    c = Cup('R')
    def boss(d): t = math.radians(d); q = (abs(math.cos(t)/33)**N+abs(math.sin(t)/43)**N)**(-1/N); return np.array([q*math.cos(t), q*math.sin(t)])
    B_ = [boss(d) for d in (62, 118, 204, 232, 308, 336)]; dist = lambda p: np.min([np.linalg.norm(p[:, :2]-b, axis=1) for b in B_], axis=0)
    Q = json.loads((OUT/'geo.json').read_text())['magnets']; near = lambda p: np.min([np.hypot(p[:, 0]-x, p[:, 1]-y) for x, y in Q], axis=0)          # the glue under the magnets pulls on the sloped bottoms of the holes
    m = Model([['baffle_R']], dict(screws=c.face('baffle_R', lambda p, n: (dist(p) < 3.35) & (p[:, 2] > 0) & (p[:, 2] < 1.75) & (n[:, 2] < -.3)),
        floor=c.face('baffle_R', lambda p, n: (near(p) < 2.7) & (p[:, 2] > MAG_IN-.02) & (p[:, 2] < MAG_IN+2) & (n[:, 2] < -.5))), edge=2.5*K, eps=.05)
    r = m.press(dict(screws='xyz'), dict(floor=c.d((0, 0, -60)))); show(r, c, 'cushion 60 N')
    save(r, c, 'cup_cushion', 'Pulling the cushion off', f'We pulled on the magnets in their pockets with 6 kg, held only by the six screws. The ring bends {r.parts["baffle_R"]["moves"]:.2f} mm and uses {100*r.peak:.0f} % of its strength.', (.5, .5, -1), scale=10)
def screw():
    c = Cup('R'); t = math.radians(62); q = (abs(math.cos(t)/33)**N+abs(math.sin(t)/43)**N)**(-1/N); x, y = q*math.cos(t), q*math.sin(t); H = 9.
    def block(name):
        p = name
        for i, s in ((0, 1), (0, -1), (1, 1), (1, -1)): at = np.array([x, y, 0.]); at[i] += s*H; k = np.zeros(3); k[i] = -s; p = cut(p, c.at(at), c.d(k))
        return p
    def held(p, n, w):
        l, m_ = (p-c.o)@c.R-(x, y, 0), n@c.R; return ((abs(abs(l[:, 0])-H) < .12) & (abs(m_[:, 0]) > .9)) | ((abs(abs(l[:, 1])-H) < .12) & (abs(m_[:, 1]) > .9))
    r_ = lambda p: np.hypot(p[:, 0]-x, p[:, 1]-y)
    m = Model([[block('shell_R'), block('baffle_R')]], dict(held=held, head=c.face('baffle_R', lambda p, n: (r_(p) < 3.35) & (p[:, 2] > 0) & (p[:, 2] < 1.75) & (n[:, 2] < -.3)),
        insert=c.face('shell_R', lambda p, n: (r_(p) < INS/2+.15) & (p[:, 2] > PLATE+.05) & (p[:, 2] < PLATE+4.7) & (abs(n[:, 2]) < .3))), edge=1.6*K, eps=.05)
    r = m.press(dict(held='xyz'), dict(head=c.d((0, 0, 300)), insert=c.d((0, 0, -300)))); show(r, c, 'screw 300 N')
    save(r, c, 'cup_screw', 'A screw done up tight', f'We let one screw clamp the back plate to its post with 30 kg. The post and the hole for the screw head use at most {100*r.peak:.0f} % of their strength.', (-x, -y, -40), scale=10)
if __name__ == '__main__': [globals()[n]() for n in sys.argv[1:] if n != 'fine']
