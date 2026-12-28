"""Finite elements for the real parts, with the print direction of each part. Units: mm, N, MPa, s, tonnes.
Every experiment uses the same three steps:   m = Model([...pieces...], faces={...});   r = m.press(...) or m.drop(...);   r.save(...)
Pieces come from fea/export.py. Names end with _R / _L (right and left cup), the band has shoulder_R, arm_R, rail_front, mesh ...
World: x to the right ear, y to the front, z up, the ears lie on z = 0."""
import hashlib, json, pickle, os, pathlib, sys, time
os.environ.setdefault('MKL_NUM_THREADS', '8')
import numpy as np, scipy.sparse as sp
from scipy.spatial import cKDTree
import ngsolve as ng, netgen.meshing as nm
ng.SetNumThreads(8); ng.ngsglobals.msg_level = 0
ROOT = pathlib.Path(__file__).resolve().parent.parent; OUT = ROOT/'cad/out/fea'; G = 9810.
sys.path.append(str(ROOT/'render')); from shoot import model, put
# From makers' data sheets for printed bars. E, S: stiffness and tensile strength along the layers, Ez, Sz: across them. The shear strength between layers is an estimate, 0.7 times the strength across them.
# PET-CF: E and Ez are the stiffness in bending (5320 and 2210), because every arm and hinge here is bent. Pulled, a bar gives 4730 and 2160.
# B, Bz: elastic stress at which a part cracks from one single knock. A plastic yields before it breaks, so this is sqrt(E * S * stretch at break), lowered a little because knocks are fast (stretch at break: PET-CF 4.5 / 2.4 %, ASA 9.2 / 4.6 %)
PETCF = dict(E=5300., Ez=2200., nu=.38, S=74., Sz=35., B=125., Bz=41., rho=1.29e-9); ASA = dict(E=2450., Ez=2120., nu=.38, S=37., Sz=31., B=75., Bz=45., rho=1.07e-9)
TPU = dict(E=35., Ez=35., nu=.47, S=30., Sz=15., B=60., Bz=30., rho=1.21e-9); STEEL = dict(E=2e5, Ez=2e5, nu=.3, S=600., Sz=600., B=1000., Bz=1000., rho=7.85e-9); FOAM = dict(E=.3, Ez=.3, nu=.2, S=9., Sz=9., B=9., Bz=9., rho=1e-10)
# hard spring steel strip: starts to bend for good at 1000 to 1500 MPa, depending on what you get. The lowest is used here
SPRING = dict(E=1.93e5, Ez=1.93e5, nu=.3, S=1000., Sz=1000., B=1300., Bz=1300., rho=7.9e-9)
MATERIAL = dict(shell=ASA, face=ASA, baffle=ASA, arm=PETCF, steel=SPRING, shoulder=PETCF, cover=PETCF, socket=PETCF, cradle=PETCF, usb=PETCF, clamp=PETCF, pad=TPU, slide=TPU, mesh=TPU, oring=TPU, spacers=STEEL, screws=STEEL, tray=STEEL, lid=STEEL, set=STEEL, battery=ASA, driver=STEEL, charger=ASA, foam=FOAM, frame=ASA, switch=STEEL, button=STEEL, rod=STEEL)
MESH = [float(q) for q in os.environ.get('MESH', '1').split(',')]; USUAL = MESH == [1.]        # MESH=1.42 makes all elements 1.42 times as long, to see how much a result depends on them (fea/mesh.py). MESH=1,.6,.6 has one factor for each body. Such results go to cad/out/fea/mesh_1.42
LOAD = ['#d8dce1', '#f0c0a0', '#ea8a4e', '#cf4a14', '#6b1a04']               # colours of the pictures: no load to the limit
def room(gb=float(os.environ.get('ROOM', 5)), most=900):
    "waits until the computer has this much free memory, so that several experiments at once do not choke it"
    import ctypes; t = time.time(); told = False
    if not hasattr(ctypes, 'windll'): return
    class Memory(ctypes.Structure): _fields_ = [('size', ctypes.c_ulong), ('load', ctypes.c_ulong)]+[(k, ctypes.c_ulonglong) for k in ('total', 'free', 'page', 'pagefree', 'virtual', 'virtualfree', 'more')]
    m = Memory(size=ctypes.sizeof(Memory))
    while ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)) and m.free < gb*2**30 and time.time()-t < most:
        if not told: print(f'    waiting for {gb:.0f} GB of free memory', flush=True); told = True
        time.sleep(4)
