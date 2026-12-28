"""Cables: finds a way for every wire through the free space of the cups, and checks clearance, bends and slack.   python cad/wires.py"""
import json, os, sys, time, hashlib, numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from parts import *
from fit import OUT as REACH_OUT, SHOW, HALF, S2
import soft
VOX = .5
def points(T, step=.6):
    "points on a set of triangles, never further apart than the step"
    out = []
    while len(T):
        e = np.stack([np.linalg.norm(T[:, i]-T[:, (i+1) % 3], axis=1) for i in range(3)], 1); k = e.argmax(1); big = e.max(1) > step; out += [T[~big].mean(1), T[~big].reshape(-1, 3)]
        T, k = T[big], k[big]; i = np.arange(len(T)); a, b, c = T[i, k], T[i, (k+1) % 3], T[i, (k+2) % 3]; m = (a+b)/2; T = np.concatenate([np.stack([a, m, c], 1), np.stack([m, b, c], 1)])
    return np.vstack(out)
def matrix(loc): t = loc.wrapped.Transformation(); return np.array([[t.Value(r, c) for c in range(1, 5)] for r in range(1, 4)])
def surface(c, skip=()):
    "sample points on every part of a cup, in the cup frame: {copy: points}. The points of a part are kept until the part changes"
    back = CUP[c].inverse(); out = {}; P = None
    for name, p, loc, k in layout():
        if k != c or p in ('foam', 'frame', 'magnets', 'basket', 'slide_ring') or p in skip or p.startswith('cable_'): continue
        f = CACHE/f'{p}+cloud+{stamp(p)}.npy'
        if not f.exists():
            P = P or build(True, False); V, F, _ = soft.tess(Compound(children=[s for v in P[p].values() for s in v.solids()]), .12, .35)
            t = CACHE/f'{p}+cloud+{os.getpid()}.tmp.npy'; np.save(t, np.unique(np.round(points(V[F])/.12).astype('i4'), axis=0)*.12)
            try: os.replace(t, f)
            except PermissionError: t.unlink()                                    # another process has just written the same file
        M = matrix(back*loc); out[name[:-2]] = np.load(f)@M[:, :3].T+M[:, 3]
    return out
class Space:
    "distance to the nearest part for every point of the cup, negative inside a part"
    def __init__(s, clouds, lo=(-45, -55, -4), hi=(45, 58, 43), seed=(-31, 24, 20)):
        s.lo = np.array(lo, float); n = ((np.array(hi)-s.lo)/VOX).astype(int)+1; hard = np.zeros(n, bool)
        for q in clouds.values(): i = np.round((q-s.lo)/VOX).astype(int); i = i[((i >= 0) & (i < n)).all(1)]; hard[tuple(i.T)] = True
        X, Y = np.meshgrid(s.lo[0]+VOX*np.arange(n[0]), s.lo[1]+VOX*np.arange(n[1]), indexing='ij')
        for k in range(n[2]):                                                                         # nothing outside the shell counts as free
            z = s.lo[2]+VOX*k; a, b, m = dome_at(min(max(z, Z_LIP), Z_FACE), 1.2); hard[:, :, k] |= (abs(X/a)**m+abs(Y/b)**m > 1) | (z < 0) | (z > Z_FACE)
        lab, _ = ndimage.label(~hard); s.free = lab == lab[tuple(np.round((np.array(seed)-s.lo)/VOX).astype(int))]
        s.d = ((ndimage.distance_transform_edt(s.free)-ndimage.distance_transform_edt(~s.free))*VOX).astype('f4'); s.g = np.stack(np.gradient(ndimage.gaussian_filter(s.d, .8), VOX)).astype('f4')
    def __call__(s, P):
        q = np.clip(((P-s.lo)/VOX).T, 0, np.array(s.d.shape)[:, None]-1.001); i = q.astype(int); f = q-i; d = 0; g = 0
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1): w = np.abs(1-a-f[0])*np.abs(1-b-f[1])*np.abs(1-c-f[2]); j = (i[0]+a, i[1]+b, i[2]+c); d = d+w*s.d[j]; g = g+w*s.g[:, j[0], j[1], j[2]]
        return d, (g/(np.linalg.norm(g, axis=0)+1e-6)).T
