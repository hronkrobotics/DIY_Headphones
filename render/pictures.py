"""All pictures and short films of the website.
    python render/pictures.py [--draft] name name ...      names: hero cushion apart cutaway xray wires board controls worn plate film_cushion film_wear film_hinge film_turn film_size film_apart film_bend film_build
    The pictures for the build guide come from render/steps.py.
"""
import json, math, pathlib, shutil, subprocess, sys
import numpy as np
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parent.parent; sys.path[:0] = [str(ROOT/'render'), str(ROOT/'cad')]
from shoot import RAW, clip, keep, movie, shoot
from params import *
IMG, VID, TMP = ROOT/'docs/img', ROOT/'docs/video', ROOT/'cad/out/frames'
SOFT = ['#eef0f3', '#d9dde2']; XB = GAP/2+CU_T+CU_BOSS; SL, CL = math.sin(math.radians(LEAN)), math.cos(math.radians(LEAN))
CUSHION = ['foam_R', 'frame_R', 'magnets_R', 'basket_R']; ARM = ['arm', 'slide_ring', 'socket_out', 'socket_in', 'pad_out', 'pad_in', 'oring', 'spacers', 'screws_hinge']; STEM = ['arm_R', 'slide_ring_R']
CABLES_R = ['cable_R']+[k+'_R' for k in ('plug4', 'plugm', 'xh_A', 'xh_B', 'tie_1', 'tie_2', 'shrink')]; CABLES_L = ['cable_L']+[k+'_L' for k in ('plug4', 'plug2', 'plugm', 'tie_1', 'tie_2')]
IN_R = [k+'_R' for k in ('shell', 'face', 'inserts_hinge', 'inserts_baffle', *ARM, 'screws_face', 'slot_seal', 'bluetooth', 'audio_board', 'aux', 'button_1', 'button_2', 'button_3')]
IN_L = [k+'_L' for k in ('shell', 'face', 'inserts_hinge', 'inserts_baffle', 'inserts_tray', *ARM, 'screws_face', 'slot_seal', 'battery', 'cradle', 'charger', 'usb_tray', 'tray_screw', 'light', 'gauge', 'switch', 'button_4')]
RIGHT = [k+'_R' for k in ('foam', 'frame', 'magnets', 'basket', 'holders', 'baffle', 'inserts_driver', 'driver', 'clamp', 'driver_screws', 'screws_baffle')]+IN_R+CABLES_R
APART = {**{k: -95 for k in ('foam_R', 'frame_R', 'magnets_R', 'basket_R')}, 'screws_baffle_R': -58, 'holders_R': -46, 'baffle_R': -20, 'inserts_driver_R': -20, 'driver_R': 14, 'clamp_R': 32, 'driver_screws_R': 46, **{k+'_R': 62 for k in ARM}, 'oring_R': 54, 'spacers_R': 62, 'screws_hinge_R': 46, 'shell_R': 78, 'inserts_': 78, 'slot_seal_R': 78, 'screws_face_R': 128, 'bluetooth_R': 142, 'face_R': 172, 'audio_board_R': 108, **{k: 108 for k in CABLES_R}}
LIGHT = dict(shell='#b3b9c1', face='#a4abb4', dark='#3a3d42', petg='#4a4e55', braid='#3b3e44')                # light plastic, so that every cable stands out
COLORS = {  # filament colours: shell, face, ring, band, dark and light yarn
 'graphite': ('#383b40', '#33363b', '#c8501a', '#17181a', '#1d1f22', '#6a6e75'), 'black': ('#1b1c1e', '#1b1c1e', '#1b1c1e', '#141517', '#111214', '#3e4146'), 'sand': ('#c9c0b0', '#bfb6a6', '#8d8577', '#2a2927', '#4a463f', '#8f887b'),
 'grey': ('#d4d6d9', '#cccfd3', '#c8501a', '#1d1f22', '#1d1f22', '#62666d'), 'forest': ('#3e4f45', '#38483f', '#c9a45a', '#1a1d1b', '#1c211e', '#5a665e'), 'blue': ('#3b5673', '#354e69', '#e2dccf', '#17191c', '#1b222b', '#5a6b80')}
