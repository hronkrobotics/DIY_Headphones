"""The headphones being put on: takes the bent band from fit.py and works out where every piece goes, picture by picture. Writes out/worn.npz (film) and out/worn_still.npz."""
import sys, numpy as np; from fit import *; from scipy.spatial import cKDTree
from pathlib import Path
OUT = Path(__file__).parent/'out'; XB = band.XB; M = len(s)
def head(n=560, m=340):
    "a plain display head, 145 mm wide at the ears, 130 mm from ear to top. The face is only hinted at."
    ell = lambda p, c, r: (lambda q: np.linalg.norm(q/r, axis=-1)*(np.linalg.norm(q/r, axis=-1)-1)/(np.linalg.norm(q/np.square(r), axis=-1)+1e-9))(p-c)
    def neck(p): a, b = np.array([0, -22, -50.]), np.array([0, -44, -260.]); t = np.clip(((p-a)@(b-a))/((b-a)@(b-a)), 0, 1)[..., None]; return np.linalg.norm(p-a-t*(b-a), axis=-1)-50-16*t[..., 0]**2.2
    mix = lambda a, b, k: np.minimum(a, b)-np.maximum(k-np.abs(a-b), 0)**2/(4*k)
    cut = lambda a, b, k: -mix(-a, b, k); pair = lambda p: np.abs(p)*[1, 0, 0]+p*[0, 1, 1]                             # smooth cut, and the same thing on both sides
    def rod(p, a, b, ra, rb): a, b = np.array(a, float), np.array(b, float); t = np.clip(((p-a)@(b-a))/((b-a)@(b-a)), 0, 1)[..., None]; return np.linalg.norm(p-a-t*(b-a), axis=-1)-ra-(rb-ra)*t[..., 0]
    def f(p):
        q = pair(p); r = mix(ell(p, [0, -10, 36], [76.5, 98, 94]), ell(p, [0, 24, -38], [55, 62, 66]), 40); r = mix(r, ell(q, [43, 56, -14], [20, 24, 18]), 22); r = mix(r, ell(p, [0, 76, -86], [20, 14, 15]), 24)       # skull and jaw, cheeks, chin
        r = mix(r, ell(q, [19, 80, 31], [20, 9, 9]), 20); r = cut(r, ell(q, [32, 101, 13], [18, 19, 10.5]), 16); r = mix(r, ell(q, [32, 71, 13], [15, 14, 11]), 7)                                                    # brows, eye sockets, lids
        r = mix(r, rod(p, [0, 86, 22], [0, 102, -19], 5, 8.5), 9); r = mix(r, ell(q, [10, 93, -23], [6.5, 9, 6]), 7); r = mix(r, ell(p, [0, 86, -51], [23, 12, 15]), 12)                                              # nose, mouth
        r = mix(r, ell(p, [0, 94, -46.5], [19, 7, 4.8]), 5); r = mix(r, ell(p, [0, 92.5, -55.8], [16, 7.5, 5.4]), 5); return mix(r, neck(p), 18)
    c = np.array([0, -18, -30.]); th, ph = np.meshgrid(np.linspace(0, 2*np.pi, n, endpoint=False), np.r_[np.linspace(1e-3, 2.55, m-60, endpoint=False), np.linspace(2.55, 2.88, 60)], indexing='ij'); d = np.stack([np.sin(ph)*np.cos(th), np.sin(ph)*np.sin(th), np.cos(ph)], -1)
    lo, hi = np.zeros(d.shape[:2]), np.full(d.shape[:2], 260.)
    for _ in range(32): mid = (lo+hi)/2; k = f(c+d*mid[..., None]) < 0; lo, hi = np.where(k, mid, lo), np.where(k, hi, mid)
    import soft; P = c+d*lo[..., None]; e = .5*np.eye(3); g = np.stack([f(P+q)-f(P-q) for q in e], -1); g /= np.linalg.norm(g, axis=-1, keepdims=True); V, F, _, _ = soft.grid(P, np.zeros((n, m, 2)), closed_u=True, flip=True); g = np.concatenate([g, g[:1]]).reshape(-1, 3)
    if ((np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]])*g[F[:, 0]]).sum()) < 0: F = F[:, ::-1]
    return V, F, g
