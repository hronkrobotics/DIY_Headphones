"""Meshes with texture coordinates: per-face CAD meshes, and the knitted parts (cushion, rails, canopy)."""
import numpy as np, math
from scipy.interpolate import CubicSpline
from params import *

def tess(shape, tol=.06, ang=.18):
    "vertices, triangles, true surface normals; every CAD face keeps its own vertices so edges stay sharp and curves stay smooth"
    from nanocct.StdPrs import StdPrs_ToolTriangulatedShape as Tool
    from nanocct.BRep import BRep_Tool
    from nanocct.BRepMesh import BRepMesh_IncrementalMesh
    from nanocct.TopLoc import TopLoc_Location
    from nanocct.TopAbs import TopAbs_Orientation as O
    BRepMesh_IncrementalMesh(shape.wrapped, tol, False, ang, True); V, F, M, k = [], [], [], 0
    for f in shape.faces():
        loc = TopLoc_Location(); t = BRep_Tool.Triangulation_s(f.wrapped, loc)
        if t is None: continue
        Tool.ComputeNormals_s(f.wrapped, t); n = t.NbNodes(); T = loc.Transformation(); back = f.wrapped.Orientation() == O.TopAbs_REVERSED
        v = np.array([(q.X(), q.Y(), q.Z()) for q in (t.Node(i+1).Transformed(T) for i in range(n))]); m = np.array([(q.X(), q.Y(), q.Z()) for q in (t.Normal(i+1).Transformed(T) for i in range(n))]); r = np.array([t.Triangle(i+1).Get() for i in range(t.NbTriangles())])-1
        if back: r = r[:, ::-1]
        g = np.cross(v[r[:, 1]]-v[r[:, 0]], v[r[:, 2]]-v[r[:, 0]]); g = g/(np.linalg.norm(g, axis=1, keepdims=True)+1e-12)
        if (g*m[r[:, 0]]).sum() < 0: m = -m
        V.append(v); F.append(r+k); M.append(m); k += n
    return np.vstack(V), np.vstack(F), np.vstack(M)
def grid(P, uv, closed_u=False, closed_v=False, flip=False):
    "surface from an array of points [u, v, 3]; the seam rows are doubled so textures run through"
    if closed_u: P = np.concatenate([P, P[:1]], 0); uv = np.concatenate([uv, uv[:1]+[1, 0]], 0)
    if closed_v: P = np.concatenate([P, P[:, :1]], 1); uv = np.concatenate([uv, uv[:, :1]+[0, 1]], 1)
    nu, nv = P.shape[:2]; i = np.arange(nu*nv).reshape(nu, nv); a, b, c, d = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel()
    F = np.vstack([np.c_[a, b, c], np.c_[a, c, d]]); V = P.reshape(-1, 3)
    if flip: F = F[:, ::-1]
    n = np.zeros_like(V); q = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]])
    for k in range(3): np.add.at(n, F[:, k], q)
    n = n.reshape(nu, nv, 3)
    if closed_u: n[0] += n[-1]; n[-1] = n[0]
    if closed_v: n[:, 0] += n[:, -1]; n[:, -1] = n[:, 0]
    n = n.reshape(-1, 3); n /= np.linalg.norm(n, axis=1, keepdims=True)+1e-12
    return V, F, n, uv.reshape(-1, 2)
# cross-section of the foam ring, from the opening round the front to the back: half width, half height, z
SEC = np.array([[24.5, 34.6, -2.2], [20.2, 30.6, -4.4], [CU_IN[0], CU_IN[1], -9.5], [19.6, 30.3, -15.8], [23.6, 34.2, -21.2], [29.0, 39.4, -23.8],
                [34.3, 44.5, -22.3], [38.5, 48.6, -17.6], [CU_A, CU_B, -11.6], [39.6, 49.6, -6.6], [37.6, 47.6, -3.1], [34.0, 44.0, -2.2]])
def sections(m):
    P = np.vstack([SEC, SEC[:1]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, [0, 2]], axis=0), axis=1))]
    return CubicSpline(s, P, bc_type='periodic')(np.linspace(0, s[-1], m, endpoint=False)), s[-1]
def cushion(nu=260, nv=96):
    S, length = sections(nv); t = np.radians(-90+360*np.arange(nu)/nu); c, s = np.cos(t), np.sin(t); P = np.zeros((nu, nv, 3))
    for j, (a, b, z) in enumerate(S):
        n = CU_N-.12*(a < 24); r = (abs(c/a)**n+abs(s/b)**n)**(-1/n); P[:, j] = np.c_[r*c, r*s, np.full(nu, z)]
    m = P[:, np.argmax(S[:, 0])]; w = np.linalg.norm(np.roll(m, -1, 0)-m, axis=1); u = np.r_[0, np.cumsum(w)[:-1]]/w.sum()
    return grid(P, np.stack(np.meshgrid(u, np.arange(nv)/nv, indexing='ij'), -1), True, True) + ((w.sum(), length),)
