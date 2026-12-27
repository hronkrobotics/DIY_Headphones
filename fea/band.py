"""Stretching the headband.   python fea/band.py [name ...]      names: stretch heads rails far fine twist pocket
A quarter of the band is enough, because it is the same left and right, front and back."""
import sys; from solid import *
STEM = np.array([-.06975647, 0, .99756405]); MOUTH = np.array([82.19168, 0, 66.]); EAR = MOUTH-STEM*66/STEM[2]          # direction of the arm, lower end of the shoulder, point at ear height
front = lambda p: cut(p, (0, 0, 0), (0, 1, 0)); of = lambda w, *n: np.isin(w.astype(str), n); ALONG = np.array([-.63, 0, .777])                             # direction of the band where the rail enters the shoulder
def quarter(rail='rail_front', low=14., edge=(4, 3)):
    "shoulder, lid and a stiff bar instead of the arm in one piece; half a rail wedged into the pocket. low: the pull point sits this far below ear height (the arm is pulled out further than drawn)"
    P = EAR-STEM*low
    return Model([[front('shoulder_R'), front('cover_R'), front(rod(P, MOUTH+STEM*46, 5.1))], [cut(rail, (0, 0, 0), (1, 0, 0))]],
      dict(mid=lambda c, n, w: of(w, rail) & (c[:, 0] < .2) & (n[:, 0] < -.9), half=lambda c, n, w: ~of(w, rail) & (c[:, 1] < .1) & (n[:, 1] < -.9), pull=lambda c, n, w: of(w, 'rod') & (c[:, 2] < P[2]+1),
           tenon=lambda c, n, w: of(w, rail) & (c[:, 0] > 63) & (abs(n@ALONG) < .5), pocket=lambda c, n, w: of(w, 'shoulder_R', 'cover_R') & (c[:, 2] > 112) & (c[:, 1] > 9) & (abs(n@ALONG) < .5)), edge=edge)
HEADS = dict(small=(15.1, -2.), average=(22.5, 14.), wide=(28.8, 32.)); ON = 17.        # from cad/fit.py: the hinge moves out this much until the cushion lies on the head, the pull point sits lower than ear height (arm pulled out 12 / 28 / 46 mm, drawn 14). ON: putting on, the cups are pulled this much further apart
def pull(m, P, steps, watch=None):
    return m.press({'mid': 'xyz', 'half': 'y'}, {'pull': (10, 0, 0)}, contact=[('tenon', 'pocket', 500.)], large=True, steps=steps, watch=watch)
def worn(rows, head): "force, use and place of the ear when the headphones sit on this head"; q = [r[4] for r in rows]; return [float(np.interp(HEADS[head][0], q, [r[i] for r in rows])) for i in (1, 2, 0)]
def on(rows, head): "force and use while putting them on"; e = worn(rows, head)[2]+ON; return [float(np.interp(e, [r[0] for r in rows], [r[i] for r in rows])) for i in (1, 2)]
def curve(rail, head, edge=(4, 3), to=None):
    "rows of [ear moves out mm, force on a cup N, share of strength used, {piece: use}, hinge moves out mm] until the cups are as far apart as while putting on"
    low = HEADS[head][1]; m = quarter(rail, low, edge); k = m.V[:, 2] < (EAR-STEM*low)[2]+1; rows = [[0., 0., 0., {}, 0.]]; off = np.linalg.norm(np.cross(m.V-MOUTH, STEM), axis=1); pin = (abs(m.V[:, 2]-(43-low)) < 3) & (off < 5.3); assert pin.any()
    class Enough(Exception): pass
    def see(r, f):
        u = {n: p['use'] for n, p in r.parts.items() if n != 'rod'}; rows.append([round(float(r.u[k, 0].mean()), 1), round(20*f, 2), max(u.values()), u, round(float(r.u[pin, 0].mean()), 1)]); print(f'  {rail} {head}: ear out {rows[-1][0]} mm, hinge {rows[-1][4]} mm, {rows[-1][1]} N, use', u, {n: p['at'] for n, p in r.parts.items() if n != 'rod'}, flush=True)
        if (rows[-1][0] >= to if to else rows[-1][4] >= HEADS[head][0] and rows[-1][0] >= worn(rows, head)[2]+ON) or rows[-1][2] >= 1: raise Enough
    try: pull(m, low, [.05, .1, .15, .2, .25, .3, .4, .5, .6, .7, .8, .9, 1.], see)
    except Enough: pass
    return m, rows