FILE = pathlib.Path(os.environ.get('PIECES', OUT/'pieces.npz'))             # written by export.py
def pieces():
    OUT.mkdir(parents=True, exist_ok=True)
    if not FILE.exists(): return {}
    z = np.load(FILE); return {k[:-2]: (z[k], z[k[:-2]+'|f'], z[k[:-2]+'|z']) for k in z.files if k.endswith('|v')}
def cup(side):
    "4 x 3 matrix: cup frame (x to the front, y up, z away from the head) to world"
    z = np.load(FILE); return z[next(k for k in z.files if k.endswith(f'_{side}|cup'))]
def stiffness(m, axis):
    "6 x 6 stiffness of a printed plastic whose layers are stacked along axis, for strains xx yy zz 2yz 2xz 2xy"
    E, Ez, nu = m['E'], m['Ez'], m['nu']; S = np.zeros((6, 6)); S[0, 0] = S[1, 1] = 1/E; S[2, 2] = 1/Ez; S[0, 1] = S[1, 0] = S[0, 2] = S[2, 0] = S[1, 2] = S[2, 1] = -nu/E; S[5, 5] = 2*(1+nu)/E; S[3, 3] = S[4, 4] = 2*(1+nu)/Ez; C = np.linalg.inv(S)
    n = np.array(axis, float); n /= np.linalg.norm(n); a = np.cross(n, [1, 0, 0] if abs(n[0]) < .8 else [0, 1, 0]); a /= np.linalg.norm(a); Q = np.array([a, np.cross(n, a), n]); I = [(0, 0), (1, 1), (2, 2), (1, 2), (0, 2), (0, 1)]; T = np.zeros((6, 6))   # strain in the axes of the print
    for i, (p, q) in enumerate(I):
        for j, (r, s) in enumerate(I): T[i, j] = (Q[p, r]*Q[q, s]+(Q[p, s]*Q[q, r] if r != s else 0))*(1 if p == q else 2)/(1 if r == s else 2)
    return T.T@C@T, Q
def gaps(P, v, T, eps, n=1500):
    "share of each piece that the tetrahedra miss, and where. Where two surfaces nearly touch, the mesher may take them for one and throw away what lies between them. Pieces should overlap by 0.4 mm or more, or keep that distance"
    import pyvista as pv; g = pv.UnstructuredGrid({pv.CellType.TETRA: np.asarray(T)}, np.asarray(v, float)); rng = np.random.default_rng(1); out = {}
    for i, p in enumerate(P):
        a, b = p[0].min(0), p[0].max(0); s = pv.PolyData(np.asarray(p[0], float), np.c_[np.full(len(p[1]), 3), p[1]].ravel()); x = np.zeros((0, 3))
        for _ in range(12):                                                    # points well inside the piece
            q = pv.PolyData(rng.uniform(a, b, (4*n, 3))); q = pv.PolyData(q.points[q.select_interior_points(s, check_surface=False)['selected_points'] > 0])
            if q.n_points: x = np.vstack([x, q.points[np.abs(q.compute_implicit_distance(s)['implicit_distance']) > eps+.1]])
            if len(x) >= n: break
        if len(x) and (miss := np.atleast_1d(g.find_containing_cell(x)) < 0).mean() > .01: out[i] = float(miss.mean()), x[miss].mean(0).round(1).tolist()
    return out
