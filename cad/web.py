"""3D model for the website: docs/models/headphones.glb and parts.json (what each piece is, and where it goes when the view is taken apart).   python cad/web.py"""
import struct, json, numpy as np; from parts import *; import soft
from scene import matrix
from PIL import Image
DOCS = HERE.parent/'docs'
# id: (name, printed / bought / cut, what it does)
INFO = dict(
 cushion=('Ear cushion', 'bought', 'A common oval replacement cushion with magnets. It pulls off and clicks back on.'),
 holders=('Magnets', 'bought', 'Round, 5 x 2 mm, on the side of the cushion. A drop of glue holds each one in its hole. The cushion snaps onto them.'),
 baffle=('Baffle', 'printed', 'The heart of the cup. The cushion plugs into one side, the speaker screws to the other.'),
 driver=('Speaker, 50 mm', 'bought', 'The speaker. It plays straight into the cushion.'),
 clamp=('Clamp ring', 'printed', 'Presses the speaker onto its foam all around. Four screws hold it.'),
 driver_screws=('Speaker screws', 'bought', 'Four M3 screws for the clamp ring.'),
 oring=('Rubber rings', 'bought', 'Two small O-rings under the hinge screws. They work like springs, so the cup tilts smoothly and stays where you put it.'),
 spacers=('Spacers', 'bought', 'Two short M3 spacers with a thread at both ends. They hold the outer half of the hinge down, and the two hinge screws go into them.'),
 shell=('Shell', 'printed', 'The outside of the cup. It also closes the air space behind the speaker.'),
 face=('Outer plate', 'printed', 'Closes the cup. The board or the battery is screwed to its inside, so no screw shows.'),
 screws=('Screws', 'bought', 'All M3. The heads hide under the cushion and inside the cup.'),
 socket=('Ball socket', 'printed', 'Two halves hold the ball of the arm, like a phone holder in a car. The tighter the two screws, the firmer the cup stays where you tilt it. The arm stops against them at both ends of its swing.'),
 pad=('Soft pad', 'printed', 'Thin TPU between ball and socket. It makes the tilt smooth.'),
 inserts=('Threaded inserts', 'bought', 'Small brass threads, melted into the plastic. Screws can go in and out many times.'),
 arm=('Arm', 'printed', 'One piece of PET-CF. The ball at its lower end sits in the cup, the rest slides in the headband. The cable runs through its middle.'),
 slide_ring=('Soft ring', 'printed', 'TPU. It lets the arm slide without rattling.'),
 set_screw=('Stop screw', 'bought', 'M3. Its tip runs in the groove of the arm, so the arm cannot fall out.'),
 slot_seal=('Foam seal', 'cut', 'Soft foam that keeps the cup airtight around the moving arm.'),
 bluetooth=('Bluetooth board', 'bought', 'XY-LA02 with a QCC5125 chip. It receives the music and turns it into an analog signal.'),
 audio_board=('Amplifier board', 'made', 'The MAX97220 amplifier on a small board with holes, with six resistors and a capacitor. It slides into two rails.'),
 aux=('AUX socket', 'bought', '3.5 mm, to listen with a cable.'),
 button=('Button', 'bought', 'Play and pause, volume, next and previous.'),
 button_l=('Battery button', 'bought', 'The same button as on the right cup. Press it to see how full the battery is.'),
 switch=('Power switch', 'bought', 'Its ring lights up when the headphones are on.'),
 charger=('USB-C charger', 'bought', 'Charges the battery and makes the 5 volts for the boards.'),
 usb_tray=('Charger holder', 'printed', 'The charger slides in between two rails up to a stop. One screw holds the tray in the cup.'),
 gauge=('Battery lights', 'bought', 'They come on while you press the battery button. Four bars mean full, one bar means charge soon.'),
 light=('Light window', 'printed', 'Clear PETG. Its four bars carry the light through the shell.'),
 plug=('Plugs', 'bought', 'Battery, speakers and the cable of the headband unplug, so each cup comes apart without a soldering iron.'),
 tie=('Cable ties', 'bought', 'They hold the cable of the headband at a screw post, so a pull never reaches the plug.'),
 shrink=('Heat-shrink tube', 'bought', 'Covers the joint where the three buttons share one wire.'),
 cradle=('Battery holder', 'printed', 'Keeps the battery away from the speaker and all screw tips.'),
 battery=('Battery', 'bought', '2000 mAh lithium cell with a protection board.'),
 shoulder=('Shoulder', 'printed', 'Joins the arm to the headband. Left and right are the same part.'),
 cover=('Lid', 'printed', 'Closes the space where the wires part. Its two ears sit in the notches of the steel strips and lock them. One screw holds it.'),
 lid_screw=('Lid screw', 'bought', 'M3. The only screw of the headband.'),
 steel=('Spring steel', 'bought', 'Two strips, 8 x 0.8 mm. You bend them once with a printed tool, and they keep that curve. They press the cups to your head.'),
 mesh=('Head mesh', 'printed', 'Soft TPU, one piece. A strip of spring steel and two wires run inside each edge. It is the part that rests on your head.'),
 cable_band=('Wires', 'made', 'Thin silicone wire. In the headband, red and black bring 5 volts to the right cup, white and blue bring the sound to the left speaker.'),
 cable_R_band=('Cable to the other cup', 'made', 'Four thin wires in a braided sleeve. The loop at the top gives it room when you pull the headband longer.'),
 cable_L_band=('Cable to the other cup', 'made', 'Four thin wires in a braided sleeve. The loop at the top gives it room when you pull the headband longer.'),
 cable_R_amplifier=('From the headband to the amplifier', 'made', '5 volts and ground come in, the sound for the left ear goes out.'),
 cable_R_power=('Power for the Bluetooth board', 'made', '5 volts and ground, from the amplifier board.'),
 cable_R_driver=('Right speaker', 'made', 'From the amplifier to the speaker, with a small plug, so the cup can be opened.'),
 cable_R_sound_out=('Sound to the amplifier', 'bought', 'From the Bluetooth board to the resistors. This cable comes with the board.'),
 cable_R_sound_in=('AUX cable', 'bought', 'From the AUX socket to the Bluetooth board. It is already on the socket.'),
 cable_R_buttons=('Button wires', 'made', 'One wire from each button, and one that all three share.'),
 cable_L_driver=('Left speaker', 'made', 'The sound comes from the amplifier in the right cup.'),
 cable_L_on=('Switched 5 volts', 'made', 'From the power switch to the right cup.'),
 cable_L_ground=('Ground', 'made', 'From the charger to the right cup.'),
 cable_L_5v=('5 volts to the switch', 'made', 'From the charger to the power switch.'),
 cable_L_light=('Light of the switch', 'made', 'The ring lights up as long as the headphones are on.'),
 cable_L_battery=('Battery cable', 'bought', 'It has a plug, so you can change the battery.'),
 cable_L_test=('Battery button and lights', 'made', 'The lights get current only while you press the button.'))
