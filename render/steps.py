"""One picture for each step of the build guide: finished parts are grey, the new part is orange or in its own colour, an arrow shows its way.
    python render/steps.py [--draft] [step ...]        pictures (docs/img/step_<step>.webp)
    python render/steps.py --check [step ...]          can every part get to its place, past everything that is already there? (CAD Python, after fea/export.py)"""
import math, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parent.parent; sys.path[:0] = [str(ROOT/'render'), str(ROOT/'cad')]
from params import *
from shapes import frame as wall_at, Pos
from made import USB_AT, TRAY_X, TRAY_Z, BTN_AT, AUX_AT
IMG, OUT = ROOT/'docs/img', ROOT/'cad/out'; XB = GAP/2+CU_T+CU_BOSS; SOFT = ['#eef0f3', '#d9dde2']
PLASTIC = {'shell', 'face', 'ring', 'petg', 'arm', 'dark', 'soft', 'clear', 'tool', 'tool2'}
sides = lambda s, *n: [f'{q}_{s}' for q in n]
# where the parts lie in the picture. in: cup on its outer plate, open side up. out: cushion side down. back: headband upside down. world: as you wear it, or the bending tool on the table
def frame(f, s):
    c = {'R': np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.]]), 'L': np.array([[0, -1, 0], [0, 0, 1], [-1, 0, 0.]])}[s]; o = np.array([0, 0, -XB])          # world to cup
    return {'in': (np.diag([-1, 1, -1.])@c, np.diag([-1, 1, -1.])@o), 'out': (c, o), 'back': (np.diag([-1, 1, -1.]), np.zeros(3)), 'world': (np.eye(3), np.zeros(3))}[f]
def group(c, name):
    "which screws or inserts these are, from places in the cup"
    hinge = (abs(abs(c[:, 0])-SOCK_X) < 5) & (abs(c[:, 1]-PIN_Y) < 5); tray = (np.linalg.norm(c[:, :2]-TRAY_SCREW, axis=1) < 6) & name.startswith('inserts_'); return np.where(hinge, 'hinge', np.where(c[:, 2] < 12, 'baffle', np.where(tray, 'tray', 'driver' if name.startswith('inserts_') else 'face')))
def load():
    "the scene, with screws, inserts and the four wires of the headband split into groups of their own"
    z = {**np.load(OUT/'bending.npz'), **np.load(OUT/'scene.npz')}; S = {}
    for k in z:
        if not k.endswith('|v'): continue
        n, m, _ = k.split('|'); V, F, N, T = (z[f'{n}|{m}|{q}'] for q in 'vfnt'); s = n[-1]
        if n.startswith(('screws_', 'inserts_')):
            R, o = frame('out', s); g = group((V@R.T+o)[F].mean(1), n)
            for q in np.unique(g): S[f'{n[:-2]}_{q}_{s}|{m}'] = V, F[g == q], N, T
        elif n == 'cable_band': S[f'wire_{m[2:]}|{m}'] = V, F, N, T
        else: S[f'{n}|{m}'] = V, F, N, T
    return S