def tets(names, edge, eps=.08, P=None):
    "tetrahedra that fill the pieces. Pieces that touch or overlap stick together. The later piece in the list wins where two overlap"
    edge = round(edge, 6); P = P or pieces(); P = [P[n] if isinstance(n, str) else n for n in names]; key = hashlib.md5(b''.join(np.round(v, 3).tobytes()+f.tobytes() for v, f, *_ in P)+f'{edge} {eps}'.encode()).hexdigest()[:12]; f = OUT/f'mesh_{key}.npz'
    if not f.exists():
        import pytetwild, pyvista as pv; t = time.time(); title = '+'.join(n if isinstance(n, str) else 'body' for n in names)
        V = np.vstack([p[0] for p in P]).astype(float); k = np.cumsum([0]+[len(p[0]) for p in P]); F = np.vstack([p[1]+o for p, o in zip(P, k)]).astype(np.int32)
        for e, l in ((1., 1.), (.8, 1.), (.9, .95), (.7, .95)):                                                                          # the first mesh without a gap is good
            v, T = pytetwild.tetrahedralize(V, F, edge_length_abs=l*edge, epsilon=e*eps/np.linalg.norm(np.ptp(V, axis=0)), num_threads=8, quiet=True, stop_energy=20.)[:2]; vol = np.einsum('ij,ij->i', np.cross(v[T[:, 1]]-v[T[:, 0]], v[T[:, 2]]-v[T[:, 0]]), v[T[:, 3]]-v[T[:, 0]])/6; T = T[np.abs(vol) > 1e-7]
            hole = {names[i] if isinstance(names[i], str) else names[i][3]: g for i, g in gaps(P, v, T, eps).items()}
            if not hole: break
            print(f'  mesh {title}: not whole, once more', {n: f'{100*g[0]:.0f} % missing around {g[1]}' for n, g in hole.items()}, f'{time.time()-t:.0f} s', flush=True)
        else: raise RuntimeError(f'no mesh without gaps, let these pieces overlap more: {hole}')
        c = v[T].mean(1); own = np.full(len(T), -1)
        for i, p in enumerate(P): s = pv.PolyData(p[0].astype(float), np.c_[np.full(len(p[1]), 3), p[1]].ravel()); own[pv.PolyData(c).select_interior_points(s, check_surface=False)['selected_points'] > 0] = i
        lost = own < 0; own[lost] = own[~lost][cKDTree(c[~lost]).query(c[lost])[1]] if lost.any() else own[lost]; u, T = np.unique(T, return_inverse=True); g = f.with_name(f'{os.getpid()}_{f.name}'); np.savez_compressed(g, v=v[u], t=T.reshape(-1, 4), own=own)
        try: g.replace(f)
        except PermissionError: g.unlink(missing_ok=True)                        # another run is reading the same file, and it has the same content
        print(f'  mesh {title}: {T.size//4} tetrahedra, {time.time()-t:.0f} s', flush=True)
    z = np.load(f); return z['v'], z['t'], z['own']