OF = dict(cover_right='cover', cover_left='cover', socket_nose='socket', foam='cushion', frame='cushion', magnets='cushion', basket='cushion', shell_right='shell', shell_left='shell', face_right='face', face_left='face', screws_right='screws', screws_left='screws', tray_screw='screws', inserts_right='inserts', inserts_left='inserts', plug4='plug', plug2='plug', plugm='plug', xh_plug='plug', ziptie='tie')
HARNESS = 118                                                               # taken apart, the cables of a cup stay together as one layer between shell and board
s74 = lambda deg, d, z=84: (d*math.cos(math.radians(deg)), d*math.sin(math.radians(deg)), z)
def way(p, name, c, k):
    "where a piece goes: in the cup (front, up, outward), for the band in the world"
    if c is None:
        q = 1 if name.endswith(('_R', '_front')) else -1; return {'shoulder': (0, 0, 0), 'cover': (-14*q, 0, -20), 'lid_screw': (-23*q, 0, -33), 'set_screw': (-17*q, 0, -3), 'steel': (0, 0, 40), 'mesh': (0, 0, 72), 'cable_band': (0, 0, 16)}[OF.get(p, p)]
    if p in ('screws_right', 'screws_left'): return [(0, 0, -40), (0, 15, -16), (0, 0, 134)][k]
    if p in ('inserts_right', 'inserts_left'): return [(0, 0, 70), (0, 0, -8)][k]
    if p in ('socket', 'socket_nose', 'pad'): return (0, 15, dict(socket_in=0, pad_in=8, pad_out=34, socket_out=42)[name[:-2]])
    if p.startswith('cable_') or OF.get(p) in ('plug', 'tie') or p in ('shrink', 'audio_board'): return (0, 0, HARNESS)
    return {'cushion': (0, 0, -106), 'holders': (0, 0, -62), 'baffle': (0, 0, -20), 'driver': (0, 0, 17), 'clamp': (0, 0, 30), 'driver_screws': (0, 0, 46), 'oring': (0, 15, -8), 'spacers': (0, 15, 24), 'shell': (0, 0, 84), 'face': (0, 0, 188 if c == 'R' else 204), 'arm': (0, 15, 21), 'slide_ring': (0, 24, 21), 'slot_seal': (0, 16, 84), 'light': s74(218, 40),
            'bluetooth': (0, 0, 152), 'cradle': (0, 0, 142), 'battery': (0, 0, 172), 'aux': s74(317, 30), 'switch': s74(270, 34), 'usb_tray': s74(244, 0, 46), 'tray_screw': s74(244, 0, 30), 'charger': s74(244, 24, 46), 'gauge': s74(218, 26), 'button': s74({'1': 249, '2': 270, '3': 291, '4': 291}.get(name.split('_')[1], 270), 34)}[p if p == 'tray_screw' else OF.get(p, p)]
