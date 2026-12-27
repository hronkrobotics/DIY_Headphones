"""Every piece as a closed surface in its place, with the direction of its print layers, for the strength experiments.
    python fea/export.py        (needs the CAD Python, writes cad/out/fea/pieces.npz)"""
import os, pathlib, sys, tempfile, numpy as np
from concurrent.futures import ProcessPoolExecutor
ROOT = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT/'cad'))
from parts import *
from report import bed
WANT = ['shell_right', 'shell_left', 'baffle', 'face_right', 'face_left', 'cradle', 'usb_tray', 'light', 'arm', 'socket', 'pad', 'slide_ring', 'shoulder', 'cover_right', 'cover_left', 'rail', 'mesh', 'screws_left', 'screws_right', 'tray_screw', 'lid_screw', 'set_screw', 'battery', 'driver', 'charger', 'foam', 'frame', 'switch', 'button',
        'clamp', 'driver_screws', 'oring', 'bluetooth', 'audio_board', 'aux', 'gauge']
def one(n):
    import band; P = {} if n[5:] in RAILS else build(True)[n]; s = band.rail(RAILS[n[5:]]) if n[5:] in RAILS else Compound(children=[q for v in P.values() for q in v.solids()])
    with tempfile.TemporaryDirectory() as d: m = closed_mesh(s, d+'/a.stl', (.03, .2), (.02, .1), (.01, .1), (.01, .06))
    q = bed('rail' if n[5:] in RAILS else n).inverse() if n in MADE or n[5:] in RAILS else Location(); z = np.array([*(q*Location((0, 0, 1))).position])-np.array([*q.position])                # up on the printer
    return n, m.vertices, m.faces, z, m.is_watertight
if __name__ == '__main__':
    build(True); out = {}
    with ProcessPoolExecutor(8) as ex: R = {r[0]: r for r in ex.map(one, WANT+['rail_soft', 'rail_firm'])}
    for c, n, loc, cup in [q for c, n, *w in layout() for q in [(c, n, *w)]+([(f'{c}_{k}', f'rail_{k}', *w) for k in ('soft', 'firm')] if n == 'rail' else [])]:
        if n not in R: continue
        _, V, F, z, ok = R[n]; T = loc.wrapped.Transformation(); M = np.array([[T.Value(i, j) for j in (1, 2, 3, 4)] for i in (1, 2, 3)])
        if cup: C = CUP[cup].wrapped.Transformation(); C = np.array([[C.Value(i, j) for j in (1, 2, 3, 4)] for i in (1, 2, 3)]); out[f'{c}|cup'] = C
        out[f'{c}|v'], out[f'{c}|f'], out[f'{c}|z'] = V@M[:, :3].T+M[:, 3], F.astype('i4'), M[:, :3]@z
        if not ok: print('not closed:', c)
    (ROOT/'cad/out/fea').mkdir(exist_ok=True, parents=True); np.savez_compressed(os.environ.get('PIECES', ROOT/'cad/out/fea/pieces.npz'), **out); print(len([k for k in out if k.endswith('|v')]), 'pieces')
