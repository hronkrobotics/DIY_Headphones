"""Every part once, and where each copy sits. Shapes are built in parallel and kept in out/cache until a source file changes.
    python cad/parts.py            build everything
"""
import hashlib, json, os, pathlib, sys, time
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
from scipy.interpolate import CubicSpline, make_interp_spline
from scipy.spatial import cKDTree
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); CACHE = HERE/'out/cache'
from shapes import *
import bought, made, band, bender

# name: (function, material, group)
MADE = dict(baffle=(made.baffle, 'ring'), shell_right=(lambda: made.shell('R'), 'shell'), shell_left=(lambda: made.shell('L'), 'shell'), face_right=(lambda: made.face('R'), 'face'), face_left=(lambda: made.face('L'), 'face'), cradle=(made.cradle, 'petg'), usb_tray=(made.usb_tray, 'petg'), clamp=(made.clamp, 'petg'), light=(made.light, 'clear'),
            arm=(made.arm, 'arm'), socket=(made.socket, 'petg'), socket_nose=(made.socket_nose, 'petg'), pad=(made.pad, 'soft'), slide_ring=(made.slide_ring, 'soft'), shoulder=(band.shoulder, 'dark'), cover_right=(band.cover_right, 'dark'), cover_left=(band.cover_left, 'dark'), mesh=(band.mesh, 'soft'), test_plate=(made.test_plate, 'petg'), test_ring=(made.test_ring, 'ring'),
            tool_body=(bender.body, 'tool'), tool_yoke=(bender.yoke, 'tool2'), tool_knob=(bender.knob, 'tool2'), tool_gauge=(bender.gauge, 'tool2'))
FLAT = dict(mesh=band.mesh_flat, pad=made.pad_flat)                          # soft parts are printed flat and bend when you put them in
CUT = dict(holders=(made.holders, 'zinc'), steel=(band.steel, 'steel'), set_screw=(band.set_screw, 'steel'), driver_screws=(made.driver_screws, 'steel'), oring=(made.orings, 'black'), spacers=(made.spacers, 'gold'), tray_screw=(made.tray_screw, 'steel'), lid_screw=(band.lid_screw, 'steel'), inserts_right=(lambda: made.inserts('R'), 'gold'), inserts_left=(lambda: made.inserts('L'), 'gold'),
           slot_seal=(made.slot_seal, 'foam'), screws_right=(lambda: made.screws('R'), 'steel'), screws_left=(lambda: made.screws('L'), 'steel'))
BOUGHT = dict(foam=(bought.cushion_foam, 'knit'), frame=(bought.cushion_frame, 'black'), magnets=(bought.cushion_magnet, 'zinc'), basket=(bought.basket_mesh, 'mesh'), driver=(bought.driver, None), bluetooth=(bought.xy_la02, None), audio_board=(bought.audio_board, None), plug4=(lambda: bought.plug(PLUG4, 4, 2.0), None), plug2=(lambda: bought.plug(PLUG2, 2, 2.0), None), plugm=(lambda: bought.plug(PLUGM, 2, 1.25), None), xh_plug=(bought.xh_plug, None),
              ziptie=(bought.cable_tie, 'black'), shrink=(bought.shrink, 'black'), charger=(bought.charger, None), gauge=(bought.gauge, None), battery=(bought.battery, None), button=(bought.button, None), switch=(bought.switch, None), aux=(bought.aux, None))
WF = HERE/'wires.json'; WIRES = json.loads(WF.read_text()) if WF.exists() else []                # every cable as found by wires.py
def cable(q):
    "a cable from wires.json: one solid for each wire, plus its jacket or braided sleeve"
    r = {}
    for m, d, P in q['wires']: r.setdefault(m, []).append(tube(P, d))
    return {m: Compound(children=v) for m, v in r.items()}
def spline(W, n):
    "n evenly spaced points on a smooth curve through the given points"
    W = np.array(W, float); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(W, axis=0), axis=1)**.5)]; q = CubicSpline(u, W)(np.linspace(0, u[-1], 600)); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    return np.stack([np.interp(np.linspace(0, l[-1], n), l, q[:, k]) for k in range(3)], 1)