TRAY_SCREW = np.array([*(USB_AT.location*Pos(TRAY_X, 0, TRAY_Z)).position])[:2]
def pick(S, names): return [k for k in S if any(k.split('|')[0] == n or (n.endswith('*') and k.startswith(n[:-1])) for n in names)]
CUSH = lambda s: sides(s, 'foam', 'frame', 'magnets', 'basket')
HINGE_ = lambda s: sides(s, 'inserts_hinge', 'inserts_baffle', 'arm', 'slide_ring', 'slot_seal', 'socket_out', 'socket_in', 'pad_out', 'pad_in', 'oring', 'spacers', 'screws_hinge')
BAND = ['steel_front', 'steel_back', 'mesh', 'wire_*']; ENDS = ['shoulder_R', 'shoulder_L']; LIDS = ['cover_R', 'cover_L', 'lid_screw_R', 'lid_screw_L']
R1 = ['shell_R', *HINGE_('R')]; RB = ['button_1_R', 'button_2_R', 'button_3_R']; R2 = R1+['face_R', 'bluetooth_R', 'screws_face_R', 'cable_R_power', 'shrink_R']; R3 = R2+RB+['aux_R', 'cable_R_buttons']; R4 = R3+['audio_board_R', 'xh_A_R', 'xh_B_R', 'cable_R_sound_in', 'cable_R_sound_out', 'cable_R_amplifier', 'plug4_R']
L1 = ['shell_L', *HINGE_('L'), 'inserts_tray_L']; L2 = L1+['light_L', 'gauge_L']; L3 = L2+['cradle_L', 'battery_L', 'face_L', 'screws_face_L', 'cable_L_battery', 'plug2_L']; L4 = L3+['switch_L', 'button_4_L']; L5 = L4+['usb_tray_L', 'charger_L', 'tray_screw_L', 'cable_L_5v', 'cable_L_ground', 'cable_L_light', 'cable_L_on', 'cable_L_test', 'plug4_L']
wall = lambda d, r: tuple(np.array([1, -1, 0])*r*np.array([*wall_at(d, Z_BTN).z_dir]))                                   # straight out of the wall of the cup, in the frame "in" (x is mirrored there)
SL, CL = math.sin(math.radians(LEAN)), math.cos(math.radians(LEAN)); STEM = np.array([-SL, 0, CL]); down = lambda r: tuple(-STEM*r)
DEEP = (25, 0, -31)                                                                                                     # way of a right shoulder off the steel, world
flip = lambda v: (-v[0], v[1], -v[2])
AXIS = np.array([0, CL, SL])                                                                                            # direction of the arm in the frame "in"
LIDWAY = (.86, 0, .51)                                                                                                  # the lid comes from the head's side
TRAY = [tuple(np.array(wall(244, -26))+np.array([wall(244, -1)[1], -wall(244, -1)[0], 0])*9+[0, 0, q]) for q in (36, 0)]                                                      # the charger comes in from the middle of the cup, below the screw post
# done: parts that are already there. new: {part: offset in the picture}. way: offsets the check tries before that, if the way is not straight. arrows: where they start and end (without: from each new part)
PICS = {
 'first_part': dict(frame='world', side='R', done=[], new={'arm_R': (0, 0, 0)}, turn={'arm_R': 90}, view=[-.35, 1, 1.0], h=620, shadow=1, arrows=[]),
 'tool': dict(frame='world', side='R', done=['tool_body'], new={'bearing_a': (-52, 0, 0), 'bearing_b': (52, 0, 0), 'bolt_a': (0, 34, 0), 'bolt_b': (0, 34, 0), 'nut_a': (0, -26, 0), 'nut_b': (0, -26, 0), 'tool_yoke': (0, -58, 0), 'bearing_m': (0, -58, 0), 'bolt_m': (0, -58, 0), 'nut_m': (0, -58, 0), 'screw': (0, 0, 46), 'tool_knob': (0, 0, 66)}, still=('bolt_a', 'bolt_b', 'nut_a', 'nut_b', 'bearing_m', 'bolt_m', 'nut_m', 'screw'), view=[-.6, -1, .55], h=1000, shadow=1),
 'cut': dict(frame='world', side='R', done=['gauge'], new={'finished': (0, 0, 0)}, view=[0, -.55, 1.3], h=700, shadow=1, arrows=[]),
 'inserts_shell': dict(frame='in', side='L', done=['shell_L'], new={'inserts_baffle_L': (0, 0, 24), 'inserts_hinge_L': (0, 0, 24), 'inserts_tray_L': (0, 0, 24)}, view=[.3, -1, 1.35]),
 'inserts_baffle': dict(frame='out', side='R', done=['baffle_R'], new={'inserts_driver_R': (0, 0, 22)}, view=[.3, -1, .95]),
 'magnets': dict(frame='out', side='R', done=CUSH('R')+['baffle_R'], new={'holders_R': (0, 0, 30)}, view=[.3, -1, .95]),
 'driver': dict(frame='out', side='R', done=['baffle_R', 'inserts_driver_R', 'holders_R'], new={'driver_R': (0, 0, 32), 'clamp_R': (0, 0, 50), 'driver_screws_R': (0, 0, 66)}, view=[.3, -1, .6]),
 'speaker_plug': dict(frame='out', side='R', done=['baffle_R', 'inserts_driver_R', 'holders_R', 'driver_R', 'clamp_R', 'driver_screws_R'], new={'cable_R_driver': (0, 0, 0), 'plugm_R': (0, 0, 0)}, point={'plugm_R': (20, 0, 8)}, view=[.5, -1, .8]),
 'pads': dict(frame='in', side='R', done=[], new={'socket_out_R': (-20, 0, 0), 'pad_out_R': (-20, 0, 17), 'socket_in_R': (20, 0, 0), 'pad_in_R': (20, 0, 17)}, turn={'socket_in_R': 180, 'pad_in_R': 180}, rest={'pad_out_R': (-20, 0, 0), 'pad_in_R': (20, 0, 0)}, still=('socket_out_R', 'socket_in_R'), paint={'pad_out_R': 'accent', 'pad_in_R': 'accent', 'socket_out_R': 'done', 'socket_in_R': 'done'}, view=[.2, -1, 1.0], h=760),
 'half_out': dict(frame='in', side='R', done=['shell_R', 'inserts_hinge_R', 'inserts_baffle_R'], new={'socket_out_R': (0, 0, 30), 'pad_out_R': (0, 0, 30), 'spacers_R': (0, 0, 52)}, ways={'socket_out_R': [(0, -5, 34), (0, -5, 5), (0, 0, 5)], 'pad_out_R': [(0, -5, 34), (0, -5, 5), (0, 0, 5)]}, view=[.4, -1, 1.0]),
 'arm': dict(frame='in', side='R', done=['shell_R', 'inserts_hinge_R', 'inserts_baffle_R', 'socket_out_R', 'pad_out_R', 'spacers_R'], new={'arm_R': tuple(-AXIS*36+[0, 0, 7]), 'slot_seal_R': tuple(-AXIS*36+[0, 0, 7])}, way=[tuple(-AXIS*68+[0, 0, 40]), tuple(-AXIS*68+[0, 0, 7]), tuple(-AXIS*6+[0, 0, 7])], view=[.55, -1, 1.1], arrows=[((14, 22, -4), (14, 52, -2))]),
 'ring': dict(frame='in', side='R', done=['shell_R', 'arm_R'], new={'slide_ring_R': (0, 20, 1.4)}, view=[-.8, .75, .9], target=(0, 104, -10), dist=170, h=760),
 'half_in': dict(frame='in', side='R', done=['shell_R', 'inserts_hinge_R', 'inserts_baffle_R', 'arm_R', 'slot_seal_R', 'socket_out_R', 'pad_out_R', 'spacers_R'], new={'socket_in_R': (0, 0, 25), 'pad_in_R': (0, 0, 25), 'oring_R': (0, 0, 42), 'screws_hinge_R': (0, 0, 56)}, ways={'socket_in_R': [(0, -9, 30), (0, -4.5, 5)]}, view=[.5, -1, .75], target=(0, 38, 6), dist=300),
 'wires': dict(frame='back', side='R', done=['steel_front', 'steel_back'], new={'wire_*': (0, 0, 17)}, view=[.25, -1, .95], h=700, clip=(2, -103, 1), arrows=[((0, 18, -122), (0, 18, -137)), ((0, -18, -122), (0, -18, -137))]),
 'mesh': dict(frame='back', side='R', done=['mesh', 'steel_front', 'wire_white', 'wire_blue'], new={'steel_back': (0, 0, 0), 'wire_red': (0, 0, 0), 'wire_black': (0, 0, 0)}, swing=46, view=[.45, -1, .85], h=760, clip=(2, -103, 1), arrows=[]),
 'shoulder_R': dict(frame='back', side='R', done=BAND, new={'shoulder_R': flip(DEEP)}, view=[.3, -1, .75]),
 'shoulder_L': dict(frame='back', side='R', done=BAND+['shoulder_R'], new={'shoulder_L': (25, 0, 31)}, view=[-.3, -1, .75]),
 'sleeve': dict(frame='back', side='R', done=BAND+ENDS, new={'cable_R_band': (0, 0, 0)}, clip=(2, -40, 1), view=[.75, -1, .7], target=(-76, 0, -92), dist=250),
 'lid': dict(frame='back', side='R', done=BAND+ENDS+['cable_R_band'], new={'cover_R': tuple(22*q for q in LIDWAY), 'lid_screw_R': tuple(40*q for q in LIDWAY)}, clip=(2, -40, 1), view=[.75, -1, .7], target=(-72, 0, -96), dist=250),
 'button_wires': dict(frame='in', side='R', done=R1, new={'button_1_R': wall(270-BTN_DEG, 42), 'button_2_R': wall(270, 42), 'button_3_R': wall(270+BTN_DEG, 42)}, lines=[(d, 34, -24) for d in (270-BTN_DEG, 270, 270+BTN_DEG)], arrows=[], view=[.25, -1, .8]),
 'buttons': dict(frame='in', side='R', done=R2, new={'button_1_R': wall(270-BTN_DEG, 30), 'button_2_R': wall(270, 30), 'button_3_R': wall(270+BTN_DEG, 30), 'aux_R': wall(317, -26)}, view=[.25, -1, .8]),
 'bluetooth_wires': dict(frame='in', side='R', done=RB, new={'bluetooth_R': (0, 0, 0), 'cable_R_buttons': (0, 0, 0), 'cable_R_power': (0, 0, 0), 'shrink_R': (0, 0, 0)}, view=[.12, -.75, 1.6]),
 'face_R': dict(frame='in', side='R', done=R1, new={'face_R': (0, 0, -44), 'bluetooth_R': (0, 0, 36), 'screws_face_R': (0, 0, 58)}, still=('screws_face_R',), view=[.6, -1, .42]),
 'amplifier': dict(frame='in', side='R', done=R3, new={'audio_board_R': (0, 0, 36)}, view=[.8, -.9, .95]),
 'plugs_FG': dict(frame='in', side='R', done=R3+['audio_board_R'], new={'xh_A_R': (0, 0, 24), 'xh_B_R': (0, 0, 24)}, view=[.15, -1, 1.15]),
 'light': dict(frame='in', side='L', done=L1, new={'light_L': wall(218, -16), 'gauge_L': wall(218, -34)}, view=[-1, .15, 1.05], target=(26, -20, -22), dist=230),
 'battery': dict(frame='out', side='L', done=['cradle_L'], new={'battery_L': (0, 0, 26)}, view=[.45, -1, .8], h=800),
 'face_L': dict(frame='in', side='L', done=L2, new={'face_L': (0, 0, -44), 'cradle_L': (0, 0, 36), 'battery_L': (0, 0, 36), 'screws_face_L': (0, 0, 60)}, together=[['cradle_L', 'battery_L']], still=('screws_face_L',), view=[.6, -1, .42]),
 'switch': dict(frame='in', side='L', done=L3, new={'switch_L': wall(270, 40), 'button_4_L': wall(270+BTN_DEG, 32)}, view=[.25, -1, .8]),
 'charger': dict(frame='in', side='L', done=['usb_tray_L'], new={'charger_L': wall(244, 20)}, view=[.2, -1, 1.0], h=760),
 'charger_in': dict(frame='in', side='L', done=L4+['cable_L_5v', 'cable_L_ground', 'cable_L_light', 'cable_L_on', 'cable_L_test'], new={'usb_tray_L': (0, 0, 34), 'charger_L': (0, 0, 34), 'tray_screw_L': (0, 0, 60)}, ways={'usb_tray_L': TRAY, 'charger_L': TRAY}, together=[['usb_tray_L', 'charger_L']], view=[.25, -1, 1.0]),
 'thread': dict(frame='world', side='R', done=BAND+ENDS+LIDS+['shell_R', 'face_R', 'inserts_hinge_R', 'inserts_baffle_R', 'arm_R', 'slide_ring_R', 'slot_seal_R', 'socket_out_R', 'socket_in_R', 'screws_hinge_R', 'button_1_R', 'button_2_R', 'button_3_R'], new={}, shift={'shell_R': down(74), 'face_R': down(74), 'inserts_hinge_R': down(74), 'inserts_baffle_R': down(74), 'arm_R': down(74), 'slide_ring_R': down(74), 'slot_seal_R': down(74), 'socket_out_R': down(74), 'socket_in_R': down(74), 'screws_hinge_R': down(74), 'button_1_R': down(74), 'button_2_R': down(74), 'button_3_R': down(74)}, rope=True, view=[-1, .75, .12], target=(82, 0, 52), dist=390, arrows=[((85, 16, 24), (83, 16, 60))]),
 'fits': dict(frame='world', side='R', done=['shoulder_R'], new={'arm_R': down(52), 'slide_ring_R': down(26), 'socket_out_R': tuple(-STEM*52+[26, 0, 0]), 'socket_in_R': tuple(-STEM*52-[26, 0, 0])}, rest={'socket_out_R': down(52), 'socket_in_R': down(52)}, view=[-.55, 1, .16], target=(80, 0, 42), dist=470),
 'plug_BD': dict(frame='in', side='R', done=[n for n in R4 if n != 'plug4_R']+['cable_R_band', 'tie_1_R', 'tie_2_R'], new={'plug4_R': (0, 0, 20)}, view=[.2, -.55, 1.5], target=(3, -26, -10), dist=250),
 'first_sound': dict(frame='world', side='R', done=BAND+ENDS+LIDS+R4+L5+['cable_*', 'plugm_R', 'plugm_L', 'tie_1_R', 'tie_2_R', 'tie_1_L', 'tie_2_L'], new={f'{n}_{q}': (way, 0, 0) for q, way in (('R', -36), ('L', 36)) for n in ('baffle', 'driver', 'clamp', 'driver_screws', 'inserts_driver', 'holders')}, still=[f'{n}_{q}' for q in 'RL' for n in ('driver', 'clamp', 'driver_screws', 'inserts_driver', 'holders')], view=[.42, -1, .3], h=900, zoom=.98, arrows=[]),
 'stop_screw': dict(frame='world', side='R', done=BAND+ENDS+LIDS+['shell_R', 'arm_R'], new={'set_screw_R': (-20, 0, -1.4)}, view=[-1, .7, .1], target=(80, 0, 76), dist=230),
 'ties': dict(frame='in', side='R', done=R4, new={'cable_R_band': (0, 0, 0), 'tie_1_R': (0, 0, 0), 'tie_2_R': (0, 0, 0), 'plug4_R': (0, 0, 0)}, point={'tie_1_R': (30, 0, 8), 'plug4_R': (0, -26, 8)}, view=[.12, -.75, 1.6]),
 'close': dict(frame='in', side='R', done=R4+['cable_R_band', 'tie_1_R', 'tie_2_R'], new={'baffle_R': (0, 0, 44), 'driver_R': (0, 0, 44), 'clamp_R': (0, 0, 44), 'driver_screws_R': (0, 0, 44), 'inserts_driver_R': (0, 0, 44), 'holders_R': (0, 0, 44), 'screws_baffle_R': (0, 0, 66)}, still=('driver_screws_R', 'inserts_driver_R', 'holders_R'), view=[.5, -1, .55]),
 'cushion_on': dict(frame='in', side='R', done=R4+['baffle_R', 'driver_R', 'holders_R', 'screws_baffle_R'], new={q: (0, 0, 40) for q in CUSH('R')}, view=[.5, -1, .55])}