def length(P): return np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
def bend(P):
    "smallest bend radius"
    a, b = P[1:-1]-P[:-2], P[2:]-P[1:-1]; c = np.linalg.norm(np.cross(a, b), axis=1); m = 2*c/(np.linalg.norm(a, axis=1)*np.linalg.norm(b, axis=1)*np.linalg.norm(P[2:]-P[:-2], axis=1)+1e-9); return 1/max(m.max(), 1e-6)
def relax(cables, S, steps=4000, gap=.4, pull=.03, stiff=.7, dt=.13):
    """cables: list of dict(P=points, r=radius, L=length or None, group, rb=radius of the bundle, free=points at both ends that are not bundled). The first two and last two points stay.
    With L a wire keeps that length, without it pulls itself short. Elastic rods with damping: they bend as gently as they can, push each other and the parts away, and the wires of one cable stay together"""
    n = [len(c['P']) for c in cables]; o = np.r_[0, np.cumsum(n)]; X = np.vstack([c['P'] for c in cables]).astype(float); own = np.repeat(np.arange(len(n)), n); V = np.zeros_like(X); hold = np.zeros(len(X), bool)
    R = np.concatenate([np.full(k, c['r']) for c, k in zip(cables, n)]); Rw = R.copy(); grp = np.repeat([c.get('group', -1-i) for i, c in enumerate(cables)], n); arc = np.concatenate([np.arange(k) for k in n])
    for c, a, b in zip(cables, o[:-1], o[1:]):
        hold[[a, a+1, b-2, b-1]] = True
        if c.get('jacket'): f = c['free']; R[a+f:b-f] = c['jacket']
    tight = np.repeat([c.get('tight', 2.) for c in cables], n); first = np.zeros(len(X), bool); first[o[1:]-1] = True; L = np.repeat([c.get('L') or 0 for c in cables], n); h = L/np.repeat(np.array(n)-1, n); fix = L > 0; e0 = ~first[:-1]; mid = np.zeros(len(X), bool); mid[1:-1] = (own[2:] == own[:-2]); mi = np.where(mid)[0]
    G = {}
    for i, c in enumerate(cables):
        if 'group' in c: G.setdefault(c['group'], []).append(i)
    G = [(np.array([np.arange(o[i], o[i+1]) for i in g]), cables[g[0]]) for g in G.values() if len(g) > 1]; reach = 2*R.max()+.15; pr = None
    for it in range(steps):
        F = np.zeros_like(X); e = np.diff(X, axis=0); l = np.linalg.norm(e, axis=1)+1e-9; cnt = np.maximum(1, np.array(n)-1); mean = np.array([l[a:b-1].mean() for a, b in zip(o[:-1], o[1:])])[own][:-1]
        t = np.where(fix[:-1], 4*(l-h[:-1]), pull+.5*(l-mean))*e0; t = (t/l)[:, None]*e; F[:-1] += t; F[1:] -= t
        k = X[mi+1]-2*X[mi]+X[mi-1]; c = np.linalg.norm(k, axis=1, keepdims=True)/(l[mi][:, None]*l[mi-1][:, None]); k = stiff*k*(1+np.minimum(4, 5*np.maximum(0, c*tight[mi][:, None]-1))); np.add.at(F, mi-1, -k); F[mi] += 2*k; np.add.at(F, mi+1, -k)
        d, g = S(X); F += (5*np.maximum(0, R+gap-d))[:, None]*g
        if it % 4 == 0: pr = cKDTree(X).query_pairs(reach+.6, output_type='ndarray'); i, j = pr.T; m = (own[i] != own[j]) | (abs(arc[i]-arc[j]) > 7); i, j = i[m], j[m]; same = grp[i] == grp[j]; need = np.where(same, Rw[i]+Rw[j], R[i]+R[j]+.1)
        if len(i): u = X[i]-X[j]; l = np.linalg.norm(u, axis=1)+1e-6; f = (6*np.maximum(0, need-l)/l)[:, None]*u; np.add.at(F, i, f); np.add.at(F, j, -f)
        for q, c in G:
            Y = X[q]; v = Y-Y.mean(0); l = np.linalg.norm(v, axis=2, keepdims=True)+1e-9; f = -.3*np.maximum(0, l-c['rb'])*v/l; w = np.clip((np.minimum(np.arange(q.shape[1]), np.arange(q.shape[1])[::-1])-c['free'])/4, 0, 1); F[q] += f*w[None, :, None]
        F[hold] = 0; f = np.linalg.norm(F, axis=1, keepdims=True); F *= np.minimum(1, 2/(f+1e-9)); V = .9*V+dt*F; X = X+dt*V
        if it > 600 and it % 50 == 0 and np.abs(V).max() < 1.5e-3: break
    return [X[a:b] for a, b in zip(o[:-1], o[1:])], it