CUPS = ('shell', 'face', 'baffle', 'foam')
def rest(m, r, low, upright=False, mirror=True):
    "arm and cups, only for the picture: they follow the end of the stiff bar. upright: the cup stays flat on the head, else it turns with the arm"
    P_ = pieces(); k = np.unique(m.nv[m.no == m.names.index('rod')]); a, b = m.V[k], m.V[k]+r.u[k]; ca, cb = a.mean(0), b.mean(0); U, _, W = np.linalg.svd((a-ca).T@(b-cb)); Q = W.T@np.diag([1, 1, np.sign(np.linalg.det(W.T@U.T))])@U.T
    go = lambda V: (V-ca)@Q.T+cb; ball = cup('R')@np.array([0, 43, 16, 1.])-STEM*low; out = []
    for n in ('arm_R', 'slide_ring_R', *(c+'_R' for c in CUPS)):
        V, F, _ = P_[n]; V = V-STEM*low; out.append((V+go(ball)-ball if upright and n[:-2] in CUPS else go(V), F))
    return out+[(V*[-1, 1, 1], F[:, ::-1]) for V, F in out]*mirror
def limit(rows): use = [r[2] for r in rows]; return float(np.interp(1., use, [r[0] for r in rows])) if use[-1] >= 1 else None
def shot(m, rows, head, N, key, title, text):
    f = N/20; last = [x[1]/20 for x in rows if x[1]/20 < f-.02]
    r = pull(m, HEADS[head][1], last[1:]+[f]); r.parts.pop('rod'); [r.parts[n].update(use=v[0], at=v[1]) for n, v in inner(m, r).items()]; r.peak = max(p['use'] for p in r.parts.values()); r.save(key, title, text, view=(.35, 1, .22), hide=('rod',), mirror='xy', extra=rest(m, r, HEADS[head][1], key == 'band_worn'), zoom=1.35); print(key, 'peak', r.peak); print(r)
def run(rail, head):
    "one rail on one head: curve, force and strength used while worn and while putting on"
    m, rows = curve(rail, head); a, b = worn(rows, head), on(rows, head); assert rows[-1][0] >= a[2]+ON-.5, 'the load steps end too early'
    print(f'RESULT {rail} {head}: worn {a[0]:.2f} N {100*a[1]:.0f} % (ear out {a[2]:.0f} mm), putting on {b[0]:.2f} N {100*b[1]:.0f} % (run ends at {rows[-1][0]} mm, {rows[-1][2]})', flush=True); return m, rows, a, b
def keep(name, rows):
    "the curve for the average head goes on the page: hinge moves out, force, use"
    f = ROOT/'fea/results/band_curve.json'; f.parent.mkdir(exist_ok=True); d = json.loads(f.read_text()) if f.exists() else {}; d[name] = [[r[4], r[1], round(r[2], 3)] for r in rows]; f.write_text(json.dumps(d))
def stretch():
    "normal rail on the average head"
    m, rows, a, b = run('rail_front', 'average'); keep('normal', rows)
    shot(m, rows, 'average', a[0], 'band_worn', 'Headband on an average head', f'We spread the band as far as an average head does. Each cup presses with about {a[0]:.1f} N and the plastic uses {100*a[1]:.0f} % of its strength.')
def heads():
    "normal rail on a small and on a wide head"
    run('rail_front', 'small'); m, rows, a, b = run('rail_front', 'wide'); (ROOT/'cad/out/t_band_wide.json').write_text(json.dumps(rows))
    shot(m, rows, 'wide', b[0], 'band_open', 'Putting it on a wide head', f'We pulled the cups as far apart as it takes to put them on a wide head. The plastic uses {100*b[1]:.0f} % of its strength.')
def rails():
    "the softer and the firmer rail on the average head"
    for name in ('soft', 'firm'): keep(name, run('rail_front_'+name, 'average')[1])
