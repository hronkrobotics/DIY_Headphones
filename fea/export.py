"""Every piece as a closed surface in its place, with the direction of its print layers, and the lines of the headband, for the strength experiments.
    python fea/export.py        (needs the CAD Python, writes cad/out/fea/pieces.npz and geo.json)"""
import json, math, os, pathlib, sys, tempfile, numpy as np
from concurrent.futures import ProcessPoolExecutor
ROOT = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT/'cad'))
from parts import *
from report import bed
import band, fit, made
WANT = ['shell_right', 'shell_left', 'baffle', 'face_right', 'face_left', 'cradle', 'usb_tray', 'light', 'arm', 'socket', 'socket_nose', 'pad', 'slide_ring', 'shoulder', 'cover_right', 'cover_left', 'steel', 'mesh', 'screws_left', 'screws_right', 'tray_screw', 'lid_screw', 'set_screw', 'battery', 'driver', 'charger', 'foam', 'frame', 'switch', 'button',
        'clamp', 'driver_screws', 'oring', 'spacers', 'bluetooth', 'audio_board', 'aux', 'gauge']
def one(n):
    s = Compound(children=[q for v in build(True)[n].values() for q in v.solids()])
    with tempfile.TemporaryDirectory() as d: m = closed_mesh(s, d+'/a.stl', (.03, .2), (.02, .1), (.01, .1), (.01, .06), (.007, .06), (.01, .04), (.005, .03))
    q = bed(n).inverse() if n in MADE else Location(); z = np.array([*(q*Location((0, 0, 1))).position])-np.array([*q.position])                # up on the printer
    return n, m.vertices, m.faces, z, m.is_watertight
def geo():
    "middle line of the band, the arc of the arms, and for every head: how far the arm is out, where the ball and the ear are then, how far the ball moves out until the cushion lies on the head, and the forces from cad/fit.py"
    R = fit.REST; S = np.arange(0, band.LEN+.5, 1.); p3 = lambda p: [round(float(p[0]), 4), 0., round(float(p[1]), 4)]; turn = lambda a: np.array([math.sin(a), math.cos(a)]); H = {}
    for n, h in {**HEADS, 'drawn': DRAWN}.items():
        c = fit.wear(*h); a3 = R.a1+(fit.S2-FREE+c.e)/ARC_R; ball = R.centre+fit.RHO*turn(a3)+NECK*np.array([math.cos(a3), -math.sin(a3)]); q = fit.data(c); a0 = R.a1+(END-42)/ARC_R
        H[n] = dict(out=q['arm_mm'], move=round(c.width-fit.Curve(c.e).width, 2), force=q['force_N'], open=q['open_N'], stress=q['stress_MPa'], open_stress=q['open_MPa'], bar=[p3(R.centre+fit.RHO*turn(a)) for a in np.linspace(a0, a3, 1+math.ceil((a3-a0)*fit.RHO/9))]+[p3(ball), p3(ball-[0, PIN_Y])])
    return dict(magnets=[[round(v, 4) for v in se(*made.MAG_AT, N, d)] for d in made.MAG_DEG], S=S.tolist(), P=[band.at(s).round(4).tolist() for s in S], T=[band.tangent(s).round(6).tolist() for s in S], centre=p3(R.centre), rho=fit.RHO, steel=ARC_R, END=END, GRIP=GRIP, OPEN=OPEN, FREE=FREE, KEY=KEY, BOSS=band.BOSS, RAIL_Y=RAIL_Y, STEEL=STEEL, SLOT=band.SLOT, BOW=GRIP**2/8*(1/BEND_R-1/ARC_R), IN=IN, PIN_Y=PIN_Y, LEAN=LEAN, SHOW=round(fit.SHOW, 2), OUT=[round(v, 2) for v in fit.OUT], ball=p3(R.pin), heads=H)
if __name__ == '__main__':
    (ROOT/'cad/out/fea').mkdir(exist_ok=True, parents=True); (ROOT/'cad/out/fea/geo.json').write_text(json.dumps(geo()))
    build(True); out = {}
    with ProcessPoolExecutor(8) as ex: R = {r[0]: r for r in ex.map(one, WANT)}
    for c, n, loc, cup in layout():
        if n not in R: continue
        _, V, F, z, ok = R[n]; T = loc.wrapped.Transformation(); M = np.array([[T.Value(i, j) for j in (1, 2, 3, 4)] for i in (1, 2, 3)])
        if cup: C = CUP[cup].wrapped.Transformation(); C = np.array([[C.Value(i, j) for j in (1, 2, 3, 4)] for i in (1, 2, 3)]); out[f'{c}|cup'] = C
        out[f'{c}|v'], out[f'{c}|f'], out[f'{c}|z'] = V@M[:, :3].T+M[:, 3], F.astype('i4'), M[:, :3]@z
        if not ok: print('not closed:', c)
    (ROOT/'cad/out/fea').mkdir(exist_ok=True, parents=True); np.savez_compressed(os.environ.get('PIECES', ROOT/'cad/out/fea/pieces.npz'), **out); print(len([k for k in out if k.endswith('|v')]), 'pieces')