class Model:
    """bodies: a list; each entry is a list of pieces that stick together, separate entries can slide on each other (contact).
    faces: {name: f(c, n, who)}: c centres and n outward normals of all surface triangles (arrays), who = piece names; returns a mask. The rest is called skin0, skin1 .. after its body.
    edge and eps: one number, or one for each body.
    Pieces can also come from cut(), shift(), rod(), box(). mats {name or number of a piece: material} overrides MATERIAL"""
    def __init__(self, bodies, faces={}, edge=3., order=2, mats={}, eps=.08):
        P = pieces(); V, T, W = [], [], []; self.names = []; off = 0
        for b in bodies:
            e, thin = (q if np.isscalar(q) else q[len(V)] for q in (edge, eps)); v, t, own = tets(b, e*MESH[min(len(V), len(MESH)-1)], thin, P=P); V.append(v); T.append(t+off); W.append(own+len(self.names)); off += len(v); self.names += [n if isinstance(n, str) else n[3] if n[3] not in self.names and n[3] != 'body' else f'{n[3]}{len(self.names)+i}' for i, n in enumerate(b)]
        body = np.concatenate([np.full(len(t), i) for i, t in enumerate(T)]); self.V, self.T, self.own = np.vstack(V), np.vstack(T), np.concatenate(W); flat = [p for b in bodies for p in b]
        self.mat = [mats.get(i, mats.get(n)) or MATERIAL[n.split('_')[0]] for i, n in enumerate(self.names)]; self.axis = [(P[p] if isinstance(p, str) else p)[2] for p in flat]; self.C, self.Q = zip(*(stiffness(m, a) for m, a in zip(self.mat, self.axis)))
        F = np.vstack([self.T[:, k] for k in ((1, 2, 3), (0, 3, 2), (0, 1, 3), (0, 2, 1))]); opp = np.concatenate([self.T[:, k] for k in range(4)]); el = np.tile(np.arange(len(self.T)), 4); _, i, n = np.unique(np.sort(F, 1), axis=0, return_index=True, return_counts=True); i = i[n == 1]; F, opp, el = F[i], opp[i], el[i]
        N = np.cross(self.V[F[:, 1]]-self.V[F[:, 0]], self.V[F[:, 2]]-self.V[F[:, 0]]); wrong = np.einsum('ij,ij->i', N, self.V[opp]-self.V[F[:, 0]]) > 0; F[wrong] = F[wrong][:, [0, 2, 1]]; N[wrong] *= -1; A = np.linalg.norm(N, axis=1); N /= np.maximum(A, 1e-12)[:, None]
        self.F, self.Fel, self.tag = F, el, np.array([f'skin{b}' for b in body[el]], dtype=object); c = self.V[F].mean(1); who = np.array(self.names, dtype=object)[self.own[el]]; self.area = {}
        for k, f in faces.items(): q = f(c, N, who) & np.array([str(t).startswith('skin') for t in self.tag]); assert q.any(), f'no surface found for {k}'; self.tag[q] = k; self.area[k] = A[q].sum()/2
        m = nm.Mesh(dim=3); m.AddPoints(self.V); tags = sorted(set(self.tag))
        for i, t in enumerate(tags): m.Add(nm.FaceDescriptor(surfnr=i+1, domin=1, domout=0, bc=i+1)); m.AddElements(dim=2, index=i+1, data=F[self.tag == t].astype(np.int32), base=0); m.SetBCName(i, t)
        for i, n in enumerate(self.names): m.AddElements(dim=3, index=i+1, data=self.T[self.own == i].astype(np.int32), base=0); m.SetMaterial(i+1, n)
        self.mesh = ng.Mesh(m); self.order = order; self.emap = np.concatenate([np.flatnonzero(self.own == i) for i in range(len(self.names))]); p = self.V[self.T]; self.vol = np.abs(np.einsum('ij,ij->i', np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0]), p[:, 3]-p[:, 0]))/6
        self.CC = ng.CF(tuple(self.mesh.MaterialCF({n: float(C[i, j]) for n, C in zip(self.names, self.C)}) for i in range(6) for j in range(6)), dims=(6, 6)); self.rho = self.mesh.MaterialCF({n: q['rho'] for n, q in zip(self.names, self.mat)})
        ir = ng.IntegrationRule(points=[(1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, 0)], weights=[1/24]*4); self.pts = self.mesh.MapToAllElements({ng.TET: ir}, ng.VOL); at = np.array(ng.CF((ng.x, ng.y, ng.z))(self.pts)).reshape(-1, 4, 3); near = np.linalg.norm(at[:, :, None]-self.V[self.T[self.emap]][:, None], axis=3); assert near.min(2).max() < 1e-6; corner = self.T[self.emap][np.arange(len(at))[:, None], near.argmin(2)]
        u, inv = np.unique(np.c_[np.repeat(self.own[self.emap], 4), corner.ravel()], axis=0, return_inverse=True); self.no, self.nv = u.T; w = np.repeat(self.vol[self.emap], 4)/4; self.nw = np.bincount(inv.ravel(), w); self.avg = sp.csr_matrix((w/self.nw[inv.ravel()], (inv.ravel(), np.arange(len(w)))))      # one point per piece and corner
    def mass(self, piece=None): return sum(float(self.vol[self.own == i].sum()*q['rho'])*1e6 for i, (n, q) in enumerate(zip(self.names, self.mat)) if piece in (None, n))
    def strain(self, u, large=False):
        D = ng.Grad(u); e = .5*(D+D.trans+(D.trans*D if large else ng.CF((0,)*9, dims=(3, 3)))); return ng.CF((e[0, 0], e[1, 1], e[2, 2], 2*e[1, 2], 2*e[0, 2], 2*e[0, 1]))
    def load_of(self, s, large=False, once=False):
        "how much of its strength each point uses and the stresses (MPa): along the layers, across them, shear between them. 1 = starts to deform for good, or with once=True: cracks from a single knock"
        e = self.avg@np.array(self.strain(s, large)(self.pts)).reshape(-1, 6); use = np.zeros(len(e)); st = np.zeros((len(e), 3))
        for i, (C, Q, m) in enumerate(zip(self.C, self.Q, self.mat)):
            k = self.no == i; q = e[k]@C; S = np.stack([q[..., [0, 5, 4]], q[..., [5, 1, 3]], q[..., [4, 3, 2]]], -2); L = Q@S@Q.T; mid, r = (L[..., 0, 0]+L[..., 1, 1])/2, np.hypot((L[..., 0, 0]-L[..., 1, 1])/2, L[..., 0, 1]); along = np.maximum(mid+r, (r-mid)/1.3); z, t = L[..., 2, 2], np.hypot(L[..., 0, 2], L[..., 1, 2])
            a, b = (m.get('B', m['S']), m.get('Bz', m['Sz'])) if once else (m['S'], m['Sz']); use[k] = np.maximum(along/a, np.sqrt((np.maximum(z, 0)/b)**2+(t/(.7*b))**2)); st[k] = np.stack([along, z, t], -1)
        return use, st
    def _space(self, fix, move):
        d = {a: '|'.join([n for n, w in fix.items() if a in w]+[n for n, w in move.items() if w['xyz'.index(a)] is not None]) for a in 'xyz'}; return ng.VectorH1(self.mesh, order=self.order, **{'dirichlet'+a: v for a, v in d.items() if v})
    def press(self, fix={}, loads={}, move={}, springs={}, contact=(), large=False, steps=1, hard=5e3, soft=.01, reach=.5, tiny=1e-10, tol=None, noise=0., quiet=True, watch=None):
        """slow loading. fix {face: 'xyz' or 'x' ..}, loads {face: total force (x, y, z)} or {face: function(x, y, z) -> force per mm2}, move {face: (dx, None, dz)} in mm,
        springs {face: total stiffness (kx, ky, kz)}, contact [(face, face) or (face, face, b)] without friction. b in N/mm3: a weak bond such as .02 that keeps loose parts in place; above 1 it means wedged: the two faces keep their distance with this stiffness (500 is firm), the first face should be the finer one, large=True for big movements. reach: faces further apart than this never touch. steps: a number or a list of load shares such as [.05, .2, .5, 1]. watch(result, share of the load) is called after every step. Returns a Result; .force {face: (x, y, z)} holds the force in N at every fixed or moved face. With contact, moving a face works much better than loading it"""
        room(); fes = self._space(fix, move); u, v = fes.TnT(); g = ng.GridFunction(fes); s = ng.Parameter(0.); a = ng.BilinearForm(fes, symmetric=False); X = ng.CF((ng.x, ng.y, ng.z)); con, ties = [], []
        e = self.strain(u, large); a += ng.Variation(.5*ng.InnerProduct(self.CC*e, e)*ng.dx)
        for n, F in loads.items(): a += ng.Variation(-s*ng.InnerProduct((ng.CF(tuple(float(q) for q in F))/self.area[n]) if not callable(F) else ng.CF(F(ng.x, ng.y, ng.z)), u)*ng.ds(n))
        for n, k in springs.items(): a += ng.Variation(.5*sum(float(k[i])/self.area[n]*u[i]*u[i] for i in range(3))*ng.ds(n))
        if contact: a += ng.Variation(.5*tiny*ng.InnerProduct(u, u)*ng.dx)
        for p, q, *bond in contact:
            b = bond[0] if bond else 0; P, Q = self.mesh.Boundaries(p), self.mesh.Boundaries(q); D = u-u.Other(); nn = ng.specialcf.normal(3); face = lambda d, gap: ng.IfPos(-.7-nn*nn.Other(), ng.IfPos(.64-(d*d-gap*gap), 1., 0.), 0.)
            if b: c = ng.ContactBoundary(P, Q); d0 = X-X.Other(); c.AddEnergy(face(d0, d0*nn)*.5*(b*(D*nn)**2+min(b, .02)*(D*D))); ties.append(c)               # only along the normal: a bond across a gap would resist turning
            if b <= 1: c = ng.ContactBoundary(P, Q); d0 = X-X.Other()+D; gap = d0*nn; x = gap/soft; deep = ng.IfPos(x-30, gap, soft*ng.log(1+ng.exp(ng.IfPos(x-30, 0*x, x)))); c.AddEnergy(face(d0, gap)*.5*hard*deep*deep); con.append(c)
        for c in ties: c.Update(g, a, 4, reach)
        r, w, D0 = (g.vec.CreateVector() for _ in range(3)); hist = []; share = [i/steps for i in range(1, steps+1)] if np.isscalar(steps) else list(steps); old = []; n1 = fes.ndof//3; val = g.vec.FV().NumPy(); goal = np.zeros(fes.ndof); held = {}; tol = tol or (1e-3 if con else 1e-5); most = 1e-3
        for n, d in move.items():
            for i in range(3):
                if d[i] is not None: h = ng.GridFunction(fes); h.components[i].Set(d[i], definedon=self.mesh.Boundaries(n)); goal += h.vec.FV().NumPy()
        solve = lambda: a.mat.Inverse(fes.FreeDofs(), inverse='sparsecholesky')
        with ng.TaskManager():
            for k, now in enumerate(share, 1):
                s.Set(now)
                if len(old) > 1: val[:] = old[-1][1]+(now-old[-1][0])/(old[-1][0]-old[-2][0])*(old[-1][1]-old[-2][1])            # go on in the same direction
                else:                                                                                                                # first guess: as if everything were linear
                    for c in con: c.Update(g, a, 4, reach)
                    D0.FV().NumPy()[:] = goal*(now-(old[-1][0] if old else 0)); a.Apply(g.vec, r); a.AssembleLinearization(g.vec); r.data += a.mat*D0; w.data = solve()*r; f = 1. if move or not con else min(1., .3*reach/max(1e-12, np.abs(w.FV().NumPy()).max())); g.vec.data += D0-f*w
                for it in range(60):
                    for c in con: c.Update(g, a, 4, reach)
                    a.Apply(g.vec, r); a.AssembleLinearization(g.vec); w.data = solve()*r; size = abs(ng.InnerProduct(w, r))**.5; most = max(most, size); f = min(1. if it < 15 else .5, 3*reach/max(1e-12, np.abs(w.FV().NumPy()).max())) if con else 1.; g.vec.data -= f*w
                    if not quiet: print(f'    share {now} round {it}: {size:.3g}', flush=True)
                    if size < max(tol*most, noise) or (not large and not con): break
                else: raise RuntimeError(f'no balance found at load share {now} (left {size:.2g} of {most:.2g})')
                old.append((now, val.copy())); a.Apply(g.vec, r); q = np.array(r.FV().NumPy()); held = {n: [round(float(q[n1*i+np.unique(self.F[self.tag == n])].sum()), 2) for i in range(3)] for n in [*fix, *move]}
                res = Result(self, g, large, share=now); res.force = held; hist.append((now, res.peak))
                if watch: watch(res, now)
        res.history = hist; return res
    def drop(self, down, height=1200., add={}, dt=1e-5, tmax=8e-3, damp=4e-6, zone=4., every=4, floor=40., quiet=True):
        """falls from height (mm) onto a flat floor. floor: stiffness in N/mm per mm2 of contact, 40 = wooden floor, 1500 = concrete. down: direction of the fall in world axes. add {face: extra mass in g that rides on it}. Follows the first impact until it bounces off. zone: only points this close (mm) to the lowest one can touch the floor"""
        import pypardiso; room()
        fes = ng.VectorH1(self.mesh, order=self.order); u, v = fes.TnT(); K, M = ng.BilinearForm(fes), ng.BilinearForm(fes); K += ng.InnerProduct(self.CC*self.strain(u), self.strain(v))*ng.dx; M += self.rho*u*v*ng.dx
        for n, q in add.items(): M += q*1e-6/self.area[n]*u*v*ng.ds(n)
        with ng.TaskManager(): K.Assemble(); M.Assemble()
        csr = lambda A: (lambda i, j, x: sp.csr_matrix((np.array(x), (np.array(i), np.array(j))), shape=(fes.ndof,)*2))(*A.mat.COO()); K, M = csr(K), csr(M); d = np.array(down, float); d /= np.linalg.norm(d); nv = len(self.V); n1 = fes.ndof//3; h = self.V@d; top = h.max(); sv = np.unique(self.F); q = sv[h[sv] > top-zone]; an = np.zeros(nv); [np.add.at(an, self.F[:, i], np.linalg.norm(np.cross(self.V[self.F[:, 1]]-self.V[self.F[:, 0]], self.V[self.F[:, 2]]-self.V[self.F[:, 0]]), axis=1)/6) for i in range(3)]; own = np.arange(len(q)); cell = 1.
        while len(np.unique(own)) > 500: own = np.unique(np.floor(self.V[q]/cell).astype(int), axis=0, return_inverse=True)[1].ravel(); cell *= 1.25                       # at most 500 points that can touch the floor: the lowest one of each small cell, with the area of the whole cell
        area = np.bincount(own, an[q]); o = np.lexsort((-h[q], own)); q = q[o[np.r_[True, np.diff(own[o]) > 0]]]; area = area[area > 0] if len(area) != len(q) else area
        E = sp.csr_matrix((np.tile(d, len(q)), (np.concatenate([q+n1*i for i in range(3)]).reshape(3, -1).T.ravel(), np.repeat(np.arange(len(q)), 3))), shape=(fes.ndof, len(q))); gap0 = top-h[q]
        b, c = .3025, .6; A = sp.triu(M*(1/(b*dt**2))+K*(1+c*damp/(b*dt))).tocsr(); A.sort_indices(); A.sum_duplicates(); ps = pypardiso.PyPardisoSolver(mtype=2); ps.factorize(A); t0 = time.time(); Y = np.empty((fes.ndof, len(q)), 'f4')
        for i in range(0, len(q), 50): Y[:, i:i+50] = np.asarray(ps.solve(A, E[:, i:i+50].toarray())).reshape(fes.ndof, -1)                                                                    # in small portions, to save memory
        Cc = E.T@Y.astype('f8') if Y.size < 4e7 else np.vstack([E[:, [i]].T@Y for i in range(len(q))]).astype('f8'); Cc = (Cc+Cc.T)/2+np.diag(1/(floor*np.maximum(area, .05))); ps.set_phase(33); again = lambda f: np.asarray(ps._call_pardiso(A, f)).ravel()
        x = np.zeros(fes.ndof); vel = np.zeros(fes.ndof); [vel.__setitem__(slice(n1*i, n1*i+nv), d[i]*(2*G*height)**.5) for i in range(3)]; acc = np.zeros(fes.ndof); lam = np.zeros(len(q)); g = ng.GridFunction(fes); best = np.zeros(len(self.nv)); big = np.zeros((len(self.nv), 3)); hist = []; when = 0; ux = x; m = M.sum()/3
        for k in range(1, int(tmax/dt)+1):
            xp = x+dt*vel+dt*dt*(.5-b)*acc; vp = vel+dt*(1-c)*acc; free = again(M@(xp/(b*dt*dt))+damp*(K@(c/(b*dt)*xp-vp))); s = E.T@free-gap0; lam = squeeze(Cc, s, lam); y = free-Y@lam; an = (y-xp)/(b*dt*dt); x, vel, acc = y, vp+dt*c*an, an; F = lam.sum(); hist.append((k*dt*1e3, F))
            if k % every == 0:
                g.vec.FV().NumPy()[:] = x
                with ng.TaskManager(): use, st = self.load_of(g, once=True)
                if use.max() > best.max(): when, ux = k*dt*1e3, x.copy()
                up = use > best; best[up] = use[up]; big[up] = st[up]
            if k > 60 and F == 0 and max(f for _, f in hist[-60:]) == 0: break
        g.vec.FV().NumPy()[:] = ux; r = Result(self, g, False, use=best, st=big); r.time = when; r.history = hist; r.force = max(f for _, f in hist)
        if not quiet: print(f'    {len(hist)} steps, {time.time()-t0:.0f} s, highest force {r.force:.0f} N, contact ends after {hist[-1][0]:.1f} ms')
        return r