def far():
    "how far the normal band can be opened before the plastic starts to bend for good"
    rows = curve('rail_front', 'average', to=1000.)[1]; print(f'RESULT far: 100 % at {limit(rows)} mm per cup (last step {rows[-1][:3]})', flush=True)
def fine():
    "the worst stretching case (firm rail, wide head) with the usual and with a finer mesh"
    for edge in ((4, 3), (2.8, 2.1)):
        rows = curve('rail_front_firm', 'wide', edge)[1]; a, b = worn(rows, 'wide'), on(rows, 'wide')
        print(f'RESULT edge {edge}: firm wide worn {a[0]:.2f} N {100*a[1]:.0f} %, putting on {b[0]:.2f} N {100*b[1]:.0f} %', rows[-1][3], flush=True)
def line():
    "middle line of the band, read from cad/band.py and cad/params.py: point and direction at a distance s from the lower end of the right shoulder, and params"
    import math; sys.path.insert(0, str(ROOT/'cad')); import params; src = (ROOT/'cad/band.py').read_text(); g = dict(vars(params), np=np, math=math)
    exec(src[src.index('\nXB ='):src.index('\n', src.index('\nLINE =')+1)], g)
    at = lambda s: np.array([np.interp(s, g['S'], g['LINE'][:, i]) for i in range(3)])
    return at, lambda s: (at(s+.5)-at(s-.5))/np.linalg.norm(at(s+.5)-at(s-.5)), params
def inner(m, r, x=6.):
    "highest use of every rail away from the clamped middle of the band, where the clamp itself makes a false peak"
    P = m.V[m.nv]; out = {}
    for i, n in enumerate(m.names):
        if n.startswith('rail'):
            k = np.flatnonzero((m.no == i) & (P[:, 0] > x)); o = k[np.argsort(-r.use[k])]; j = o[min(np.searchsorted(np.cumsum(m.nw[o]), .5), len(o)-1)]; out[n] = (round(float(r.use[j]), 3), P[j].round(1).tolist())
    return out
def twist(edge=(4, 3, 3)):
    "one cup grabbed and turned: the lower end of the arm is pushed to the front with up to 12 N, until the plastic is near its limit"
    low = 14.; P = EAR-STEM*low
    m = Model([['shoulder_R', 'cover_R', rod(P, MOUTH+STEM*46, 5.1)], [cut('rail_front', (0, 0, 0), (1, 0, 0))], [cut('rail_back', (0, 0, 0), (1, 0, 0))]],
      dict(mid=lambda c, n, w: (c[:, 0] < .2) & (n[:, 0] < -.9), push=lambda c, n, w: of(w, 'rod') & (c[:, 2] < P[2]+1),
           tenon=lambda c, n, w: of(w, 'rail_front', 'rail_back') & (c[:, 0] > 63) & (abs(n@ALONG) < .5), pocket=lambda c, n, w: of(w, 'shoulder_R', 'cover_R') & (c[:, 2] > 112) & (abs(c[:, 1]) > 9) & (abs(n@ALONG) < .5)), edge=edge)
    rows = [(0., 0., 0.)]; last = []
    class Enough(Exception): pass
    def see(r, f):
        r.parts.pop('rod'); [r.parts[n].update(use=v[0], at=v[1]) for n, v in inner(m, r).items()]; r.peak = max(p['use'] for p in r.parts.values()); rows.append((round(float(r.u[m.V[:, 2] < P[2]+1, 1].mean()), 1), round(20*f, 2), r.peak)); last[:] = [r]
        print(f'  twist: moved {rows[-1][0]} mm, {rows[-1][1]} N, use', {n: p['use'] for n, p in r.parts.items()}, {n: p['at'] for n, p in r.parts.items()}, flush=True)
        if r.peak >= .9: raise Enough
    try: m.press({'mid': 'xyz'}, {'push': (0, 20, 0)}, contact=[('tenon', 'pocket', 500.)], large=True, steps=[.08, .16, .24, .32, .4, .48, .56], watch=see)
    except Enough: pass
    r = last[0]; go, N, use = rows[-1]
    if use > .9: go, N = (float(np.interp(.9, [q[2] for q in rows], [q[i] for q in rows])) for i in (0, 1))
    print(f'RESULT twist: {go:.0f} mm at {N:.1f} N, use {100*min(use, .9):.0f} %'); print(r)
    r.save('band_twist', 'Twisting one cup', f'We grabbed one cup and turned it to the front. The band is very willing to twist: the cup moves {go:.0f} mm with only {abs(N):.0f} N before the plastic gets near its limit.', view=(.45, 1, .35), hide=('rod',), zoom=1.35,
      extra=rest(m, r, low, mirror=False)+[pieces()[n][:2] for n in ('shoulder_L', 'cover_L', 'arm_L', *(c+'_L' for c in CUPS))]+[cut(n, (0, 0, 0), (-1, 0, 0))[:2] for n in ('rail_front', 'rail_back')])
