"""All pictures and short films of the website.
    python render/pictures.py [--draft] name name ...      names: hero cushion apart cutaway xray wires board controls hinge worn plate film_cushion film_wear film_hinge
    The pictures for the build guide come from render/steps.py.
"""
import json, math, pathlib, shutil, subprocess, sys
import numpy as np
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parent.parent; sys.path[:0] = [str(ROOT/'render'), str(ROOT/'cad')]
from shoot import shoot
from params import *
IMG, VID, TMP = ROOT/'docs/img', ROOT/'docs/video', ROOT/'cad/out/frames'
SOFT = ['#eef0f3', '#d9dde2']; XB = GAP/2+CU_T+CU_BOSS; SL, CL = math.sin(math.radians(LEAN)), math.cos(math.radians(LEAN))
CUSHION = ['foam_R', 'frame_R', 'magnets_R', 'basket_R']; ARM = ['arm', 'slide_ring', 'socket_out', 'socket_in', 'pad_out', 'pad_in', 'oring', 'screws_hinge']; STEM = ['arm_R', 'slide_ring_R']
CABLES_R = ['cable_R']+[k+'_R' for k in ('plug4', 'plugm', 'xh_A', 'xh_B', 'tie_1', 'tie_2', 'shrink')]; CABLES_L = ['cable_L']+[k+'_L' for k in ('plug4', 'plug2', 'plugm', 'tie_1', 'tie_2')]
IN_R = [k+'_R' for k in ('shell', 'face', 'inserts_hinge', 'inserts_baffle', *ARM, 'screws_face', 'slot_seal', 'bluetooth', 'audio_board', 'aux', 'button_1', 'button_2', 'button_3')]
IN_L = [k+'_L' for k in ('shell', 'face', 'inserts_hinge', 'inserts_baffle', 'inserts_tray', *ARM, 'screws_face', 'slot_seal', 'battery', 'cradle', 'charger', 'usb_tray', 'tray_screw', 'light', 'gauge', 'switch', 'button_4')]
RIGHT = [k+'_R' for k in ('foam', 'frame', 'magnets', 'basket', 'holders', 'baffle', 'inserts_driver', 'driver', 'clamp', 'driver_screws', 'screws_baffle')]+IN_R+CABLES_R
APART = {**{k: -95 for k in ('foam_R', 'frame_R', 'magnets_R', 'basket_R')}, 'screws_baffle_R': -58, 'holders_R': -46, 'baffle_R': -20, 'inserts_driver_R': -20, 'driver_R': 14, 'clamp_R': 32, 'driver_screws_R': 46, **{k+'_R': 62 for k in ARM}, 'oring_R': 54, 'screws_hinge_R': 46, 'shell_R': 78, 'inserts_': 78, 'slot_seal_R': 78, 'screws_face_R': 128, 'bluetooth_R': 142, 'face_R': 172, 'audio_board_R': 108, **{k: 108 for k in CABLES_R}}
LIGHT = dict(shell='#b3b9c1', face='#a4abb4', dark='#3a3d42', petg='#4a4e55', braid='#3b3e44')                # light plastic, so that every cable stands out
COLORS = {  # filament colours: shell, face, ring, band, dark and light yarn
 'graphite': ('#383b40', '#33363b', '#c8501a', '#17181a', '#1d1f22', '#6a6e75'), 'black': ('#1b1c1e', '#1b1c1e', '#1b1c1e', '#141517', '#111214', '#3e4146'), 'sand': ('#c9c0b0', '#bfb6a6', '#8d8577', '#2a2927', '#4a463f', '#8f887b'),
 'grey': ('#d4d6d9', '#cccfd3', '#c8501a', '#1d1f22', '#1d1f22', '#62666d'), 'forest': ('#3e4f45', '#38483f', '#c9a45a', '#1a1d1b', '#1c211e', '#5a665e'), 'blue': ('#3b5673', '#354e69', '#e2dccf', '#17191c', '#1b222b', '#5a6b80')}