def color(k): s, f, r, d, k0, k1 = COLORS[k]; return dict(shell=s, face=f, ring=r, dark=d, knit=[k0, k1], soft=d, arm=d)
def cup(x, y, z): return [XB+z, x, y]                                       # from the cup frame of the right cup to the world
def rim(deg, z, n=N): c, q = math.cos(math.radians(deg)), math.sin(math.radians(deg)); r = (abs(c/A)**n+abs(q/B)**n)**(-1/n); return r*c, r*q, z
def left(x, y, z): return [-(XB+z), -x, y]
WIRES = {q['id']: q for q in json.loads((ROOT/'cad/wires.json').read_text())} if (ROOT/'cad/wires.json').exists() else {}
def on(cable, wire, f, side=cup):
    "a point on a wire, at the given part of its length"
    p = np.array(next(w[2] for w in WIRES[cable]['wires'] if w[0] == wire)); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; return (side or (lambda *q: list(q)))(*[float(np.interp(f*s[-1], s, p[:, i])) for i in range(3)])
BTN = [rim(270+BTN_DEG*i, 20) for i in (-1, 0, 1)]; BODY = [r for r in RIGHT if r not in STEM+CABLES_R]
DRAFT = '--draft' in sys.argv; N_ = 24 if DRAFT else 160; Q = .45 if DRAFT else 1
def job(name, view, w=1600, h=1000, **k): return dict(dict(npz='cad/out/scene_split.npz', path=f'cad/out/pic_{name}.png', view=view, w=int(w*Q)//2*2, h=int(h*Q)//2*2, samples=N_, exposure=.3), **k)
HANG = RIGHT+['shoulder_R', 'set_screw_R', 'cover_R', 'lid_screw_R', 'steel_', 'mesh', 'wire_']                              # the right cup on its end of the band, which leaves the picture at the top
STILLS = {
 'cushion': job('cushion', [-.5, 1, .22], only=HANG, move={k: [-62, 0, 0] for k in CUSHION}, bg=SOFT, h=1100, target=[34, 0, 4], dist=540, floor=-60),
 'apart': job('apart', [.5, 1, .3], only=RIGHT, move={k: [v, 0, 0] for k, v in APART.items()}, bg=SOFT, w=2000, h=1100, shadow=0),
 'cutaway': job('cutaway', [.1, 1, .07], npz='cad/out/cutaway.npz', bg=SOFT, w=1800, h=1180, shadow=0, front=14, colors=dict(shell='#a4abb4', face='#a4abb4', dark='#3a3d42', petg='#4a4e55'), target=[XB+8, 0, 4], dist=408, marks=dict(cushion=cup(-10, 44, -14), basket=cup(-.5, 22, 6), ring=cup(0, 39.3, 1.1), driver=cup(8, 14, 20), board=cup(15, 20, 35), face=cup(0, -4, 40), shell=cup(0, 45, 30), stem=cup(0, 62, 13), hinge=cup(6, 43, 14), button=cup(0, -47, 20), air=cup(0, -33, 27), baffle=cup(0, -38, 2.5))),
 'wires_R': job('wires_R', [-1, .1, .06], only=IN_R+CABLES_R, target=[XB+18, 0, -1], dist=352, bg=SOFT, w=1800, h=1300, shadow=0, front=9, colors=LIGHT, marks=dict(loop=on('R_band', 'braid', .56), tie=on('R_band', 'braid', .95), plugd=cup(-3, -42, 5), amp=cup(33, 3, 2), xha=cup(-2, 20, 22), xhb=cup(9, 20, 22), aux=cup(21.5, -28, 19), power=cup(-19.5, 1, 31), keys=cup(19.6, -4, 34), pluge=cup(28.6, 3, 27.5), buttons=cup(9, -31, 25))),
 'wires_L': job('wires_L', [1, .1, .06], only=IN_L+CABLES_L, target=[-XB-18, 0, -1], dist=352, bg=SOFT, w=1800, h=1300, shadow=0, front=9, colors=LIGHT, marks=dict(loop=on('L_band', 'braid', .56, left), tie=on('L_band', 'braid', .95, left), plugb=left(3, -42, 5), battery=left(0, 8, 24), pluga=left(-33.4, 6, 14), plugc=left(-28.6, 3, 27), charger=left(-17, -36, 16), gauge=left(-31, -24, 16), switch=left(0, -31, 24), button=left(14, -35, 22), driver=left(-17, 13, 29))),
 'xray': job('xray', [.3, -1, .16], hide=['foam_', 'frame_', 'magnets_', 'basket_', 'holders_', 'clamp_', 'driver_screws_', 'screws_', 'tray_screw_', 'inserts_', 'slot_seal_', 'set_screw_', 'lid_screw_', 'slide_ring_', 'pad_', 'mesh'], paint={**{k: 'ghost' for k in ('shell_', 'baffle_', 'shoulder_', 'arm_', 'steel_')}, **{k: 'ghost2' for k in ('face_', 'cradle_', 'usb_tray_', 'socket_', 'cover_')}}, bg=SOFT, w=2000, h=1160, zoom=.84, shadow=0,
   marks=dict(battery=left(0, 4, 26), charger=left(-17, -36, 18), switch=left(0, -36, 18), band=on('band', 'w_red', .5, None), loopL=on('L_band', 'braid', .5, left), loopR=on('R_band', 'braid', .5), bluetooth=cup(-8, 0, 30), amp=cup(31, 6, 16), buttons=cup(*BTN[0]), driverR=cup(0, 0, 8), driverL=left(0, 0, 8))),
 'board': job('board', [0, -1, .16], npz='cad/out/board.npz', bg=SOFT, w=1800, h=960, shadow=0, zoom=.72, front=6, marks={**{f'l{i}': (-30.97, -2.4, y+(y+1.27)*.6) for i, y in enumerate((7.62, 5.08, 2.54, 0, -2.54, -5.08, -7.62, -10.16))}, **{f'r{i}': (33.51, -2.4, y+(y+7.62)*.6) for i, y in enumerate((-5.08, -7.62, -10.16))}, 'cap': (9, -6.5, 8.6), 'res': (10.2, -3.8, 2.54), 'amp': (-4, -5.5, 1)}),
 'plate': job('plate', [.12, -1, 1.15], npz='cad/out/plate.npz', bg=SOFT, w=1800, h=1000, zoom=1.04),
 'worn': job('worn', [.75, 1, .16], npz='cad/out/scene.npz', worn='cad/out/worn_still.npz', hide=['cable_'], target=[0, -4, 22], dist=800, bg=SOFT, w=1500, h=1250, shadow=0),
 'controls_R': job('controls_R', [.62, .5, -1], only=BODY, bg=SOFT, w=1400, h=1050, shadow=0, zoom=1.02, marks=dict(a=cup(*BTN[0]), b=cup(*BTN[1]), c=cup(*BTN[2]), aux=cup(*rim(317, 20)))),
 'controls_L': job('controls_L', [-.62, .12, -1], only=[k+'_L' for k in ('foam', 'frame', 'magnets', 'basket', 'holders', 'baffle', 'driver')]+[k for k in IN_L if not k.startswith(('arm', 'slide_ring'))], bg=SOFT, w=1400, h=1050, shadow=0, zoom=1.02, marks=dict(power=left(*rim(270, 20)), usb=left(*rim(244, 20)), check=left(*rim(291, 20)), gauge=left(*rim(218, 20)))),
}
def hero(k): return job(f'hero_{k}', [.8, 1.18, .27], w=1900, h=1500, colors=color(k), shade=.42)
ease = lambda t: t*t*(3-2*t)
UP = np.array([-SL, 0, CL]); R_ = lambda *n: [k+'_R' for k in n]; FAR = (-270, 0, 0)          # along the arm; parts of the right cup; from the side of the head
BUILD = [  # the right cup, one group of parts after the other, and the way each group comes in
 (R_('socket_out', 'pad_out', 'spacers'), [FAR]), (['arm_R', 'slide_ring_R'], [np.array(FAR)-UP*68, -UP*68+[-7, 0, 0], -UP*6+[-7, 0, 0]]), (R_('socket_in', 'pad_in', 'oring', 'screws_hinge'), [FAR]),
 (R_('face', 'screws_face'), [(270, 0, 0)]), (['bluetooth_R', 'cable_R_buttons', 'cable_R_power', 'shrink_R'], [FAR]), (R_('button_1', 'button_2', 'button_3', 'aux'), [(0, 0, -190)]), (['audio_board_R', 'cable_R', 'xh_A_R', 'xh_B_R', 'plug4_R', 'plugm_R', 'tie_1_R', 'tie_2_R'], [FAR]),
 (R_('baffle', 'inserts_driver', 'driver', 'clamp', 'driver_screws', 'holders'), [FAR]), (['screws_baffle_R'], [FAR]), (CUSHION, [FAR])]
def there_and_back(n, hold0=.12, hold1=.16):
    "0 .. 1 .. 0 with a rest at both ends"
    r = []
    for i in range(n):
        t = i/n; a = .5-hold1/2-hold0/2; r.append(0 if t < hold0/2 or t > 1-hold0/2 else ease((t-hold0/2)/a) if t < hold0/2+a else 1 if t < 1-hold0/2-a else ease((1-hold0/2-t)/a))
    return r
def film(name):
    n = 24 if DRAFT else 120
    if name == 'film_cushion':
        fr = [{k: dict(move=[-62*u, 0, 0]) for k in CUSHION} for u in there_and_back(n)]; j = job(name, [-.5, 1, .22], only=HANG, move={k: [-62, 0, 0] for k in CUSHION}, target=[34, 0, 4], dist=590, floor=-60)
    if name == 'film_apart':
        fr = [{k: dict(move=[v*u, 0, 0]) for k, v in APART.items()} for u in there_and_back(n)]; j = job(name, [.5, 1, .3], only=RIGHT, move={k: [v, 0, 0] for k, v in APART.items()}, shadow=0)
    if name == 'film_hinge':                                                   # the arm stays, the cup tilts around the ball
        ball = [XB+PIN_Z, 0, PIN_Y]; go = [k+'_R' for k in ('shell', 'face', 'socket_out', 'socket_in', 'pad_out', 'pad_in', 'oring', 'spacers', 'screws_hinge', 'inserts_hinge')]
        fr = [{k: dict(turn=[-22*u+3, [0, 1, 0], ball]) for k in go} for u in there_and_back(n)]
        j = job(name, [-.3, 1, .16], only=go+['arm_R', 'slide_ring_R'], paint=dict(shell_='ghost', face_='ghost'), target=[XB+17, 0, 34], dist=360, shadow=0, colors=dict(petg='#4a4e55', arm='#c8501a', soft='#d9dde2'))
    if name == 'film_wear':
        m = 72; up = [round(i*(m-1)/(n*.44)) for i in range(int(n*.44)+1)]; order = up+[m-1]*(n-2*len(up))+up[::-1]; fr = None; j = job(name, [.34, 1, .1], npz='cad/out/scene.npz', worn='cad/out/worn.npz', hide=['cable_'], target=[0, 0, 30], dist=940, floor=-250, order=order, shadow=0)
    if name == 'film_turn': fr = [{'': dict(turn=[360*i/n, [0, 0, 1], [0, 0, 0]])} for i in range(n)]; j = job(name, [0, 1, .2], target=[0, 0, 45], dist=980, floor=-53)
    if name == 'film_size':                                                    # both arms slide on their arc, from all the way in to all the way out
        g = json.loads((ROOT/'cad/out/fea/geo.json').read_text()); (a, b), c, fr = g['OUT'], g['centre'], []; go = {s: [k[:-1]+s for k in {*RIGHT, *IN_L}] for s in 'RL'}
        for u in there_and_back(n): d = math.degrees((a+(b-a)*u-g['SHOW'])/g['rho']); fr.append({k: dict(turn=[d*q, [0, 1, 0], [q*c[0], 0, c[2]]]) for s, q in (('R', 1), ('L', -1)) for k in go[s]})
        j = job(name, [.42, 1, .14], hide=['cable_', 'plug', 'xh_', 'tie_', 'shrink'], target=[0, 0, 34], dist=1060, floor=-82)
    if name == 'film_build':
        n = 48 if DRAFT else 230; gap, long = n*.075, n*.1; fr = []
        for i in range(n):
            q = {}
            for g, (parts, way) in enumerate(BUILD):
                u = (i-n*.04-g*gap)/long; P = np.array([*way, (0, 0, 0)], float); m = [float(np.interp(1-(1-min(1, max(0, u)))**2, np.linspace(0, 1, len(P)), P[:, k])) for k in range(3)]; q.update({k: dict(gone=u <= 0, move=m) for k in sorted(parts, key=len, reverse=True)})
            fr.append(q)
        j = job(name, [-.95, 1, .5], only=RIGHT, colors=LIGHT, target=[XB+4, 0, 12], dist=520, floor=-53)
    if name == 'film_bend': fr, npz = strip_film(n); j = job(name, [-.42, -1.2, .4], npz=npz, only=['tool_', 'screw', 'bearing_', 'bolt_', 'nut_', 'strip'], paint=dict(tool_body='ghost'), target=[6, 0, 54], dist=790, floor=-20.4)
    d = TMP/name; shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True); j.update(**({'frames': fr} if fr else {}), bg=SOFT, path=f'cad/out/frames/{name}/%04d.png', w=int(1280*Q)//2*2, h=int(800*Q)//2*2, samples=16 if DRAFT else 64); return j
def strip_film(n):
    "the steel on its last pass through the bending tool: its shape for every picture of the film"
    import bender, roll; L, _ = bender.strip_in_tool(front=205.); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; i = int(np.argmin(np.hypot(*(L-[0, L[np.argmin(abs(L[:, 0])), 1]]).T))); s -= s[i]; W, T = STEEL; long, end = bender.PIECE, 30.
    t0 = (L[1]-L[0])/np.linalg.norm(L[1]-L[0]); at = lambda q: np.stack([np.interp(q, s, L[:, k])+np.minimum(q-s[0], 0)*t0[k] for k in (0, 1)], -1); out = {}
    def mesh(u):                                                               # u: how far its front has come. The first 30 mm stay straight
        q = np.linspace(u-long, u, 161); P = at(np.minimum(q, u-end)); d = at(np.array([u-end-.5, u-end])); d = (d[1]-d[0])/.5; P += np.maximum(q-(u-end), 0)[:, None]*d; D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1)[:, None]; N = np.stack([-D[:, 1], D[:, 0]], 1)
        to3 = lambda p, y: np.stack([p[:, 0], np.full(len(p), float(y)), p[:, 1]], 1); V, M = [], []
        for a, b, m in ((( W/2, T/2), (-W/2, T/2), to3(N, 0)), ((-W/2, -T/2), (W/2, -T/2), to3(-N, 0)), ((W/2, -T/2), (W/2, T/2), to3(0*N, 1)), ((-W/2, T/2), (-W/2, -T/2), to3(0*N, -1))): V += [to3(P+N*a[1], a[0]), to3(P+N*b[1], b[0])]; M += [m, m]
        return np.vstack(V).astype('f4'), np.vstack(M).astype('f4')
    F = np.array([[o+i, o+161+i, o+i+1] for o in range(0, 8*161, 2*161) for i in range(160)]+[[o+161+i, o+161+i+1, o+i+1] for o in range(0, 8*161, 2*161) for i in range(160)], 'i4'); z = dict(np.load(ROOT/'cad/out/bending.npz')); fr = []; [z.pop(k) for k in list(z) if k.startswith('strip')]
    for i in range(n):
        u = 34+140*ease(min(1, max(0, (i-n*.05)/(n*.85)))); v, m = mesh(u); out[f'{i}|v'], out[f'{i}|n'] = v, m; w = math.degrees((u-34)/roll.ROLL); h = float(np.ptp(z['bearing_m|steel|v'][:, 2])/2+z['bearing_m|steel|v'][:, 2].min())
        fr.append(dict(strip=dict(shape=['cad/out/film_strip.npz', str(i)]), bearing_a=dict(turn=[w, [0, 1, 0], [-roll.SPAN, 0, 0]]), bearing_b=dict(turn=[w, [0, 1, 0], [roll.SPAN, 0, 0]]), bearing_m=dict(turn=[-w, [0, 1, 0], [0, 0, h]])))
    np.savez(ROOT/'cad/out/film_strip.npz', **out); np.savez(ROOT/'cad/out/film_bend.npz', **z, **{'strip|brushed|v': out['0|v'], 'strip|brushed|f': F, 'strip|brushed|n': out['0|n'], 'strip|brushed|t': np.zeros((0, 2), 'f4')}); return fr, 'cad/out/film_bend.npz'
def finish_film(name):
    fr = sorted((TMP/name).glob('*.png')); raw = name[5:] in ('turn', 'apart'); movie(fr, (RAW if raw else VID)/f'{name[5:]}.mp4', 6 if DRAFT else 24)          # of these two only the small clips are shown
    if not raw: keep(Image.open(fr[len(fr)//2]), IMG/f'{name}.webp', quality=86, method=6)
def split():
    "the scene once more, with the screws and inserts of each place under a name of their own, so that a picture can show only some of them"
    a, b = ROOT/'cad/out/scene.npz', ROOT/'cad/out/scene_split.npz'
    if not b.exists() or b.stat().st_mtime < a.stat().st_mtime:
        import steps; tool = {k[:-2] for k in np.load(ROOT/'cad/out/bending.npz').files}; np.savez(b, **{k+'|'+q: v for k, r in steps.load().items() if k not in tool for q, v in zip('vfnt', r)})
def main(names):
    split(); [d.mkdir(parents=True, exist_ok=True) for d in (IMG, VID, RAW)]; jobs = [hero(k) for k in COLORS] if 'hero' in names else []; jobs += [STILLS[n] for n in STILLS if n in names or n.split('_')[0] in names]; films = [n for n in names if n.startswith('film_')]; jobs += [film(n) for n in films]
    marks = shoot(jobs)
    if marks: f = ROOT/'render/marks.json'; m = json.loads(f.read_text()) if f.exists() else {}; m.update({pathlib.Path(k).stem[4:]: v for k, v in marks.items()}); f.write_text(json.dumps(m, indent=1))
    for j in jobs:
        n = pathlib.Path(j['path']).stem[4:]
        if '%' not in j['path']: keep(Image.open(ROOT/j['path']), (RAW if n in LABELLED else IMG)/f'{n}.webp', quality=92 if n in LABELLED else 88, method=6)
    for n in films: finish_film(n)
LABELLED = ('cutaway', 'xray', 'wires_R', 'wires_L', 'board', 'controls_R', 'controls_L')                    # site/build.py puts names on them
CLIPS = dict(turn=(40, 0, 1200), wear=(40, 0, 1200, 2.5), hinge=(40, 0, 1200), cushion=(40, 0, 1200), size=(40, 0, 1200), bend=(190, 100, 900), apart=(40, 0, 1200, 2.5), test_band_open=(45, 30, 1110))          # for the strip on top of the front page: which part of the film, and the second its still picture is from
def clips(): [clip(n, *CLIPS[n]) for n in CLIPS]
if __name__ == '__main__' and 'clips' in sys.argv: clips()
elif __name__ == '__main__': main([a for a in sys.argv[1:] if not a.startswith('--')])