def turned(V, a, c): t = math.radians(a); R = np.array([[1, 0, 0], [0, math.cos(t), -math.sin(t)], [0, math.sin(t), math.cos(t)]]); return (V-c)@R.T+c, R
SMALL = ('screws_', 'inserts_', 'holders_', 'driver_screws_')
import band; MIDDLE = -float(band.at(band.HALF)[2]-BEND_R+IN)                                                          # middle of the curve of the band, in the frame "back"
def job(name, S, draft):
    from pictures import job as base
    p = PICS[name]; R, o = frame(p['frame'], p['side']); out = {}; marks = {}; k = 0; seen = []
    def put(key, off, mat, spin=0, swing=0):
        V, F, N, T = S[key]; V, N = V@R.T+o, N@R.T
        if spin: c = (V.min(0)+V.max(0))/2; V, Q = turned(V, spin, c); N = N@Q.T
        if 'clip' in p and key.startswith('cable_'): a, lim, sg = p['clip']; F = F[sg*(V[F].mean(1)[:, a]-lim) < 0] if len(F) else F
        if swing: a = math.radians(swing); m = np.array([0, 0, MIDDLE]); Q = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); V, N = (V-m)@Q.T+m, N@Q.T
        q = key.split('|')[0]+f'#{len(out)}|{mat}|'; out[q+'v'], out[q+'f'], out[q+'n'], out[q+'t'] = (V+np.array(off, float)).astype('f4'), F, N.astype('f4'), T; return V[np.unique(F)]
    for key in pick(S, p['done']): n, m = key.split('|'); put(key, p.get('shift', {}).get(n, (0, 0, 0)), 'done' if m in PLASTIC else m)
    for n, off in p['new'].items():
        P = []
        for key in pick(S, [n]): m = key.split('|')[1]; P.append(put(key, off, p.get('paint', {}).get(n, 'accent') if m in PLASTIC else m, p.get('turn', {}).get(n, 0), p.get('swing', 0)))
        go = np.array(off, float)-p.get('rest', {}).get(n, (0, 0, 0)); l = np.linalg.norm(go)
        if 'arrows' not in p and l > 6 and n not in p.get('still', ()):
            V = np.vstack(P)+p.get('rest', {}).get(n, (0, 0, 0)); d = go/l
            if n.startswith(SMALL): f = V[np.argmax(V[:, :2]@np.array(p['view'][:2]))]; V = V[np.linalg.norm(np.cross(V-f, d), axis=1) < 6.5]                      # of several small parts the one in front gets the arrow
            c = (V.min(0)+V.max(0))/2; h = np.abs((V-c)@d).max()
            if all(d@e < .9 or np.linalg.norm(np.cross(c-q, d)) > 9 for q, e in seen): seen.append((c, d)); marks[f'a{k}'], marks[f'b{k}'] = c+d*max(l-h-1, l*.55), c+d*min(h*.4, l*.2); k += 1        # one arrow is enough for parts on the same way
        if n in p.get('point', {}): V = np.vstack(P); c = (V.min(0)+V.max(0))/2; e = np.array(p['point'][n], float); marks[f'a{k}'], marks[f'b{k}'] = c+e, c+e*.2; k += 1
    for a, b in p.get('arrows', ()): marks[f'a{k}'], marks[f'b{k}'] = np.array(a, float), np.array(b, float); k += 1
    if p.get('rope'):                                                                                                    # the cable between shoulder and arm, pulled straight
        from soft import tess; from shapes import rod
        a, b = np.array([82.19168, 0, 66.])+STEM*30, np.array([82.19168, 0, 66.])-STEM*96; V, F, N = tess(rod(tuple(a), tuple(b-a), float(np.linalg.norm(b-a)), CABLE), .02, .1); out['rope|braid|v'], out['rope|braid|f'], out['rope|braid|n'], out['rope|braid|t'] = V.astype('f4'), F.astype('i4'), N.astype('f4'), np.zeros((0, 2), 'f4')
    for d, a, b in p.get('lines', ()):                                                                                   # the two wires of a button, straight through its hole
        from soft import tess; from shapes import rod
        u = np.array(wall(d, 1)); f = wall_at(d, Z_BTN); c = np.array([-1, 1, -1])*[*f.origin]
        for q in (1, -1): s = c+np.array([-u[1], u[0], 0])*1.1*q; V, F, N = tess(rod(tuple(s+u*b), tuple(u), a-b, 1.3), .02, .1); k2 = f'line{len(out)}|red|'; out[k2+'v'], out[k2+'f'], out[k2+'n'], out[k2+'t'] = V.astype('f4'), F.astype('i4'), N.astype('f4'), np.zeros((0, 2), 'f4')
    f = OUT/f'step_{name}.npz'; np.savez(f, **out); extra = {q: p[q] for q in ('target', 'dist', 'zoom') if q in p}
    if 'target' in extra: extra['target'] = list(map(float, extra['target']))
    return base('step_'+name, p['view'], w=1200, h=p.get('h', 900), npz=str(f.relative_to(ROOT)).replace('\\', '/'), bg=SOFT, colors=dict(done='#c9cdd3', accent='#dd5a22', braid='#3b3e44', dark='#3a3d42'), front=7, shadow=int(p.get('shadow', p['frame'] in ('in', 'out'))), marks={q: list(map(float, v)) for q, v in marks.items()}, **extra)