def turning(P):
    "two unit vectors across a curve that do not spin along it"
    t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); a = np.cross(t[0], [0.3, .5, .81]); E = [a/np.linalg.norm(a)]
    for k in t[1:]: v = E[-1]-k*(E[-1]@k); E.append(v/np.linalg.norm(v))
    E = np.array(E); return E, np.cross(t, E)
def tube(P, d, off=.04):
    "round solid along the curve that wires.py has checked. Its surface goes through rings across the curve, closer together where it bends, and is measured afterwards"
    from nanocct.gp import gp_Pnt
    from nanocct.NCollection import NCollection_HArray1 as A1, NCollection_HArray2 as A2
    from nanocct.Geom import Geom_BSplineSurface
    from nanocct.BRepBuilderAPI import BRepBuilderAPI_MakeFace
    C = spline(P, 3000); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; E1, E2 = turning(C); t = np.cross(E1, E2); k = np.linalg.norm(np.gradient(t, l, axis=0), axis=1); k = np.convolve(np.pad(k, 60, 'edge'), np.ones(121)/121, 'valid'); found = []
    w = math.sqrt(.5); ring = [(1, 0, 1), (1, 1, w), (0, 1, 1), (-1, 1, w), (-1, 0, 1), (-1, -1, w), (0, -1, 1), (1, -1, w), (1, 0, 1)]; line = cKDTree(C)
    for f in (1, 1.6, 2.6, 4):
        dens = np.r_[0, np.cumsum(np.diff(l)*((.08+1.5*np.sqrt(k*d/2)/d)[1:]*f))]; n = max(5, int(dens[-1])+4); i = np.interp(np.linspace(0, dens[-1], n), dens, np.arange(len(C))).round().astype(int); i = np.unique(i); n = len(i)
        Q = np.concatenate([C[i]+d/2*(a*E1[i]+b*E2[i]) for a, b, _ in ring], 1); B = make_interp_spline(l[i]/l[-1], Q, k=3); K, M = np.unique(B.t, return_counts=True); p, q = A2[gp_Pnt](1, 9, 1, n), A2[float](1, 9, 1, n)
        for u in range(9):
            for v in range(n): p.SetValue(u+1, v+1, gp_Pnt(*map(float, B.c[v, 3*u:3*u+3]))); q.SetValue(u+1, v+1, float(ring[u][2]))
        def arr(T, x): r = A1[T](1, len(x)); [r.SetValue(j+1, T(y)) for j, y in enumerate(x)]; return r
        side = Face(BRepBuilderAPI_MakeFace(Geom_BSplineSurface(p, q, arr(float, (0, .25, .5, .75, 1)), arr(float, K), arr(int, (3, 2, 2, 2, 3)), arr(int, M), 2, 3, False, False), 1e-6).Face())
        s = Solid(Shell([side, *(Face(Wire([e])) for e in side.edges() if e.is_closed)])); s = s if s.volume > 0 else -s
        V = np.array([[v.X, v.Y, v.Z] for v in s.tessellate(.02, .25)[0]]); far = line.query(V)[0].max()-d/2; size = s.volume/(math.pi*d*d/4*l[-1]); found.append((n, round(float(far), 3), round(size, 3), s.is_valid))
        if s.is_valid and far < off and abs(size-1) < .01: return s
    raise ValueError(f'no pipe through {P[0]} .. {P[-1]}: {found}')