# --- where every wire starts and ends, in the cup frame ------------------------------------------------
AWAY = 6.0                                                                  # length of the fan where the wires of a cable spread to their pads
def at(loc, *v): p = (loc*Pos(*v)).position; return np.array([p.X, p.Y, p.Z])
def to(loc, *v): return at(loc, *v)-at(loc, 0, 0, 0)
def tube_end(lean=LEAN, back=0.): f = Pos(0, PIN_Y, PIN_Z)*Rot(-lean, 0, 0); return at(f, 0, made.TUBE_END-1.9+back, 0), to(f, 0, -1, 0)
def pins(c, name, end):
    "the wires at one end of a plug: end -1 or 1"
    w, d, l = dict(plug4=PLUG4, plug2=PLUG2, plugm=PLUGM)[name]; n, q = dict(plug4=(4, 2.0), plug2=(2, 2.0), plugm=(2, 1.25))[name]; f = PLUGS[c][name]
    return [(at(f, end*(l/2-1.2), q*(i-(n-1)/2), 0), to(f, end, 0, 0)) for i in range(n)]
def hole(row, end): x = end*(AB[0]/2-1.29-(2.54 if end < 0 else 0)); f = made.AUDIO_AT.location; return at(f, x, row, AB[2]), to(f, 0, 0, 1)
def xh(k): f = BOARD*Pos(*made.bought_xh[k], BT_T); return [(at(f, 2.54*(i-1), 0, XH_UP-1.5), to(f, 0, 0, 1)) for i in range(3)]
def tab(c, k): a = math.radians(TABS[c]); return np.array([18.8*math.cos(a)-k*2.4*math.sin(a), DR_Y+18.8*math.sin(a)+k*2.4*math.cos(a), Z_SEAT+DR_FRAME+.9]), np.array([0, 0, 1.])
def btn(d, k, turn=1): f = made.BTN_AT[d].location*Rot(0, 0, 0 if turn > 0 else 180); return at(f, 1.1*k, 1.6, 11.6), to(f, 0, 1, 0)
def pad(i, back=0.): f = made.USB_AT.location*Pos(0, 2.8, 2.3)*Rot(90, 0, 0); return at(f, bought.CHG_PADS[i], CHG[1]-1.2-back, CHG[2]), to(f, 0, 0, 1)
def lug(i, k=0., d=None): f = made.BTN_AT[270].location*Rot(0, 0, 45+90*i); return at(f, 5.4, k, SW_LEN-2.75), to(f, 1, 0, .25)/1.031 if d is None else np.array(d, float)
def key(y): return np.array([19.65, y, Z_PCB]), np.array([0, 0, -1.])
def gpad(k): f = made.GAUGE_AT.location; return at(f, 3.3*k, 0, 2.55), to(f, 0, 0, 1)
def spot(x, y): return np.array([x, y, Z_PCB]), np.array([0, 0, -1.])
LOOP = 102.0                                                                # cable between the arm and the screw post when the headband is pulled out all the way
def loop_at(show): return LOOP+REACH_OUT[1]-show
GATHER, GDIR = at(SPLICE, 5.2, 0, 0), to(SPLICE, 1, 0, 0)                     # the button wires come together here
def slot(i): f = SPLICE*Pos(5.2, 0, 0); return at(f, 0, *[(0, 0), (1.0, -1.25), (1.0, 1.25), (2.2, 0)][i]), GDIR
ROUND = {2: (math.pi, 0), 3: (7*math.pi/6, math.pi/2, -math.pi/6), 4: (math.pi, math.pi/2, -math.pi/2, 0)}               # a row of 2, 3 or 4 wires becomes a round bundle like this, so that none has to cross another
def cables(c, lean=LEAN, loop=loop_at(SHOW)):
    "every cable: id, name, wires (colour, start, end), way in between, more = length compared to the shortest way, so that the plugs can be reached while the cup is open"
    s = 1 if c == 'R' else -1; t0, td = tube_end(lean); ti = made.tie_at(c).location; tv = to(ti, 1, 0, 0); tp, tq = at(ti, -6.6, 0, 0), at(ti, 6.8, 0, 0); m = lambda *p: np.array([s*p[0], p[1], p[2]]); P4 = pins(c, 'plug4', -1); four = ('red', 'black', 'white', 'blue')
    f0 = ti*Pos(6.8, 0, 0); start = [(at(f0, 0, .62*a, .62*b), tv) for a, b in ((1, 1), (1, -1), (-1, 1), (-1, -1))]
    out = [dict(id='band', name='To the other cup', loop=(t0, td, tp, tv, loop, [m(-9, 30.5, 18), m(-25, 28, 21), m(-35.5, 10, 20), m(-37, -10, 18), m(-35, -24, 13)]), w=[(k, start[i], P4[i]) for i, k in enumerate(four)], way=[m(-18, -42.5, 9.3)])]
    add = lambda id, name, w, way, **k: out.append(dict(id=id, name=name, w=w, way=[np.array(p, float) for p in way], **k)); Q4 = pins(c, 'plug4', 1); M0, M1 = pins(c, 'plugm', -1), pins(c, 'plugm', 1)
    if c == 'R':
        add('amplifier', 'Power in, sound for the left ear out', [(k, Q4[i], hole(2.54*i, -1)) for i, k in enumerate(four)], [(13, -40, 9), (20.5, -28.5, 11), (27.6, -19, 13.5)], more=1.06)
        add('power', 'Power for the Bluetooth board', [('red', hole(-5.08, -1), spot(-19.55, -1.7)), ('black', hole(-2.54, -1), spot(-17.5, 7.4))], [(28.5, -15, 22.5), (22, -25.5, 27), (8, -30.5, 25), (-9, -30.5, 24.5), (-21, -26, 27), (-25.5, -12, 30.5), (-25, -2, 30)], more=1.03)
        add('driver_a', 'Amplifier to the right driver', [('yellow', hole(-10.16, -1), M1[0]), ('green', hole(-7.62, -1), M1[1])], [(28.5, -12, 25.5), (28, -20, 27), (29, -12, 30)], more=1.4)
        add('driver_b', 'Amplifier to the right driver', [('yellow', M0[0], tab('R', -1)), ('green', M0[1], tab('R', 1))], [(28, 15, 30), (24, 18, 29)], more=1.2)
        A, X = xh('A'), xh('B'); f = made.AUX_AT.location
        add('sound_out', 'Bluetooth board to the amplifier', [(k, A[i], hole(-10.16+2.54*i, 1)) for i, k in enumerate(('white', 'black', 'red'))], [(1.5, 26, 23.2), (12, 30, 23.5), (24, 28.5, 24)], jacket=1.5, more=1.12)
        add('sound_in', 'AUX socket to the Bluetooth board', [(k, X[i], (at(f, 2.0*(i-1), 0, AUX_LEN-.8), to(f, 0, 0, 1))) for i, k in enumerate(('white', 'black', 'red'))], [(11, 25, 23.6), (19, 27, 26.5), (24.5, 16, 27.5), (24.3, 0, 27), (23, -14, 27)], jacket=1.5, more=1.08)
        e = SPLICE*Pos(-4.0, 0, 0); into = lambda i: (at(e, 0, .75*math.cos(2.1*i), .75*math.sin(2.1*i)), -GDIR)
        for i, (d, way) in enumerate(((249, [(-10, -32.5, 25.5)]), (270, []), (291, [(14, -34, 26.5)]))):
            add(f'button_{i+1}a', 'Buttons', [('red', btn(d, -1), (slot(i+1)[0], -GDIR))], way); add(f'button_{i+1}b', 'Buttons', [('red', btn(d, 1), into(i) if i < 2 else (at(SPLICE, 4.3, -.9, -.8), GDIR))], way if i < 2 else [(13.5, -33.5, 27)])
        add('buttons', 'Buttons to the Bluetooth board', [('black', slot(0), key(-7.97)), ('red', slot(1), key(-2.89)), ('red', slot(2), key(-5.43)), ('red', slot(3), key(-.35))], [(16.5, -27.5, 28.6), (18.4, -17, 29.3), (18.8, -9, 30)], more=1.04, rank=(0, 2, 1, 3))
    else:
        add('driver_a', 'Sound to the left driver', [(k, Q4[2+i], M1[i]) for i, k in enumerate(('white', 'blue'))], [(-13, -39, 9), (-20.5, -28.5, 11), (-29, -20, 15), (-30, -10, 25)], more=1.05)
        add('driver_b', 'Sound to the left driver', [('white', M0[0], tab('L', 1)), ('blue', M0[1], tab('L', -1))], [(-28, 15, 30), (-24, 18, 29)], more=1.2)
        add('on', 'Switched 5 V to the right cup', [('red', lug(3, .7), Q4[0])], [(-7, -31, 13.5), (-9.5, -38, 10.5)])
        add('ground', 'Ground to the right cup', [('black', pad(0), Q4[1])], [(-11.5, -36, 13)])
        add('5v', '5 V to the switch', [('red', pad(1), lug(0))], [(-10.5, -29, 18.5), (-7.5, -27.5, 21)])
        add('light_a', 'Light of the switch', [('red', lug(3, -.6, (1, 0, 0)), lug(2, 0, (-1, 0, 0)))], []); add('light_b', 'Light of the switch', [('black', lug(1, 0, (-.9, .1, .42)), pad(0, 1.5))], [(-2, -26.6, 25), (-7, -27.4, 21.5), (-8.2, -29.5, 18.5)])
        batt = [(np.array([k*1.6, made.BAT_Y+BAT[0]/2-.6, Z_PCB+BT_T-.3-BAT[2]/2]), np.array([0, 1., 0])) for k in (1, -1)]; B0, B1 = pins(c, 'plug2', -1), pins(c, 'plug2', 1)
        add('battery_a', 'Battery', [('red', batt[0], B0[0]), ('black', batt[1], B0[1])], [(-13, 36.5, 31), (-26, 31, 28), (-33, 21, 21)], more=1.08)
        add('battery_b', 'Battery to the charger', [('red', B1[0], pad(2)), ('black', B1[1], pad(3))], [(-32.5, -11, 17), (-27, -22, 16)], more=1.08)
        add('test_a', 'Battery button', [('red', btn(291, -1, -1), pad(2, 1.5))], [(8, -38.5, 13), (-4, -39, 12.6), (-12, -36, 14)]); add('test_b', 'Battery button to the lights', [('red', btn(291, 1, -1), gpad(-1))], [(8, -40, 13), (-4, -40.5, 12.6), (-20, -37, 14), (-28, -28, 17)])
        add('test_c', 'Battery lights', [('black', gpad(1), pad(3, 1.5))], [(-27, -25, 17.5)])
    return out