def arrow(im, a, b):
    "a flat orange arrow with a white rim"
    from PIL import Image, ImageDraw
    k = 3; w, h = im.size; L = Image.new('RGBA', (w*k, h*k)); d = ImageDraw.Draw(L); a, b = np.array(a)*[w*k, h*k], np.array(b)*[w*k, h*k]; l = np.linalg.norm(b-a)
    if l < .03*w*k: return im
    u = (b-a)/l; n = np.array([-u[1], u[0]]); t = .0052*w*k; H = min(.030*w*k, l*.55); W = H*.52; e = b-u*H
    shape = lambda g: [tuple(q) for q in (a-u*g+n*(t+g), e-u*g+n*(t+g), e-u*g+n*(W+1.6*g), b+u*2.1*g, e-u*g-n*(W+1.6*g), e-u*g-n*(t+g), a-u*g-n*(t+g))]
    d.polygon(shape(.0036*w*k), fill=(255, 255, 255, 235)); d.polygon(shape(0), fill=(207, 74, 20, 255)); return Image.alpha_composite(im.convert('RGBA'), L.resize((w, h), Image.LANCZOS)).convert('RGB')
def main(names, draft):
    from PIL import Image; from shoot import shoot, keep
    S = load(); jobs = [job(n, S, draft) for n in names]; parts = [jobs[i::3] for i in range(3)]; marks = {}
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(3) as ex:
        for m in ex.map(shoot, [q for q in parts if q]): marks.update(m)
    for n, j in zip(names, jobs):
        im = Image.open(ROOT/j['path']).convert('RGB'); m = marks.get(j['path'], {})
        for i in range(sum(q[0] == 'a' for q in m)): im = arrow(im, m[f'a{i}'], m[f'b{i}'])
        keep(im, IMG/f'step_{n}.webp', quality=86, method=6); (OUT/f'step_{n}.npz').unlink(); print(n, im.size)
