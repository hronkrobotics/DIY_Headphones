"""Lists the places where two parts face each other with little air between them. Parts that only just miss each other on the screen jam once they are printed.
    .venv/Scripts/python fea/export.py, then .venv-fea/Scripts/python cad/air.py [limit in mm]
Parts that touch on purpose do not show up. The gaps that are small on purpose are in TOLERANCES.md."""
import os, pathlib, sys, numpy as np; from scipy.spatial import cKDTree
ROOT = pathlib.Path(__file__).resolve().parent.parent; LIMIT = float(sys.argv[1]) if len(sys.argv) > 1 else .2; DENSE = 9.          # points per mm2
Z = np.load(os.environ.get('PIECES', ROOT/'cad/out/fea/pieces.npz')); names = sorted({k.split('|')[0] for k in Z.files if '|' in k}); rng = np.random.default_rng(1)
def points(V, F):
    "evenly spread points on a surface, with the direction that points out of the part"
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; n = np.cross(b-a, c-a); A = np.linalg.norm(n, axis=1)/2; k = np.repeat(np.arange(len(F)), rng.poisson(A*DENSE)); u, v = rng.random((2, len(k))); m = u+v > 1; u[m], v[m] = 1-u[m], 1-v[m]
    return a[k]+u[:, None]*(b-a)[k]+v[:, None]*(c-a)[k], n[k]/np.maximum(2*A[k], 1e-12)[:, None]
if __name__ == '__main__':
    P, N, O = [], [], []
    for i, n in enumerate(names): p, q = points(Z[n+'|v'], Z[n+'|f']); P.append(p); N.append(q); O.append(np.full(len(p), i))
    P, N, O = np.vstack(P), np.vstack(N), np.concatenate(O); i, j = cKDTree(P).query_pairs(LIMIT+.35, output_type='ndarray').T; k = O[i] != O[j]; i, j = i[k], j[k]; k = (N[i]*N[j]).sum(1) < -.9; i, j = i[k], j[k]
    d = P[j]-P[i]; g = (d*(N[i]-N[j])).sum(1)/2; side = np.linalg.norm(d-g[:, None]*N[i], axis=1); k = (side < .35) & (g > -.3) & (g < LIMIT); i, j, g = i[k], j[k], g[k]; rows = {}
    for a, b in {tuple(sorted(q)) for q in zip(O[i], O[j])}:
        m = ((O[i] == a) & (O[j] == b)) | ((O[i] == b) & (O[j] == a)); near = m & (np.abs(g) > .02); q = np.unique(i[near])
        if len(q) < 4: continue
        at = P[i[near]]; low = at[np.argsort(np.abs(g[near]))[:max(1, len(at)//10)]].mean(0); rows[names[a], names[b]] = (float(np.percentile(g[near], 5)), float(np.median(g[near])), len(q)/DENSE, low.round(1).tolist())
    print('parts                              least  usual gap mm   on mm2   near')
    for (a, b), (lo, mid, area, at) in sorted(rows.items(), key=lambda q: q[1][0]): print(f'{a:16s} {b:16s} {lo:6.2f} {mid:6.2f} {area:13.1f}   {at}')