CABLES = {'cable_'+q['id']: (lambda q=q: cable(q), None) for q in WIRES}
ALL = {**MADE, **CUT, **BOUGHT, **CABLES}
VF = CACHE/'volumes.json'; VOL = json.loads(VF.read_text()) if VF.exists() else {}      # a sudden jump means a lost piece
def stamp(n=None):
    if n in CABLES: return hashlib.md5(json.dumps(next(q for q in WIRES if 'cable_'+q['id'] == n)['wires']).encode()).hexdigest()[:10]
    src = None if n is None else dict(plug4='bought.py', plug2='bought.py', plugm='bought.py').get(n, 'made.py') if ALL[n][0].__name__ == '<lambda>' else pathlib.Path(ALL[n][0].__code__.co_filename).name
    fs = ('params.py', 'shapes.py', 'bought.py', 'made.py', 'band.py', 'fit.py')+('wires.json',)*WF.exists() if n is None else ('params.py', 'shapes.py', src)+('fit.py',)*(src == 'band.py' or n in ('arm', 'slide_ring'))+('roll.py',)*(src == 'bender.py')
    return hashlib.md5(b''.join((HERE/f).read_bytes() for f in fs)).hexdigest()[:10]
def make(n):
    t = time.time(); f, mat = ALL[n]; r = f(); r = r if isinstance(r, dict) else {mat: r}; assert all(s and s.solids() for s in r.values()), f'{n} came out empty'; ok = all(s.is_valid for v in r.values() for s in v.solids()); st = stamp(n)
    for m, s in r.items(): export_brep(Compound(children=s.solids()) if len(s.solids()) > 1 else s.solids()[0], str(CACHE/f'{n}+{m}+{st}.brep'))
    return n, ok, sum(len(s.solids()) for s in r.values()), time.time()-t, sum(s.volume for s in r.values())
def build(quiet=False, cables=True):
    CACHE.mkdir(parents=True, exist_ok=True); st = {n: stamp(n) for n in ALL if cables or n not in CABLES}; todo = [n for n in st if not list(CACHE.glob(f'{n}+*+{st[n]}.brep'))]
    if todo:
        slow = ['shoulder', 'mesh', 'shell_right', 'shell_left', 'cover_right', 'cover_left', 'baffle', 'frame']; todo.sort(key=lambda n: slow.index(n) if n in slow else 9)
        with ProcessPoolExecutor(int(os.environ.get('JOBS', 8))) as ex:
            for f in as_completed([ex.submit(make, n) for n in todo]):
                n, ok, k, t, v = f.result(); was = VOL.get(n, v); VOL[n] = v; jump = abs(v/was-1) > .1
                if not quiet or not ok or jump: print(f"  {n:12s} {'ok' if ok else 'BROKEN'}  {k} solid{'s'*(k > 1)}  {t:.1f} s{f'  VOLUME was {was/1000:.2f}, now {v/1000:.2f} cm3' if jump else ''}", flush=True)
        VF.write_text(json.dumps(VOL))
        for f in CACHE.glob('*.brep'):
            if st.get(f.name.split('+')[0], '?' if cables else '') not in f.name: f.unlink()
    return {n: {f.name.split('+')[1]: import_brep(str(f)) for f in sorted(CACHE.glob(f'{n}+*+{st[n]}.brep'))} for n in st}
CUP = {'R': Plane(origin=(band.XB, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)).location, 'L': Plane(origin=(-band.XB, 0, 0), x_dir=(0, -1, 0), z_dir=(-1, 0, 0)).location}
BOARD = Pos(0, 0, Z_PCB+BT_T) * Rot(0, 180, 0)
TABS = {'R': 25, 'L': 155}                                                  # where the solder tabs of the driver point, degrees
def along(p, d, up=(0, 0, 1)): return Plane(origin=p, x_dir=d, z_dir=Vector(*d).cross(Vector(*up)).normalized()).location              # a plug at p, cables along d, its width along up
PLUGS = {'R': dict(plug4=along((-3, -41.3, 8.5), (1, 0, 0), (0, 1, 0)), plugm=along((28.6, 3.0, 30.0), (0, -1, 0))),
         'L': dict(plug4=along((3, -41.3, 8.5), (-1, 0, 0), (0, -1, 0)), plugm=along((-28.6, 3.0, 30.0), (0, -1, 0)), plug2=along((-33.4, 6.0, 17.5), (0, -1, 0)))}