def wiggle(A, B, out, goal=30., plane=False, tries=9000, tol=.8, seed=1):
    "looks for a way out of (and so into) the cup: small moves and turns at random that never cut into anything. plane: only up, down and tilting from front to back"
    from scipy.spatial.transform import Rotation
    rng = np.random.default_rng(seed); V = np.vstack([a.to_mesh().vert_properties[:, :3] for a in A]); c = (V.min(0)+V.max(0))/2; out = np.array(out, float)/np.linalg.norm(out); boxes = [np.array(b.bounding_box()) for b in B]
    def cut(t, r, lim):
        R = Rotation.from_rotvec(r).as_matrix(); T = np.c_[R, c+t-R@c]; v = 0
        for a in A:
            q = a.transform(T); b0 = np.array(q.bounding_box())
            for b, e in zip(B, boxes):
                if (b0[:3] < e[3:]).all() and (e[:3] < b0[3:]).all(): v += (q ^ b).volume()
                if v > lim: return v
        return v
    lim = cut(np.zeros(3), np.zeros(3), 1e9)+tol; S = [(0., np.zeros(3), np.zeros(3))]
    for i in range(tries):
        k = max(rng.integers(len(S), size=3), key=lambda j: S[j][0]) if rng.random() < .8 else rng.integers(len(S)); _, t, r = S[k]; q = rng.choice([.3, 1, 2.5]); d = rng.normal(size=3)*q*.7+out*q*rng.random()*1.5; dr = rng.normal(size=3)*q*.026
        if plane: d[0] = 0; dr[1:] = 0
        t1, r1 = t+d, r+dr
        if np.linalg.norm(r1) < 1 and cut(t1, r1, lim) <= lim and cut(t+d/2, r+dr/2, lim) <= lim:
            S.append((float(t1@out), t1, r1))
            if t1@out > goal: return True, i
    return False, max(q[0] for q in S)
