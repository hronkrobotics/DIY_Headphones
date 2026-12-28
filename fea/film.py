"""Films of the strength tests: the load goes on and off again. Every test in fea/ leaves its shape and its loads in cad/out/fea/<test>.pkl, the falls of the whole pair leave their way in landing_<name>.npz.
    python fea/film.py [test ...]        docs/video/test_<test>.mp4 and docs/img/test_<test>.webp. Without a name: all tests that are newer than their film"""
import io, json, pickle, sys, pathlib, numpy as np
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw, ImageFont
ROOT = pathlib.Path(__file__).resolve().parent.parent; sys.path[:0] = [str(ROOT/'render'), str(ROOT/'fea')]
from shoot import keep, movie
import solid
solid_geo = lambda: json.loads((solid.OUT/'geo.json').read_text())
N = 30                                                                         # pictures from no load to full load
def white(im): g = Image.new('RGBA', im.size, 'white'); g.alpha_composite(im.convert('RGBA')); return g.convert('RGB')
def key_(im, w=230, h=12, top=False):
    "the meaning of the colours, in the lower left corner or the upper one"
    from matplotlib.colors import LinearSegmentedColormap
    f = ImageFont.truetype(str(ROOT/'docs/fonts/noto-sans.woff2'), 22); f.set_variation_by_axes([400]); x, y = 36, 70 if top else im.height-64; bar = LinearSegmentedColormap.from_list('load', solid.LOAD)(np.tile(np.linspace(0, 1, w), (h, 1)))[..., :3]*255
    im.paste(Image.fromarray(bar.astype('u1')), (x, y)); d = ImageDraw.Draw(im); d.text((x, y-34), 'Strength used', '#4a4a4a', f); d.text((x, y+14), '0', '#4a4a4a', f); d.text((x+w, y+14), '100 %', '#4a4a4a', f, anchor='ra'); return im
def dress(key, q):
    "adds what the calculation leaves out, so that you see the whole thing: the soft mesh as a veil, and cup and band around a single arm"
    if key in ('band_worn', 'band_open', 'band_twist'):                        # the mesh goes where the steel beside it goes
        A = np.vstack([q['V']]+[e[-1] if len(e) > 2 else e[0] for e in q['extra']]); U = np.vstack([q['u']]+[e[0]-e[2] if len(e) > 2 else 0*e[0] for e in q['extra']]); V, F = solid.pieces()['mesh'][:2]
        d, i = cKDTree(A).query(V, k=16); w = 1/np.maximum(d, .5)**2; q['veil'] = [(V+(U[i]*w[..., None]).sum(1)/w.sum(1)[:, None], F, V)]
    if key == 'hinge_stop':                                                    # the cup becomes a veil, or it would hide the two halves of the hinge
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
        e = q['F'][:, [0, 1, 1, 2]].reshape(-1, 2); body = connected_components(coo_matrix((np.ones(len(e)), e.T), (len(q['V']),)*2), False)[1]; P = solid.pieces(); C = P['shell_R'][0]
        cup = body[q['F'][:, 0]] == body[cKDTree(q['V']).query(C[np.argmax(np.linalg.norm(C-P['arm_R'][0].mean(0), axis=1)*(cKDTree(q['V']).query(C)[0] < .5))])[1]]
        import trimesh; near = trimesh.proximity.closest_point(trimesh.Trimesh(q['V'], q['F'][~cup], process=False), q['V'][q['F'][cup]].mean(1))[1] < 1.6              # walls that touch the hinge would flicker through it
        q['veil'] = [(q['V']+q['u'], q['F'][cup][~near], q['V'])]; q['F'] = q['F'][~cup]; v = q['V'][np.unique(q['F'])]; q['box'] = np.array([v.min(0), v.max(0)-[0, 0, 12]]); q['zoom'] = 1.25; q['view'] = (1, .5, .45)
    if key.startswith('arm_'):
        import arm
        go = q['u'][np.linalg.norm(q['V']-arm.slide(arm.BALL0[None], arm.OUT_MAX)[0], axis=1) < 6].mean(0); half = lambda n: solid.cut(n, (0, 0, 0), (1, 0, 0))[:2]
        q['extra'] += [(V+go, F, V) for V, F, *_ in (arm.out(c+'_R', arm.OUT_MAX) for c in arm.CUPS)]+[half('steel_front'), half('steel_back')]; q['veil'] = [half('mesh')]; q['zoom'] = 1.05
    return q
def film(key):
    q = dress(key, pickle.loads((solid.OUT/f'{key}.pkl').read_bytes())); q['size'] = (1200, 880); F = []
    for i in range(N+1): t = i/N; f = io.BytesIO(); solid.draw(q, f, t*t*(3-2*t), still=True); F.append(key_(white(Image.open(f)), top=key == 'band_pocket'))
    movie([F[0]]*8+F+[F[-1]]*18+F[::-1], ROOT/f'docs/video/test_{key}.mp4'); keep(F[-1], ROOT/f'docs/img/test_{key}.webp', quality=88, method=6); print(key, flush=True)