def color(k): s, f, r, d, k0, k1 = COLORS[k]; return dict(shell=s, face=f, ring=r, dark=d, rail=d, knit=[k0, k1], soft=d, arm=d)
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
HANG = RIGHT+['shoulder_R', 'set_screw_R', 'cover_R', 'lid_screw_R', 'rail_', 'mesh', 'wire_']                              # the right cup on its end of the band, which leaves the picture at the top
STILLS = {
 'cushion': job('cushion', [-.5, 1, .22], only=HANG, move={k: [-62, 0, 0] for k in CUSHION}, bg=SOFT, h=1100, target=[34, 0, 4], dist=540, floor=-60),
 'apart': job('apart', [.5, 1, .3], only=RIGHT, move={k: [v, 0, 0] for k, v in APART.items()}, bg=SOFT, w=2000, h=1100, shadow=0),
 'cutaway': job('cutaway', [.1, 1, .07], npz='cad/out/cutaway.npz', bg=SOFT, w=1800, h=1180, shadow=0, front=14, colors=dict(shell='#a4abb4', face='#a4abb4', dark='#3a3d42', petg='#4a4e55'), target=[XB+8, 0, 4], dist=408, marks=dict(cushion=cup(-10, 44, -14), basket=cup(-.5, 22, 6), ring=cup(0, 39.3, 1.1), driver=cup(8, 14, 20), board=cup(15, 20, 35), face=cup(0, -4, 40), shell=cup(0, 45, 30), stem=cup(0, 62, 13), hinge=cup(6, 43, 14), button=cup(0, -47, 20), air=cup(0, -33, 27), baffle=cup(0, -38, 2.5))),
 'wires_R': job('wires_R', [-1, .1, .06], only=IN_R+CABLES_R, target=[XB+18, 0, -1], dist=352, bg=SOFT, w=1800, h=1300, shadow=0, front=9, colors=LIGHT, marks=dict(loop=on('R_band', 'braid', .56), tie=on('R_band', 'braid', .95), plugd=cup(-3, -42, 5), amp=cup(33, 3, 2), xha=cup(-2, 20, 22), xhb=cup(9, 20, 22), aux=cup(21.5, -28, 19), power=cup(-19.5, 1, 31), keys=cup(19.6, -4, 34), pluge=cup(28.6, 3, 27.5), buttons=cup(9, -31, 25))),
 'wires_L': job('wires_L', [1, .1, .06], only=IN_L+CABLES_L, target=[-XB-18, 0, -1], dist=352, bg=SOFT, w=1800, h=1300, shadow=0, front=9, colors=LIGHT, marks=dict(loop=on('L_band', 'braid', .56, left), tie=on('L_band', 'braid', .95, left), plugb=left(3, -42, 5), battery=left(0, 8, 24), pluga=left(-33.4, 6, 14), plugc=left(-28.6, 3, 27), charger=left(-17, -36, 16), gauge=left(-31, -24, 16), switch=left(0, -31, 24), button=left(14, -35, 22), driver=left(-17, 13, 29))),
 'xray': job('xray', [.3, -1, .16], hide=['foam_', 'frame_', 'magnets_', 'basket_', 'holders_', 'clamp_', 'driver_screws_', 'screws_', 'tray_screw_', 'inserts_', 'slot_seal_', 'set_screw_', 'lid_screw_', 'slide_ring_', 'pad_', 'mesh'], paint={**{k: 'ghost' for k in ('shell_', 'baffle_', 'shoulder_', 'arm_', 'rail_')}, **{k: 'ghost2' for k in ('face_', 'cradle_', 'usb_tray_', 'socket_', 'cover_')}}, bg=SOFT, w=2000, h=1160, zoom=.84, shadow=0,
   marks=dict(battery=left(0, 4, 26), charger=left(-17, -36, 18), switch=left(0, -36, 18), band=on('band', 'w_red', .5, None), loopL=on('L_band', 'braid', .5, left), loopR=on('R_band', 'braid', .5), bluetooth=cup(-8, 0, 30), amp=cup(31, 6, 16), buttons=cup(*BTN[0]), driverR=cup(0, 0, 8), driverL=left(0, 0, 8))),
 'board': job('board', [0, -1, .16], npz='cad/out/board.npz', bg=SOFT, w=1800, h=960, shadow=0, zoom=.72, front=6, marks={**{f'l{i}': (-30.97, -2.4, y+(y+1.27)*.6) for i, y in enumerate((7.62, 5.08, 2.54, 0, -2.54, -5.08, -7.62, -10.16))}, **{f'r{i}': (33.51, -2.4, y+(y+7.62)*.6) for i, y in enumerate((-5.08, -7.62, -10.16))}, 'cap': (9, -6.5, 8.6), 'res': (10.2, -3.8, 2.54), 'amp': (-4, -5.5, 1)}),
 'hinge': job('hinge', [-.62, 1, .3], only=[k+'_R' for k in ARM], move=dict(socket_in_R=[-27, 0, 0], pad_in_R=[-15, 0, 0], socket_out_R=[27, 0, 0], pad_out_R=[15, 0, 0], oring_R=[-44, 0, 0], screws_hinge_R=[-58, 0, 0]), bg=SOFT, w=1500, h=900, shadow=0, target=[XB+PIN_Z-10, 0, PIN_Y+9], dist=300, colors=dict(petg='#4a4e55', arm='#33363b', soft='#c8501a')),
 'plate': job('plate', [.12, -1, 1.15], npz='cad/out/plate.npz', bg=SOFT, w=1800, h=1000, zoom=1.04),
 'worn': job('worn', [.75, 1, .16], npz='cad/out/scene.npz', worn='cad/out/worn_still.npz', hide=['cable_'], target=[0, -4, 22], dist=800, bg=SOFT, w=1500, h=1250, shadow=0),
 'controls_R': job('controls_R', [.62, .5, -1], only=BODY, bg=SOFT, w=1400, h=1050, shadow=0, zoom=1.02, marks=dict(a=cup(*BTN[0]), b=cup(*BTN[1]), c=cup(*BTN[2]), aux=cup(*rim(317, 20)))),
 'controls_L': job('controls_L', [-.62, .12, -1], only=[k+'_L' for k in ('foam', 'frame', 'magnets', 'basket', 'holders', 'baffle', 'driver')]+[k for k in IN_L if not k.startswith(('arm', 'slide_ring'))], bg=SOFT, w=1400, h=1050, shadow=0, zoom=1.02, marks=dict(power=left(*rim(270, 20)), usb=left(*rim(244, 20)), check=left(*rim(291, 20)), gauge=left(*rim(218, 20)))),
}
def hero(k): return job(f'hero_{k}', [.8, 1.18, .27], w=1900, h=1500, colors=color(k), shade=.42)
ease = lambda t: t*t*(3-2*t)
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
        ball = [XB+PIN_Z, 0, PIN_Y]; go = [k+'_R' for k in ('shell', 'face', 'socket_out', 'socket_in', 'pad_out', 'pad_in', 'oring', 'screws_hinge', 'inserts_hinge')]
        fr = [{k: dict(turn=[-22*u+3, [0, 1, 0], ball]) for k in go} for u in there_and_back(n)]
        j = job(name, [-.3, 1, .16], only=go+['arm_R', 'slide_ring_R'], paint=dict(shell_='ghost', face_='ghost'), target=[XB+17, 0, 34], dist=360, shadow=0, colors=dict(petg='#4a4e55', arm='#c8501a', soft='#d9dde2'))
    if name == 'film_wear':
        m = 72; up = [round(i*(m-1)/(n*.44)) for i in range(int(n*.44)+1)]; order = up+[m-1]*(n-2*len(up))+up[::-1]; fr = None; j = job(name, [.34, 1, .1], npz='cad/out/scene.npz', worn='cad/out/worn.npz', hide=['cable_'], target=[0, 0, 30], dist=940, floor=-250, order=order, shadow=0)
    d = TMP/name; shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True); j.update(**({'frames': fr} if fr else {}), bg=SOFT, path=f'cad/out/frames/{name}/%04d.png', w=int(1280*Q)//2*2, h=int(800*Q)//2*2, samples=16 if DRAFT else 64); return j
def finish_film(name):
    VID.mkdir(exist_ok=True); py = ROOT/'.venv-blender/Scripts/python.exe'; ff = subprocess.run([str(py), '-c', 'import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())'], capture_output=True, text=True).stdout.strip()
    subprocess.run([ff, '-y', '-loglevel', 'error', '-framerate', '6' if DRAFT else '24', '-i', str(TMP/name/'%04d.png'), '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '21', '-preset', 'slow', '-movflags', '+faststart', str(VID/f'{name[5:]}.mp4')], check=True)
    fr = sorted((TMP/name).glob('*.png')); Image.open(fr[len(fr)//2 if name != 'film_cushion' else len(fr)//2]).save(IMG/f'{name}.webp', quality=86, method=6)
def split():
    "the scene once more, with the screws and inserts of each place under a name of their own, so that a picture can show only some of them"
    a, b = ROOT/'cad/out/scene.npz', ROOT/'cad/out/scene_split.npz'
    if not b.exists() or b.stat().st_mtime < a.stat().st_mtime:
        import steps; np.savez(b, **{k+'|'+q: v for k, r in steps.load().items() for q, v in zip('vfnt', r)})
def main(names):
    split(); IMG.mkdir(exist_ok=True); jobs = [hero(k) for k in COLORS] if 'hero' in names else []; jobs += [STILLS[n] for n in STILLS if n in names or n.split('_')[0] in names]; films = [n for n in names if n.startswith('film_')]; jobs += [film(n) for n in films]
    marks = shoot(jobs)
    if marks: f = ROOT/'render/marks.json'; m = json.loads(f.read_text()) if f.exists() else {}; m.update({pathlib.Path(k).stem[4:]: v for k, v in marks.items()}); f.write_text(json.dumps(m, indent=1))
    for j in jobs:
        if '%' not in j['path']: im = Image.open(ROOT/j['path']); im.save(IMG/(pathlib.Path(j['path']).stem[4:]+'.webp'), quality=88, method=6)
    for n in films: finish_film(n)
if __name__ == '__main__': main([a for a in sys.argv[1:] if not a.startswith('--')])