def frames(F, more, up=0.):
    "middle line of the whole band under force F: places, directions, directions to the head"
    x, z, a, pin, _ = shape(F, more); z = z-(pin[1]-PIN_Y)+up; o = np.zeros(M); R = np.c_[x, o, z]; T = np.c_[-np.sin(a), o, np.cos(a)]
    O = np.vstack([R, (R*[-1, 1, 1])[::-1][1:]]); T = np.vstack([T, (T*[1, 1, -1])[::-1][1:]]); return O, T, np.cross(T, [0, 1, 0]), pin[0]
def rigid(A, B, k): "4x4 matrix from frame k of band A to frame k of band B"; f = lambda Q: np.block([[np.c_[[0, 1, 0], Q[2][k], Q[1][k]], Q[0][k][:, None]], [np.zeros(3), 1]]); return f(B)@np.linalg.inv(f(A))
def shift(v): m = np.eye(4); m[:3, 3] = v; return m
REST = frames(0, 0)
def pose(F, more, up=0., press=0.):
    "matrices for the stiff pieces and the bent middle line"
    Q = frames(F, more, up); out = {}; dx = Q[3]-PIN_Z-XB
    for c, k, q in (('R', 8, 1), ('L', 2*M-10, -1)):
        S = rigid(REST, Q, k); t = REST[1][k]*(-more*q); out.update({n+c: S for n in ('shoulder_', 'cover_', 'lid_screw_', 'set_screw_')}); out.update({n+c: S@shift(t) for n in ('arm_', 'slide_ring_')}); out['*'+c] = shift([q*dx, 0, up])
    return Q, out, press
def write(poses, name):
    z = np.load(OUT/'scene.npz'); names = {}; tree = cKDTree(REST[0]); o = {'O': np.array([p[0][0] for p in poses], 'f4'), 'T': np.array([p[0][1] for p in poses], 'f4'), 'Y': np.array([p[0][2] for p in poses], 'f4'), 'press': np.array([p[2] for p in poses], 'f4')}
    for key in z.files:
        n, m, q = key.split('|')
        if q != 'v' or n.startswith('cable_'): continue                                                                   # the cables are hidden inside
        a = f'{n}|{m}'
        if n.split('_')[0] in ('rail', 'mesh'):
            V, N = z[key], z[a+'|n']; i = tree.query(V*[1, 0, 1])[1]; d = V-REST[0][i]; c = lambda w: np.c_[w[:, 1], (w*REST[2][i]).sum(1), (w*REST[1][i]).sum(1)]; o['i|'+a], o['c|'+a], o['n|'+a] = i.astype('i4'), c(d).astype('f4'), c(N).astype('f4')
        else: k = n if n in poses[0][1] else '*'+n[-1]; o['m|'+a] = np.array([p[1][k] for p in poses], 'f4')
    V, F, N = head(); o['head|v'], o['head|f'], o['head|n'] = V.astype('f4'), F.astype('i4'), N.astype('f4'); np.savez(OUT/name, **o)
ease = lambda t: float(np.clip(t, 0, 1))**2*(3-2*float(np.clip(t, 0, 1)))
def solve(width, top=HEADS['average'][1]):
    need = width/2+FOAM+PIN_Z; f = lambda q: ((lambda r: (r[3][0]-need, r[1][-1]-(r[3][1]-PIN_Y)-top-ABOVE))(shape(q[0], q[1]))); return fsolve(f, (4.5, 10))
if __name__ == '__main__':
    w, top = HEADS['average']; F1, more = solve(w); Fo = solve(w+34)[0]; n = 72                                                    # Fo: pulled open wide enough to pass the head
    keys = [(0, (Fo, more*.5, 330, 0)), (.60, (Fo, more, 0, 0)), (.80, (F1, more, 0, 1)), (1, (F1, more, 0, 1))]; P = []
    for i in range(n):
        t = i/(n-1); a, b = next((keys[j], keys[j+1]) for j in range(len(keys)-1) if t <= keys[j+1][0]); u = ease((t-a[0])/(b[0]-a[0])); P.append(pose(*[p+(q-p)*u for p, q in zip(a[1], b[1])]))
    write(P, 'worn.npz'); write([pose(F1, more, 0, 1)], 'worn_still.npz'); print('force', round(F1, 2), 'arm', round(SHOW+more, 1), 'open force', round(Fo, 2))