def fall(key):
    "the whole pair lands, about 80 times slower than real: the real parts follow the chain of fea/landing.py. The cups are see-through, so that you see the hinges"
    import arm
    D = np.load(solid.OUT/f'{key}.npz'); P = solid.pieces(); P0, by = D['rest'], float(D['out'])-solid_geo()['SHOW']; S = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P0, axis=0), axis=1))]; mid = (S[1:]+S[:-1])/2
    angle = lambda p: np.unwrap(np.arctan2(*np.diff(p, axis=0).T[::-1])); A0 = angle(P0); along = lambda s, p: np.c_[np.interp(s, S, p[:, 0]), np.interp(s, S, p[:, 1])]; fine = np.linspace(0, S[-1], 4000); tree = cKDTree(along(fine, P0)); flip = lambda V: V*[-1, 1, 1]
    lift = P0[0]-arm.slide(arm.BALL0[None], by)[0][[0, 2]]; assert abs(lift[0]) < .3, lift                                      # the arms are further out here than in the drawing, so the band sits higher
    band_, cups, glow = [], [], ('socket_in', 'socket_out')
    for n, (V, F, _) in P.items():
        c, side = n[:-2], 1 if n.endswith('_R') else -1
        if c in ('arm', 'shoulder', 'cover', 'lid_screw', 'slide_ring') or n in ('mesh', 'steel_front', 'steel_back'):
            if c == 'arm': V = arm.slide(V, by) if side > 0 else flip(arm.slide(flip(V), by))
            V = V+[0, 0, lift[1]]; s = fine[tree.query(V[:, [0, 2]])[1]]
            if c in ('shoulder', 'cover', 'lid_screw', 'slide_ring'): e = np.flatnonzero(D['kind'] == 1); e = e[e < len(A0)/2] if side > 0 else e[e > len(A0)/2]; s = np.full(len(V), mid[e].mean())             # stiff: it moves as one
            band_.append((n, V, F, s, V[:, [0, 2]]-along(s, P0)))
        elif c in ('shell', 'face', 'foam', 'baffle', 'frame', 'driver', *glow): cups.append((n, V, F, 0 if side > 0 else 1, V[:, [0, 2]]-arm.BALL0[[0, 2]]*[side, 1]+D['pin']*[side, 1]))
    def turned(p, a): c, s = np.cos(a), np.sin(a); return np.c_[c*p[:, 0]-s*p[:, 1], s*p[:, 0]+c*p[:, 1]]
    def pose(i, up=0.):
        "every piece at this moment: name, points, faces, share of its strength"
        p = D['pos'][i]+[0, up]; dA = angle(p); dA += 2*np.pi*np.round((A0-dA).mean()/2/np.pi); dA = dA-A0; out = []
        for n, V, F, s, r in band_: q = along(s, p)+turned(r, np.interp(s, mid, dA)); out.append((n, np.c_[q[:, 0], V[:, 1], q[:, 1]], F, np.interp(s, S[1:-1], D['use'][i]) if n[:3] in ('arm', 'ste') else np.zeros(len(V))))
        for n, V, F, j, r in cups: q = D['cup'][i, j]+[0, up]+turned(r, D['turn'][i, j]); out.append((n, np.c_[q[:, 0], V[:, 1], q[:, 1]], F, np.full(len(V), D['hinge'][i, j] if n[:-2] in glow else 0.)))
        return out
    most = np.maximum(D['hinge'].max(1), D['use'][:, D['kind'][1:] == 0].max(1)); worst = int(np.argmax(most >= 1)) if most.max() >= 1 else int(np.argmax(most))               # the film waits a moment where the first part gives way
    while most[worst] >= 1 and worst+1 < len(most) and most[worst+1] > most[worst]: worst += 1
    speed = np.sqrt(2*9810*1200)*float(D['t'][1]-D['t'][0]); show = [(0, k*speed) for k in range(16, 0, -1)]+[(i, 0) for i in range(len(D['t']))]
    lo, hi = np.full(3, 1e9), np.full(3, -1e9)
    for i, up in show[::4]:
        for _, V, *_ in pose(i, up): lo, hi = np.minimum(lo, V.min(0)), np.maximum(hi, V.max(0))
    lo[2] = -4; a, b = solid.box((lo[0]-30, -70, -4), (hi[0]+30, 70, 0))[:2]
    def picture(i, up):
        K = pose(i, up); body = [k for k in K if k[0][:-2] in ('arm', *glow) or k[0].startswith('steel')]; veil = [k[1:3] for k in K if k[0][:-2] in ('shell', 'face', 'baffle') or k[0] == 'mesh']; rest = [k[1:3] for k in K if k[0][:-2] in ('foam', 'shoulder', 'cover', 'lid_screw', 'slide_ring', 'driver')]
        n = np.cumsum([0]+[len(k[1]) for k in body]); V = np.vstack([k[1] for k in body]); f = io.BytesIO()
        solid.draw(dict(V=V, u=0*V, F=np.vstack([k[2]+m for k, m in zip(body, n)]), use=np.concatenate([k[3] for k in body]), extra=[*rest, (a, b)], veil=veil, view=(.22, 1, .2), up=(0, 0, 1), zoom=1.15, size=(1200, 880), box=np.array([lo, hi])), f); return key_(white(Image.open(f)), top=True)
    F = [picture(*q) for q in show]; still = F[16+worst]; movie(F[:16+worst]+[still]*16+F[16+worst:], ROOT/f'docs/video/test_{key}.mp4'); keep(still, ROOT/f'docs/img/test_{key}.webp', quality=88, method=6); print(key, 'worst after', round(1000*float(D['t'][worst]), 1), 'ms', flush=True)
if __name__ == '__main__':
    new = lambda f: not (v := ROOT/f'docs/video/test_{f.stem}.mp4').exists() or v.stat().st_mtime < f.stat().st_mtime
    for key in sys.argv[1:] or [f.stem for f in sorted([*solid.OUT.glob('*.pkl'), *solid.OUT.glob('landing_*.npz')]) if new(f)]: (fall if key.startswith('landing_') else film)(key)