def check(names):
    """moves every new part along its way and measures how much it cuts into the parts that are already there.
    Where the drawn way is blocked it looks for another one, with a few turns, like a hand would do"""
    import manifold3d as mf; import band
    z = np.load(OUT/'fea/pieces.npz'); P = {k[:-2]: (z[k], z[k[:-2]+'|f']) for k in z.files if k.endswith('|v')}; solid = lambda n, R, o: mf.Manifold(mf.Mesh(np.asarray(P[n][0]@R.T+o, np.float32), np.asarray(P[n][1], np.uint32)))
    for s in 'RL':
        R, o = frame('out', s); V, F = P.pop('screws_'+s); Q = mf.Manifold(mf.Mesh(np.asarray(V, np.float32), np.asarray(F, np.uint32))).decompose(); g = [group((q.to_mesh().vert_properties[:, :3]@R.T+o).mean(0)[None], 'screws_')[0] for q in Q]
        for k in set(g): m = mf.Manifold.batch_boolean([q for q, h in zip(Q, g) if h == k], mf.OpType.Add).to_mesh(); P[f'screws_{k}_{s}'] = m.vert_properties[:, :3], m.tri_verts
    bad = 0; soft = ('slot_seal', 'pad', 'mesh', 'slide_ring', 'foam'); move = lambda q: np.c_[np.eye(3), np.array(q, float)]; box = lambda b: np.array(b.bounding_box())
    for name in names:
        p = PICS[name]; R, o = frame(p['frame'], p['side']); rest = {n: solid(n, R, o) for n in p['done'] if n in P and not n.startswith(soft)}; groups = p.get('together', [])
        for n, off in p['new'].items():
            if n not in P or n.startswith(soft) or np.linalg.norm(off) < 1 or 'turn' in p: continue
            whole = solid(n, R, o); jobs = [(n, whole, p.get('ways', {}).get(n, p.get('way', [off])))]
            if n.startswith(('button_', 'switch_', 'aux_')):                                                              # their nuts come from the other side of the wall
                d = dict(button_1=270-BTN_DEG, button_3=270+BTN_DEG, button_4=270+BTN_DEG, aux_R=317).get(n[:8] if n[0] == 'b' else n, 270); u = np.array(wall(d, 1)); f = AUX_AT if n[0] == 'a' else BTN_AT[d]; c = np.array([-1, 1, -1])*[*f.origin]
                hole = (AUX_HOLE if n[0] == "a" else BTN_HOLE)/2-.02; ax = np.cross(u, [0, 0, 1.]); core = mf.Manifold.cylinder(200, hole, hole, 96, True).transform(np.c_[ax, [0, 0, 1.], u, c]); half = mf.Manifold.cube((60, 60, 60), True).transform(np.c_[ax, [0, 0, 1.], u, c+u*(30-.05)])
                body = (whole ^ core)+((whole ^ half) if n[0] != 'a' else (whole-half)); jobs = [(n, body, [off]), (n+' nut', whole-body, [tuple(-15*np.array(off)/np.linalg.norm(off))])]
            for title, body, way in jobs:
                if n.startswith('shoulder_') or name == 'fits' and n == 'arm_R':                                          # both follow a round arc around the same middle
                    c = band.REST.centre; c = R@np.array([c[0]*(1 if n[-1] == 'R' else -1), 0, c[1]])+o; poses = []
                    for a in np.linspace(30, 0, 25): t = math.radians(a)*(1 if n[-1] == 'R' else -1); Y = np.array([[math.cos(t), 0, math.sin(t)], [0, 1, 0], [-math.sin(t), 0, math.cos(t)]]); poses.append(np.c_[Y, c-Y@c])
                else: w = [np.array(q, float) for q in way]+[np.zeros(3)]; poses = [move(a+(b-a)*t) for a, b in zip(w, w[1:]) for t in np.linspace(0, 1, 16)]
                worst = {}; now = {d: (body ^ s).volume() for d, s in rest.items()}
                for T in poses:
                    m = body.transform(T); b = box(m)
                    for d, s in rest.items():
                        e = box(s)
                        if (b[:3] < e[3:]).all() and (e[:3] < b[3:]).all():
                            v = (m ^ s).volume()
                            if v > worst.get(d, (1.0,))[0]: worst[d] = (v, T[:, 3].round(1).tolist())
                hit = {d: (round(v, 1), q) for d, (v, q) in worst.items() if v > now[d]+1}; res = 'free'
                if hit:
                    G = next((g for g in groups if n in g), [n]); A = [body] if len(jobs) > 1 or G == [n] else [solid(q, R, o) for q in G]; out = p.get('out', {}).get(n, off); ok, k = wiggle(A, list(rest.values()), out, p.get('goal', 30.), n.startswith('arm_')); res = f'free, with a few turns ({k} tries). Straight way: {hit}' if ok else f'BLOCKED after {k:.0f} mm. Straight way: {hit}'; bad += not ok
                print(f'{name:14s} {title:18s}', res, flush=True)
    print('all parts reach their place' if not bad else f'{bad} parts are blocked')
if __name__ == '__main__':
    names = [a for a in sys.argv[1:] if not a.startswith('--')] or list(PICS)
    if '--check' in sys.argv: check(names)
    else: main(names, '--draft' in sys.argv)
