"""Overhangs and thin walls of the STL files, in the way they lie on the printer. Runs in the Blender Python:  .venv-blender/Scripts/python cad/printcheck.py"""
import bpy, glob, os, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
def load(f):
    d = np.fromfile(f, dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]), offset=84); return d['v'].reshape(-1, 3, 3).astype(float)
rng = np.random.default_rng(1); print(f"{'part':14s}{'size mm':>20s}{'bed cm2':>9s}{'steep cm2':>10s}{'thin <0.8':>10s}{'thinnest 1%':>12s}")
for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out/stl/*.stl'))):
    T = load(f); n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); A = np.linalg.norm(n, axis=1)/2; k = A > 1e-9; T, n, A = T[k], n[k]/(2*A[k][:, None]), A[k]; z = T[:, :, 2]
    bed = A[(n[:, 2] < -.99) & (z.max(1) < .05)].sum(); down = (n[:, 2] < -np.sin(np.radians(52))) & (z.min(1) > .25); tree = BVHTree.FromPolygons(T.reshape(-1, 3).tolist(), [(3*i, 3*i+1, 3*i+2) for i in range(len(T))])
    pick = rng.choice(len(T), 6000, p=A/A.sum()); u = rng.random((6000, 2)); u[u.sum(1) > 1] = 1-u[u.sum(1) > 1]; P = T[pick, 0]+u[:, :1]*(T[pick, 1]-T[pick, 0])+u[:, 1:]*(T[pick, 2]-T[pick, 0]); th = []; where = []
    for p, m in zip(P, n[pick]):
        h = tree.ray_cast(Vector(p-m*1e-3), Vector(-m)); d = h[3] if h[0] is not None else 99
        if h[0] is not None and h[1].dot(Vector(-m)) > .5: th.append(d); where.append(p)
    th = np.array(th); where = np.array(where); s = T.reshape(-1, 3); lo = th < .8
    print(f"{os.path.basename(f)[:-4]:14s}{' x '.join(f'{v:.0f}' for v in np.ptp(s, axis=0)):>20s}{bed/100:9.1f}{A[down].sum()/100:10.1f}{100*lo.mean():9.1f}%{np.percentile(th, 1):11.2f}", '  thin at '+str(where[lo].mean(0).round().astype(int).tolist()) if lo.mean() > .004 else '')