def squeeze(C, s, x):
    "contact forces x >= 0 that keep all points above the floor: s - C x <= 0"
    on = (x > 0) | (s > 0); scale = np.trace(C)/len(C)*1e-9
    for _ in range(60):
        x = np.zeros(len(s))
        if on.any(): i = np.flatnonzero(on); x[i] = np.linalg.solve(C[np.ix_(i, i)]+scale*np.eye(len(i)), s[i])
        r = s-C@x; new = (on & (x > 0)) | (r > 1e-9)
        if (new == on).all(): break
        on = new
    return np.maximum(x, 0)
class Result:
    def __init__(self, m, g, large, share=1., use=None, st=None):
        self.m, self.share, self.g = m, share, g; self.u = np.array(g.vec.FV().NumPy()).reshape(3, -1)[:, :len(m.V)].T; self.use, self.st = (use, st) if use is not None else m.load_of(g, large); self.peak, self.where, self.parts = 0, None, {}
        for i, n in enumerate(m.names):
            k = np.flatnonzero(m.no == i); o = k[np.argsort(-self.use[k])]; j = o[min(np.searchsorted(np.cumsum(m.nw[o]), .5), len(o)-1)]; self.parts[n] = dict(use=round(float(self.use[j]), 3), at=m.V[m.nv[o[0]]].round(1).tolist(), MPa=dict(zip(('along', 'across', 'shear'), self.st[j].round(1).tolist())), moves=round(float(np.linalg.norm(self.u[m.nv[k]], axis=1).max()), 2))
        self.peak = max(p['use'] for p in self.parts.values())
    def __str__(self): return '\n'.join(f"    {n:14s} uses {100*p['use']:5.0f} % of its strength at {p['at']}  along {p['MPa']['along']} across {p['MPa']['across']} shear {p['MPa']['shear']} MPa, moves {p['moves']} mm" for n, p in self.parts.items())
    def look(self, view=(1, .6, .4), up=(0, 0, 1), scale=1., hide=(), zoom=1.25, size=(1500, 1100), mirror='', extra=()):
        "all that is needed to draw the result, also later. scale: movement drawn this much larger. mirror 'xy': draws the other quarters too. extra: more pieces (points, faces, points at the start), only drawn, not calculated"
        m = self.m; F = m.F[np.array([m.names[o] not in hide for o in m.own[m.Fel]])]; a = np.zeros(len(m.V)); np.maximum.at(a, m.nv, self.use); V, u = m.V, scale*self.u
        for ax in mirror: f = 1-2*np.eye(3)['xyz'.index(ax)]; V, u, F, a = np.vstack([V, V*f]), np.vstack([u, u*f]), np.vstack([F, F[:, ::-1]+len(V)]), np.r_[a, a]
        return dict(V=V, u=u, F=F, use=a, extra=[tuple(np.asarray(q) for q in e) for e in extra], view=view, up=up, zoom=zoom, size=size)
    def picture(self, file, **k): return draw(self.look(**k), file)
    def save(self, key, title, text, picture=True, **k):
        "writes fea/results/<key>.json, cad/out/fea/<key>.png and, for the films of fea/film.py, cad/out/fea/<key>.pkl"
        to = ROOT/'fea/results' if USUAL else OUT/('mesh_'+'_'.join(f'{q:g}' for q in MESH)); to.mkdir(exist_ok=True); put(to/f'{key}.json', json.dumps(dict(title=title, text=text, peak=round(self.peak, 3), scale=k.get('scale', 1), model=model(), parts=self.parts), indent=1).encode())
        if picture and USUAL: q = self.look(**k); put(OUT/f'{key}.pkl', pickle.dumps(q)); return draw(q, OUT/f'{key}.png')