SPLICE = Plane(origin=(6.5, -31.8, 26.0), x_dir=(.93, .15, .33), z_dir=(-.33, 0, .93)).location                                  # joint of the three common wires of the buttons
def layout():
    "(copy, part, place in the cup, cup) for the cups and (copy, part, place in the world, None) for the band"
    L = []; hinge = Pos(0, PIN_Y, PIN_Z); lean = hinge * Rot(-LEAN, 0, 0)
    for c in 'RL':
        for n in ('foam', 'frame', 'magnets', 'basket', 'holders', 'baffle', 'clamp', 'driver_screws', 'oring', 'spacers', 'slot_seal'): L.append((n, n, Location(), c))
        L += [(q, q+('_right' if c == 'R' else '_left'), Location(), c) for q in ('shell', 'face', 'screws', 'inserts')]
        L += [('arm', 'arm', lean, c), ('slide_ring', 'slide_ring', lean, c)]+[(f'{q}_{k}', q+'_nose' if q+k == 'socketout' else q, hinge * Rot(a, 0, 0), c) for q in ('socket', 'pad') for k, a in (('out', 0), ('in', 180))]
    L += [('driver', 'driver', Pos(0, DR_Y, 0) * Rot(0, 0, TABS[c]-115) * Pos(0, -DR_Y, 0), c) for c in 'RL']+[(n, n.split('_')[0], loc, c) for c in 'RL' for n, loc in PLUGS[c].items()]
    L += [(f'xh_{k}', 'xh_plug', BOARD * Pos(*made.bought_xh[k], BT_T), 'R') for k in 'AB']+[('audio_board', 'audio_board', made.AUDIO_AT.location, 'R')]
    L += [('bluetooth', 'bluetooth', BOARD, 'R'), ('aux', 'aux', made.AUX_AT.location, 'R')]
    L += [(f'button_{i+1}', 'button', made.BTN_AT[d].location, 'R') for i, d in enumerate(made.SEATS['R'])]+[('button_4', 'button', made.BTN_AT[made.SEATS['L'][1]].location * Rot(0, 0, 180), 'L')]
    L += [('switch', 'switch', made.BTN_AT[270].location, 'L'), ('charger', 'charger', made.USB_AT.location * Pos(0, 2.8, 2.3) * Rot(90, 0, 0), 'L'), ('usb_tray', 'usb_tray', made.USB_AT.location, 'L'), ('tray_screw', 'tray_screw', made.USB_AT.location, 'L'), ('gauge', 'gauge', made.GAUGE_AT.location * Pos(0, 0, 2.3) * Rot(180, 0, 0), 'L'), ('light', 'light', made.GAUGE_AT.location, 'L'), ('cradle', 'cradle', Location(), 'L'),
          ('battery', 'battery', Pos(0, made.BAT_Y, Z_PCB+BT_T-.3-BAT[2]), 'L')]
    turn = Rot(0, 0, 180); W = [(n+k, n, loc, None) for n in ('shoulder', 'set_screw', 'lid_screw') for k, loc in (('_R', Location()), ('_L', turn))]
    W += [('cover_R', 'cover_right', Location(), None), ('cover_L', 'cover_left', turn, None), ('steel_front', 'steel', Location(), None), ('steel_back', 'steel', turn, None), ('mesh', 'mesh', Location(), None)]
    L += [(f'tie_{k}', 'ziptie', made.tie_at(c).location * Pos(s*4.85, 0, 0), c) for c in 'RL' for k, s in ((1, -1), (2, 1))]+[('shrink', 'shrink', SPLICE, 'R')]
    C = [('cable_'+q['id'], 'cable_'+q['id'], Location(), q['cup']) for q in WIRES]
    return [(f'{n}_{c}', p, CUP[c]*loc, c) for n, p, loc, c in L]+W+[(n, p, CUP[c]*loc if c else loc, c) for n, p, loc, c in C]
if __name__ == '__main__':
    t = time.time(); r = build(); print(len(r), 'parts,', len(layout()), 'pieces,', round(time.time()-t), 's')
