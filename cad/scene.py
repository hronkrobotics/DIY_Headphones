"""Turns the CAD into meshes for the pictures (out/scene.npz). The knitted cushion gets a finer mesh with texture coordinates."""
import sys, numpy as np; from parts import *; import soft
def matrix(loc): t = loc.wrapped.Transformation(); return np.array([[t.Value(r, c) for c in range(1, 5)] for r in range(1, 4)])
def meshes():
    f = CACHE/f'mesh+{stamp()}+{hashlib.md5((HERE/"soft.py").read_bytes()).hexdigest()[:6]}.npz'
    if f.exists(): return {k: v for k, v in np.load(f).items()}
    P = build(); D = {}
    for n, r in P.items():
        for m, s in r.items():
            if m == 'knit' or n.startswith('tool_'): continue
            V, F, N = soft.tess(s, .04, .14) if n in ('shell_right', 'shell_left', 'baffle', 'face_right', 'face_left', 'shoulder', 'cover_right', 'cover_left', 'steel', 'mesh', 'arm') else soft.tess(s, .05, .2); D[f'{n}|{m}|v'], D[f'{n}|{m}|f'], D[f'{n}|{m}|n'], D[f'{n}|{m}|t'] = V, F, N, np.zeros((0, 2))
    for n, m, (V, F, N, uv, size) in (('foam', 'knit', soft.cushion()),): D[f'{n}|{m}|v'], D[f'{n}|{m}|f'], D[f'{n}|{m}|n'], D[f'{n}|{m}|t'] = V, F, N, uv*[size[0]/10, size[1]/10]
    for g in CACHE.glob('mesh+*.npz'): g.unlink()
    np.savez(f, **D); return D
def scene():
    D = meshes(); out = {}
    for name, p, loc, c in layout():
        M = matrix(loc); R, T = M[:, :3], M[:, 3]
        for k in [k for k in D if k.startswith(p+'|') and k.endswith('|v')]:
            q, m, _ = k.split('|'); a = f'{name}|{m}|'; out[a+'v'] = (D[k]@R.T+T).astype('f4'); out[a+'f'] = D[f'{q}|{m}|f'].astype('i4'); out[a+'n'] = (D[f'{q}|{m}|n']@R.T).astype('f4'); out[a+'t'] = D[f'{q}|{m}|t'].astype('f4')
    np.savez(HERE/'out/scene.npz', **out); return out
def clip(V, F, N, uv):
    "keeps the half x < 0 of a mesh"
    A = np.hstack([V, N, uv]); T, new = [], [*A]; s = V[:, 0] < 0
    for f in F:
        k = s[f]
        if k.all(): T.append(f); continue
        if not k.any(): continue
        P = []
        for i in range(3):
            a, b = f[i], f[(i+1) % 3]
            if s[a]: P.append(a)
            if s[a] != s[b]: w = A[a, 0]/(A[a, 0]-A[b, 0]); new.append(A[a]+w*(A[b]-A[a])); P.append(len(new)-1)
        T += [[P[0], P[i], P[i+1]] for i in range(1, len(P)-1)]
    A = np.array(new); return A[:, :3], np.array(T), A[:, 3:6], A[:, 6:]
def cutaway():
    "right cup, front half removed. Boards, driver, buttons and the hinge stay whole. The cut faces get their own material"
    P = build(True); out = {}; half = box(0, 90, -90, 90, -60, 90)
    def put(name, m, loc, V, F, N, uv=None): M = matrix(loc); a = f'{name}|{m}|'; out[a+'v'], out[a+'f'], out[a+'n'], out[a+'t'] = (V@M[:, :3].T+M[:, 3]).astype('f4'), F.astype('i4'), (N@M[:, :3].T).astype('f4'), (np.zeros((0, 2)) if uv is None else uv).astype('f4')
    for name, p, loc, c in layout():
        if c != 'R' or p in ('aux', 'slide_ring', 'audio_board', 'plugm') or p in ('cable_R_amplifier', 'cable_R_driver'): continue
        cut = p in ('shell_right', 'face_right', 'baffle', 'holders', 'frame', 'magnets', 'basket', 'slot_seal', 'foam', 'clamp') or p.startswith('cable_')
        for m, s in P[p].items():
            if p == 'foam':
                V, F, N, uv, size = soft.cushion(); put(name, m, loc, *clip(V, F, N, uv*[size[0]/10, size[1]/10])); S = soft.sections(96)[0]; s = P[p][m]
            S = s.solids(); S = [q for z in S for q in ((z-half).solids() if cut else [z])]
            if p in ('screws_right', 'inserts_right', 'driver_screws', 'oring', 'spacers'): S = [q for q in S if q.bounding_box().max.X < 3]
            for q in S if S else []:
                V, F, N = soft.tess(q, .05, .16); face = (np.abs(V[F][:, :, 0]).max(1) < 1e-4) & (N[F][:, :, 0].min(1) > .99) if cut else np.zeros(len(F), bool)
                i = len(out); sides = [] if p == 'foam' else [(m, ~face)]
                for k, sel in sides+[('cut_'+m, face)]:
                    if sel.any(): put(f'{name}#{i}', k, loc, V, F[sel], N)
    np.savez(HERE/'out/cutaway.npz', **out); return out