def draw(q, file, t=1., still=False):
    "coloured picture of a result: light grey = no load, dark orange = at its limit. t: share of the load. still: the picture shows the same section for every t. q['veil']: pieces to look through, q['box']: two corners of what the picture shows"
    import pyvista as pv; from matplotlib.colors import LinearSegmentedColormap
    mesh = lambda V, F: pv.PolyData(np.asarray(V, float), np.c_[np.full(len(F), 3), F].ravel()); smooth = dict(feature_angle=35, split_vertices=True); veil = q.get('veil', []); at = lambda t: [(q['V']+t*q['u'], q['F'])]+[(v0[0]+t*(v-v0[0]) if v0 else v, f) for v, f, *v0 in [*q['extra'], *veil]]
    body, *rest = [mesh(*e) for e in at(t)]; body['use'] = np.clip(100*t*q['use'], 0, 100); p = pv.Plotter(off_screen=True, window_size=q['size'])
    p.add_mesh(body.compute_normals(**smooth), scalars='use', cmap=LinearSegmentedColormap.from_list('load', LOAD), clim=(0, 100), show_scalar_bar=False, smooth_shading=True, specular=.15, ambient=.25); [p.add_mesh(m.compute_normals(**smooth), color='#c9ced4', smooth_shading=True, specular=.1, ambient=.3, opacity=1. if i < len(q['extra']) else .3) for i, m in enumerate(rest)]
    P = q['box'] if 'box' in q else np.vstack([v for k in ((0, 1) if still else (t,)) for v, f in at(k)]); a, b = P.min(0), P.max(0); c = (a+b)/2; p.enable_anti_aliasing('ssaa'); p.camera_position = [tuple(c+np.array(q['view'])*400), tuple(c), q['up']]; p.enable_parallel_projection()
    p.reset_camera(bounds=np.stack([a, b], 1).ravel().tolist()); p.camera.zoom(q['zoom']); p.screenshot(file if hasattr(file, 'write') else str(file), transparent_background=True); p.close(); return file