def quant(V, N, uv, F):
    c = (V.max(0)+V.min(0))/2; h = float(np.abs(V-c).max())/32767; key = np.c_[np.round((V-c)/h).astype('i4'), np.round(N*127).astype('i4'), np.round(uv*512).astype('i4') if len(uv) else np.zeros((len(V), 0), 'i4')]; u, inv = np.unique(key, axis=0, return_inverse=True); F = inv.reshape(-1)[F]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0])]
    return c, h, u, F
def main():
    P = build(True); B = bytearray(); views, acc, meshes, nodes, mats, memo, pieces = [], [], [], [], [], {}, []
    def view(b, stride=None, target=34962):
        while len(B) % 4: B.append(0)
        v = dict(buffer=0, byteOffset=len(B), byteLength=len(b), target=target); v.update({'byteStride': stride} if stride else {}); B.extend(b); views.append(v); return len(views)-1
    def access(v, n, kind, comp, **k): acc.append(dict(bufferView=v, componentType=comp, count=n, type=kind, **k)); return len(acc)-1
    def mesh(key, V, F, N, uv, mat):
        if key in memo: return memo[key]
        F = np.array(F); g = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); back = (g*N[F].sum(1)).sum(1) < 0; F[back] = F[back][:, ::-1]                # every triangle faces the way its normals point
        c, h, u, F = quant(V, N, uv, F); n = len(u); p = np.zeros((n, 4), 'i2'); p[:, :3] = u[:, :3]; m = np.zeros((n, 4), 'i1'); m[:, :3] = np.clip(u[:, 3:6], -127, 127)
        at = dict(POSITION=access(view(p.tobytes(), 8), n, 'VEC3', 5122, min=p[:, :3].min(0).tolist(), max=p[:, :3].max(0).tolist()), NORMAL=access(view(m.tobytes(), 4), n, 'VEC3', 5120, normalized=True))
        if len(uv): at['TEXCOORD_0'] = access(view((u[:, 6:]/512).astype('f4').tobytes(), 8), n, 'VEC2', 5126)
        if mat not in mats: mats.append(mat)
        wide = n > 65535; i = access(view(F.astype('u4' if wide else 'u2').tobytes(), None, 34963), F.size, 'SCALAR', 5125 if wide else 5123); meshes.append(dict(primitives=[dict(attributes=at, indices=i, material=mats.index(mat))])); memo[key] = (len(meshes)-1, c, h, len(F)); return memo[key]
    tri = 0; roots = []
    def add(name, part, loc, c, k, items):
        nonlocal tri
        M = np.vstack([matrix(loc), [0, 0, 0, 1]]); kids = []
        for key, V, F, N, uv, mat in items: i, o, h, t = mesh(key, V, F, N, uv, mat); tri += t; nodes.append(dict(mesh=i, translation=o.tolist(), scale=[h]*3)); kids.append(len(nodes)-1)
        nodes.append(dict(name=name, children=kids, matrix=M.T.reshape(-1).round(6).tolist())); roots.append(len(nodes)-1); d = way(part, name, c, k); d = np.array(d, float)
        w = d if c is None else (CUP[c]*Pos(*d)).position-CUP[c].position; out = np.array([0, 0, 0.]) if c is None else np.array([1. if c == 'R' else -1, 0, 0]); w = np.array(list(w), float)
        whole = w+[0, 0, 40] if c is None else (w*0+out*-24 if OF.get(part) == 'cushion' else w+out*78); pieces.append(dict(n=name, p='button_l' if name == 'button_4_L' else OF.get(part, part), c=c or 'B', v=w.round(1).tolist(), w=whole.round(1).tolist()))
    none = np.zeros((0, 2)); soft_ = dict(foam=lambda: soft.cushion(150, 44)); cache = {}
    big = dict(shell_right=(.07, .3), shell_left=(.07, .3), baffle=(.08, .3), shoulder=(.07, .28), face_right=(.08, .3), face_left=(.08, .3), cover_right=(.06, .3), cover_left=(.06, .3), arm=(.05, .3), steel=(.04, .2), mesh=(.08, .35))
    def tess(p, m, s, tag=''):
        if (p, m, tag) not in cache: cache[p, m, tag] = soft.tess(s, *big.get(p, (.09, .5)))
        return cache[p, m, tag]
    for name, p, loc, c in layout():
        if p in ('screws_right', 'screws_left'):
            S = P[p]['steel'].solids()
            for k, sel in enumerate((S[:6], S[6:10], S[10:])): add(f'{name}_{k}', p, loc, c, k, [((p, k), *tess(p, 'steel', Compound(children=sel), k), none, 'steel')])
            continue
        if p in ('inserts_right', 'inserts_left'):
            m = next(iter(P[p])); S = P[p][m].solids(); parts = (S[:8]+S[12:], S[8:12])
            for k, sel in enumerate(parts): add(f'{name}_{k}', p, loc, c, k, [((p, k), *tess(p, m, Compound(children=sel), k), none, m)])
            continue
        items = []
        for m, s in P[p].items():
            if m == 'knit':
                if p not in cache: cache[p] = soft_[p]()
                V, F, N, uv, size = cache[p]; items.append(((p, m), V, F, N, uv*[size[0]/10, size[1]/10], m))
            else: items.append(((p, m), *tess(p, m, s), none, m))
        add(name, p, loc, c, 0, items)
    g = dict(asset=dict(version='2.0', generator='cad/web.py'), extensionsUsed=['KHR_mesh_quantization'], extensionsRequired=['KHR_mesh_quantization'], scene=0, scenes=[dict(nodes=roots)], nodes=nodes, meshes=meshes, materials=[dict(name=m) for m in mats], accessors=acc, bufferViews=views)
    while len(B) % 4: B.append(0)
    g['buffers'] = [dict(byteLength=len(B))]; j = json.dumps(g, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4); (DOCS/'models').mkdir(exist_ok=True)
    (DOCS/'models/headphones.glb').write_bytes(struct.pack('<4sII', b'glTF', 2, 28+len(j)+len(B))+struct.pack('<I4s', len(j), b'JSON')+j+struct.pack('<I4s', len(B), b'BIN\0')+bytes(B))
    from report import looks
    Q = looks(); look = {m: dict(color=Q[m][0], metal=Q[m][1], rough=Q[m][2], glow=Q[m][4].get('glow', 0)) if m in Q else dict(color='#6a6e75', metal=0, rough=.85, glow=0) for m in mats}
    (DOCS/'models/parts.json').write_text(json.dumps(dict(info={k: dict(name=v[0], how=v[1], text=v[2]) for k, v in INFO.items()}, look=look, pieces=pieces), separators=(',', ':')))
    for t in ('c', 'n'): Image.open(HERE/f'out/tex/knit_{t}.png').convert('RGB').resize((256, 256), Image.LANCZOS).save(DOCS/f'models/knit_{t}.webp', quality=82, method=6)
    print(len(pieces), 'pieces', tri, 'triangles', round((DOCS/'models/headphones.glb').stat().st_size/1e6, 2), 'MB')
if __name__ == '__main__': main(); sys.path.append(str(DOCS.parent/'render')); from shoot import stamp; stamp(DOCS/'models/headphones.glb')