def pocket(edge=(3.5, 2.)):
    "end of one rail lying loose in its pocket, rail cut 40 mm outside the shoulder and pressed down there, bent as much as on a wide head while putting it on"
    at, along, q = line(); C, t, E = at(q.END+40), along(q.END+40), at(q.END); low = HEADS['wide'][1]
    rows = json.load(open(ROOT/'cad/out/t_band_wide.json')) if (ROOT/'cad/out/t_band_wide.json').exists() else curve('rail_front', 'wide')[1]
    F = on(rows, 'wide')[0]/2; want = F*(E[2]-(EAR-STEM*low)[2]); tz = along(q.END-7)
    m = Model([[front('shoulder_R'), front('cover_R')], [cut('rail_front', C, -t)]],
      dict(hold=lambda c, n, w: of(w, 'shoulder_R') & (c[:, 2] < at(35)[2]), half=lambda c, n, w: ~of(w, 'rail_front') & (c[:, 1] < .1) & (n[:, 1] < -.9), end=lambda c, n, w: of(w, 'rail_front') & (abs((c-C)@t) < 3) & (n[:, 2] > .8),
           tenon=lambda c, n, w: of(w, 'rail_front') & ((c-E)@along(q.END) < 1) & (abs(n@tz) < .5), pocket=lambda c, n, w: of(w, 'shoulder_R', 'cover_R') & (c[:, 2] > at(q.RAIL_IN-3)[2]) & (c[:, 1] > 9) & (abs(n@tz) < .5)), edge=edge, eps=.03)
    d = 2.5
    for i, (bond, tol, steps) in enumerate(((.02, 5e-3, [.25, .5, .75, 1.]), (.02, 5e-3, [.1, .2, .3, .45, .6, .8, 1.]), (.2, 1e-2, [.1, .2, .3, .45, .6, .8, 1.]))):
        try: r = m.press({'hold': 'xyz', 'half': 'y'}, move={'end': (None, None, -d)}, contact=[('tenon', 'pocket', bond)], steps=steps, tol=tol)
        except RuntimeError as e: print('  try', i, e, flush=True); continue
        f = np.array(r.force['end']); M = abs(np.cross(C-E, f)[1]); print(f'  try {i}: end moved {d:.2f} mm, force {f.round(2)} N, bending at the exit {M:.0f} Nmm, wanted {want:.0f}', flush=True)
        k = want/M; r.use = r.use*k; [q_.update(use=round(q_['use']*k, 3), moves=round(q_['moves']*k, 2)) for q_ in r.parts.values()]; r.peak = max(q_['use'] for q_ in r.parts.values()); break       # nearly linear: scaled to the wanted bending
    slack = .2/(q.END-q.RAIL_IN); play = slack*(E[2]-(EAR-STEM*14)[2])
    print(f'RESULT pocket: rail can tilt {np.degrees(slack):.2f} deg, {play:.1f} mm at the cup'); print(r)
    r.save('band_pocket', 'The rail in its pocket', f'We let the end of a rail lie loose in its pocket with the real small gaps and bent it as far as when putting it on. The pocket walls used {100*max(r.parts[n]['use'] for n in ('shoulder_R', 'cover_R')):.0f} % of their strength, and the gaps let each cup wobble by about {play:.0f} mm.', view=(.3, 1, .2))
if __name__ == '__main__': [globals()[n]() for n in sys.argv[1:] or ['stretch', 'heads', 'rails']]