def box(a, b, axis=(0, 0, 1), name='body'):
    "a block as a piece of its own, for tests, clamps and stamps"
    import trimesh; m = trimesh.creation.box(bounds=[a, b]); return np.array(m.vertices), np.array(m.faces), np.array(axis, float), name
def cut(piece, at, keep):
    "the part of a piece on one side of a plane through at; keep points to the side that stays"
    import manifold3d as mf; V, F, z = pieces()[piece] if isinstance(piece, str) else piece[:3]; q = mf.Manifold(mf.Mesh(np.asarray(V, np.float32), np.asarray(F, np.uint32))); k = np.array(keep, float); k /= np.linalg.norm(k); r = q.trim_by_plane(tuple(k), float(np.dot(k, at))).to_mesh(); return np.array(r.vert_properties[:, :3], float), np.array(r.tri_verts, int), z, piece if isinstance(piece, str) else (piece[3] if len(piece) > 3 else 'body')
def shift(piece, by): V, F, z = pieces()[piece] if isinstance(piece, str) else piece[:3]; return V+np.array(by, float), F, z, piece if isinstance(piece, str) else (piece[3] if len(piece) > 3 else 'body')
def rod(a, b, r, n=32, name='rod'):
    "a round bar from a to b, for clamps and stand-ins"
    import trimesh; m = trimesh.creation.cylinder(radius=r, segment=[a, b], sections=n); return np.array(m.vertices), np.array(m.faces), np.array(b, float)-np.array(a, float), name