def plate():
    "everything you print, the way it lies on the printer"
    from report import turn
    from parts import FLAT
    P = build(True); out = {}; k = [('shell_right', 0, 0, 0), ('shell_left', 92, 0, 0), ('baffle', 184, 0, 0), ('baffle', 276, 0, 0), ('mesh', 350, -27, 90), ('clamp', 350, -138, 0), ('clamp', 350, -194, 0)]
    k += [('face_right', -14, -104, 0), ('face_left', 50, -104, 0), ('cradle', 116, -96, 0), ('shoulder', 178, -98, 0), ('shoulder', 232, -98, 0)]+[(n, 292, -72-16*i, 0) for i, n in enumerate(('socket_nose', 'socket_nose', 'socket', 'socket'))]+[('cover_right', 292, -138, 0), ('cover_left', 292, -152, 0)]
    k += [('tool_gauge', 24, -182, 0), ('tool_body', 24, -236, 0), ('tool_knob', 122, -236, 0), ('tool_yoke', 166, -236, 0), ('arm', 158, -160, 90), ('arm', 158, -188, 90), ('usb_tray', 230, -154, 0), ('light', 230, -180, 0)]+[('pad', 254+14*(i%2), -176-12*(i//2), 0) for i in range(4)]+[('slide_ring', 292+15*i, -182, 0) for i in range(2)]
    for i, (n, x, y, a) in enumerate(k):
        for m, s in P[n].items(): V, F, N = soft.tess(Pos(x, y, 0)*Rot(0, 0, a)*turn(n, FLAT[n]() if n in FLAT else s), .04, .14); q = f'{n}#{i}|{m}|'; out[q+'v'], out[q+'f'], out[q+'n'], out[q+'t'] = V.astype('f4'), F.astype('i4'), N.astype('f4'), np.zeros((0, 2), 'f4')
    np.savez(HERE/'out/plate.npz', **out); return out
def board():
    "the amplifier board lying in front of you, with the beginnings of its wires"
    P = build(True); out = {}; loc = Plane(origin=(0, 0, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0)).location; h = AB[2]; S = [(f'board|{m}|', s) for m, s in P['audio_board'].items()]
    left = ((7.62, 'blue'), (5.08, 'white'), (2.54, 'black'), (0, 'red'), (-2.54, 'black'), (-5.08, 'red'), (-7.62, 'green'), (-10.16, 'yellow')); right = ((-5.08, 'red'), (-7.62, 'black'), (-10.16, 'white'))
    for q, rows in ((-1, left), (1, right)):
        x = -13.97 if q < 0 else 16.51; mid = sum(y for y, _ in rows)/len(rows)
        for y, c in rows: S.append((f'wire{q}{y}|w_{c}|', tube([(x, y, -.8), (x, y, h+1.0), (x+q*1.6, y, h+2.6), (x+q*7, y+(y-mid)*.2, h+2.2), (x+q*13, y+(y-mid)*.5, h+1.2), (x+q*17, y+(y-mid)*.6, h+.8)], WIRE if q < 0 else 1.0)))
    for a, s in S: V, F, N = soft.tess(loc*s, .02, .12); out[a+'v'], out[a+'f'], out[a+'n'], out[a+'t'] = V.astype('f4'), F.astype('i4'), N.astype('f4'), np.zeros((0, 2), 'f4')
    np.savez(HERE/'out/board.npz', **out); return out
def bending():
    "the tool that bends the steel, with a strip in it, and in front of it the gauge with a finished strip"
    import bender; out = {}
    for n, m, s in bender.table(): V, F, N = soft.tess(s, .03, .12); q = f'{n}|{m}|'; out[q+'v'], out[q+'f'], out[q+'n'], out[q+'t'] = V.astype('f4'), F.astype('i4'), N.astype('f4'), np.zeros((0, 2), 'f4')
    np.savez(HERE/'out/bending.npz', **out); return out
if __name__ == '__main__':
    for f in (scene, cutaway, plate, board, bending): t = time.time(); o = f(); print(f.__name__, len(o)//4, 'meshes', sum(len(v) for k, v in o.items() if k.endswith('|f')), 'triangles', round(time.time()-t), 's')