def route(c, S, lean=LEAN, loop=loop_at(SHOW), steps=4500, h=1.1, only=None):
    "relaxes all wires of a cup. Returns [id, colour, points, radius, jacket] for each wire"
    R, N = [], []
    for g, q in enumerate(cables(c, lean, loop)):
        n = len(q['w']); A = np.array([w[1][0] for w in q['w']]); dA = np.array([w[1][1] for w in q['w']]); B = np.array([w[2][0] for w in q['w']]); dB = np.array([w[2][1] for w in q['w']]); lead = 1.5 if n == 1 else 3.
        if 'loop' in q:
            t0, td, tp, tv, L, way = q['loop']; P = spline([t0, t0+1.5*td]+way+[tp-1.5*tv, tp], int(L/1.4)); P[0], P[1], P[-1], P[-2] = t0, t0+1.4*td, tp, tp-1.4*tv; R.append(dict(P=P, r=CABLE/2, L=L, tight=5.5)); N.append(('band', 'braid'))
        if only == 'loop': continue
        W = [A.mean(0), A.mean(0)+dA.mean(0)*lead]+list(q['way'])+[B.mean(0)+dB.mean(0)*lead, B.mean(0)]; L = np.linalg.norm(np.diff(W, axis=0), axis=1).sum(); k = max(9, int(L/h)); T = spline(W, k); E1, E2 = turning(T); L = length(T); s = np.linspace(0, L, k); rb = {1: 0, 2: .62, 3: .72, 4: .88}[n]
        f = min(AWAY, L/3); w = np.clip(np.minimum(s, L-s)/f, 0, 1); w = (w*w*(3-2*w))[:, None]; near = (s < L/2)[:, None]
        if n > 1: rank = q.get('rank', tuple(range(n))); lo, hi = rank.index(0), rank.index(n-1); angle = lambda Q, k: math.atan2((Q[hi]-Q[lo])@E2[k], (Q[hi]-Q[lo])@E1[k]); a0 = angle(A, 0); turn = angle(B, -1)-a0; tw = a0+(turn+2*math.pi*round((L/16 if L > 40 else 0)-turn/(2*math.pi)))*s/L
        for i in range(n):
            a = ROUND[n][rank[i]]+tw if n > 1 else 0; Y = T+rb*(np.cos(a)[:, None]*E1+np.sin(a)[:, None]*E2) if n > 1 else T; line = np.where(near, A[i]+dA[i]*s[:, None], B[i]+dB[i]*(L-s)[:, None]); P = (1-w)*line+w*Y if n > 1 else T.copy(); P[0], P[1], P[-1], P[-2] = A[i], A[i]+dA[i]*h, B[i], B[i]+dB[i]*h
            R.append(dict(P=P, r=.5 if q.get('jacket') else WIRE/2, group=g, rb=rb, free=min(int(AWAY/h), k//3), jacket=q.get('jacket'), L=q['more']*length(P) if q.get('more') else None)); N.append((q['id'], q['w'][i][0]))
    P, it = relax(R, S, steps); return [(*n, p, r['r'], r.get('jacket')) for n, p, r in zip(N, P, R)], it
# --- headband: two wires over the steel in each edge of the mesh, world frame ---------------------------
def band_wires():
    k = .63; W = []; x0, z0 = RAIL_Y-1.4, SLOT[1]/2-IN+SLOT[2]/2; half = np.array([(50.6, .62, 0), (52.6, 1.5, 0), (55, 4.4, 0), (57.4, 7.6, .05), (59.7, 10.3, .15), (61.8, 12.7, z0-.15), (63.8, 14.8, z0), (66, 16.2, z0), (68.6, x0-.03, z0), (73, x0, z0), (82, x0, z0)])
    C = spline(half, 60); t = np.gradient(C[:, :2], axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); a = np.radians(90*np.clip((54.5-C[:, 0])/3.5, 0, 1)); off = np.c_[-t[:, 1]*np.cos(a), t[:, 0]*np.cos(a), np.sin(a)]*k     # above each other in the arm, then side by side
    for colour, y, i in (('red', -1, 1), ('black', -1, -1), ('white', 1, 1), ('blue', 1, -1)):
        h = C+i*off; mid = [(s, x0+i*k, z0) for s in np.linspace(90, band.LEN-90, 13)]; far = [(band.LEN-s, a, b) for s, a, b in h[::-1]]
        W.append([colour, WIRE, spline([list((band.station(s)*Pos(y*a, b)).position) for s, a, b in [*h, *mid, *far]], 190)])
    return W
def in_arm(c):
    "the braided sleeve inside the arm, from the hinge to the shoulder, in the cup frame"
    a, d = tube_end(); return [np.array([*(CUP[c].inverse()*Pos(*band.at(s)*[1 if c == 'R' else -1, 1, 1])).position]) for s in np.linspace(50.5, HALF-S2-REST_E+1, 9)]+[a-d*13, a-d*9, a-d*5]
def thin(P, step=2.1):
    "fewer points on the same curve, closer together where it bends"
    n = max(4, int(length(P)/step)); return spline(P, n)
NAMES = dict(red='w_red', black='w_black', white='w_white', blue='w_blue', yellow='w_yellow', green='w_green')
def pack(c, W):
    "the wires of a cup as entries for wires.json"
    title = {q['id']: q['name'] for q in cables(c)}; out = {}
    for id, colour, P, r, jacket in W:
        k = 'buttons' if id.startswith('button') else id.split('_')[0] if id[-2:] in ('_a', '_b', '_c') else id; q = out.setdefault(k, dict(id=f'{c}_{k}', cup=c, name=title[id], wires=[]))
        if colour == 'braid': q['wires'].append(['braid', CABLE, np.vstack([in_arm(c), P[::2], tie_line(c)]).round(3).tolist()]); continue
        q['wires'].append([NAMES[colour], 2*r, thin(P).round(3).tolist()])
        if jacket: out[k].setdefault('mid', []).append(P)
    for q in out.values():
        if 'mid' in q: m = np.mean([spline(P, 60) for P in q.pop('mid')], 0); n = 60; e = int(10/length(m)*n); q['wires'].append(['jacket', 2*1.5, thin(m[e:n-e]).round(3).tolist()])
    return list(out.values())
def tie_line(c): t = made.tie_at(c).location; return [at(t, x, 0, 0) for x in (-2, 3, 7)]
def exact(c, W, reach=1.6, step=.2):
    "real distance between every wire and the surface of every part, without the 2.5 mm at its two ends: {wire: (gap, part)}"
    P = build(True, False); back = CUP[c].inverse() if c else Location(); C = [(w[0], w[1], spline(w[2], max(12, int(length(w[2])/.25))), (w[4] or w[3])) for w in W]; pts = []
    for i, (a, b, p, r) in enumerate(C):
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; e = 11 if w_jacket(W[i]) else 2.5; m = (s > e) & (s < s[-1]-e) if s[-1] > 2.5*e else abs(s-s[-1]/2) < s[-1]*.2; pts.append(p[m])
    X = np.vstack(pts); own = np.repeat(np.arange(len(C)), [len(p) for p in pts]); T = cKDTree(X); best = {i: (9., '', []) for i in range(len(C))}; done = {}
    for name, p, loc, k in layout():
        if k != c or p in ('foam', 'frame', 'magnets', 'basket', 'slide_ring') or p.startswith('cable_'): continue
        if p not in done: V, F, _ = soft.tess(Compound(children=[s for v in P[p].values() for s in v.solids()]), .02, .2); done[p] = V[F]
        M = matrix(back*loc); q = done[p]@M[:, :3].T+M[:, 3]; mid = q.mean(1); size = np.linalg.norm(q-mid[:, None], axis=2).max(1); d, _ = T.query(mid, distance_upper_bound=60); q = q[d < size+reach]
        if not len(q): continue
        S = points(q, step); d, i = cKDTree(S).query(X, distance_upper_bound=reach+1)
        for j in np.unique(own[np.isfinite(d)]): m = np.where(own == j)[0]; m = m[d[m].argmin()]; best[j] = min(best[j], (round(float(d[m]-C[j][3]), 2), name if c is None else name[:-2], X[m].round(1).tolist()))
    i, j = T.query_pairs(3.2, output_type='ndarray').T; i, j = own[i], own[j]; ids = np.unique([w[0] for w in W], return_inverse=True)[1]; bare, coat = np.array([w[3] for w in W]), np.array([w[4] or w[3] for w in W]); m = i != j; near = T.query_pairs(3.2, output_type='ndarray')[m]; i, j = i[m], j[m]
    g = np.linalg.norm(X[near[:, 0]]-X[near[:, 1]], axis=1)-np.where(ids[i] == ids[j], bare[i]+bare[j], coat[i]+coat[j]); pair = np.unique(np.minimum(i, j)*1000+np.maximum(i, j), return_inverse=True); low = np.full(len(pair[0]), 9.); np.minimum.at(low, pair[1], g)
    return {i: (C[i][0], C[i][1], *best[i]) for i in best}, sorted((round(float(v), 2), ' '.join(C[p//1000][:2]), ' '.join(C[p % 1000][:2])) for v, p in zip(low, pair[0]))
def w_jacket(w): return bool(w[4])
def poses(a):
    "the moving loop in one position of slide and hinge, with all other wires in the way: shortest gap and bend"
    c, show, lean, W = a; cl = surface(c, skip=('arm',) if lean != LEAN else ()); cl['wires'] = np.vstack([spline(w[2], int(length(w[2])/.4)) + r*np.array(u) for w in W if w[1] != 'braid' for r in (0, w[4] or w[3]) for u in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]); S = Space(cl)
    (id, col, P, r, _), = route(c, S, lean, loop_at(show), 5000, only='loop')[0]; d = S(P)[0]-r; return c, show, lean, length(P), bend(P[1:-1]), d[3:-4].min(), P
def cup_job(c): S = Space(surface(c)); W, it = route(c, S); return W, exact(c, W)
if __name__ == '__main__':
    t = time.time(); build(True, False); [surface(c) for c in 'RL']; OUT = [dict(id='band', cup=None, name='In the headband', wires=[[NAMES[k], d, thin(P, 4).round(3).tolist()] for k, d, P in band_wires()])]; worst = []
    with ProcessPoolExecutor(int(os.environ.get('JOBS', 9))) as ex:
        R = dict(zip('RL', ex.map(cup_job, 'RL'))); print('routed', round(time.time()-t), 's')
        for c, (W, (E, close)) in R.items():
            print(c, 'wires closest to each other', close[:6]); OUT += pack(c, W); worst += [(g, c, a, b, n, x) for a, b, g, n, x in E.values()]; b = min((bend(w[2][1:-1]), w[0], w[1]) for w in W if w[1] != 'braid'); print(c, len(W), 'wires, tightest bend %.1f mm (%s %s)' % b)
        E, close = exact(None, [('band', k, P, d/2, None) for k, d, P in band_wires()]); print('headband: smallest gaps', sorted((g, b, n, x) for a, b, g, n, x in E.values()), 'wires closest to each other', close[:3])
        worst.sort(); print('smallest gaps', [f'{c} {a} {b}: {g:.2f} to {n} at {x}' for g, c, a, b, n, x in worst[:8]])
        for c, show, lean, L, b, g, P in ex.map(poses, [(c, show, lean, R[c][0]) for c in 'RL' for show in (REACH_OUT[0], 37.4, REACH_OUT[1]) for lean in (HINGE[0], 14., HINGE[1])]): print(f'  loop {c} arm out {show:4.1f} tilt {lean:3.0f}: {L:5.1f} mm, bend {b:3.1f}, gap {g:4.2f}')
    WF.write_text(json.dumps(OUT, separators=(',', ':'))); print(len(OUT), 'cables', round(time.time()-t), 's')
