"""Models of the parts you buy, drawn from shop drawings and measured photos."""
from shapes import *
def zrot(s, d): return Rot(0, 0, d) * s
def cushion_foam():
    "smooth solid version of the foam ring (the renders use the knitted mesh from soft.py)"
    out = [(-2.2, 34, 44), (-3.1, 37.6, 47.6), (-6.6, 39.6, 49.6), (-11.6, 40, 50), (-17.6, 38.5, 48.6), (-22.3, 34.3, 44.5), (-23.7, 30.5, 40.9)]
    inn = [(-2.2, 24.5, 34.6), (-4.4, 20.2, 30.6), (-9.5, *CU_IN), (-15.8, 19.6, 30.3), (-21.2, 23.6, 34.2), (-23.7, 27.6, 38.0)]
    return loft_z([(z, a, b, CU_N) for z, a, b in out]) - loft_z([(z, a, b, CU_N) for z, a, b in inn])
def cushion_frame():
    "plastic flange and basket"
    p = slab(*CU_FLANGE, Z_LIP, -.6) - slab(BK_TOP[0]-.9, BK_TOP[1]-.9, Z_LIP-1, 0)
    w = loft_z([(-.6, BK_TOP[0]+.2, BK_TOP[1]+.2, N), (0, *BK_TOP, N), (BK_D, *BK_END, 2.8)]) - loft_z([(-.7, BK_TOP[0]-1, BK_TOP[1]-1, N), (BK_D+.01, BK_END[0]-1.5, BK_END[1]-1.5, 2.8)])
    for sx in (1, -1):
        for y in (-12.7, 12.7):
            win = extrude(SlotOverall(21.5, 6.2), 30, both=True); p2 = Pos(sx*24, y, 5.4) * Rot(0, 90, 0) * Rot(0, 0, 90) * win
            w -= p2 & box(sx*12 if sx > 0 else -40, 40 if sx > 0 else -12, -40, 40, 0, 11)
            w += box(min(sx*20.6, sx*23.6), max(sx*20.6, sx*23.6), y-.6, y+.6, 1.8, 9.0) & loft_z([(0, *BK_TOP, N), (BK_D, *BK_END, 2.8)])
    return p + w
def cushion_magnet(): return slab(*BAND_OUT, -.6, 0) - slab(*BAND_IN, -1, 1)
def basket_mesh():
    "mesh in the floor and behind the side windows"
    r = lambda o: loft_z([(1.2, BK_TOP[0]-.9-o, BK_TOP[1]-.9-o, N), (9.6, BK_END[0]-.85-o, BK_END[1]-.85-o, 2.8)]); return slab(BK_END[0]-1.6, BK_END[1]-1.6, BK_D-.5, BK_D-.1, 2.8) + (r(.8)-r(1.1))
def driver():
    y = DR_Y; fr = Pos(0, y, 0) * (cyl(0, 0, Z_SEAT, Z_SEAT+DR_FRAME, DR_D) - cyl(0, 0, Z_SEAT-1, Z_SEAT+1.2, DR_MESH_D-1) - cyl(0, 0, Z_SEAT+DR_FRAME-.8, 99, 43.6))
    fr = fr - Pos(0, y, 0) * (cyl(0, 0, Z_SEAT+2.2, Z_SEAT+2.9, 60) - cyl(0, 0, Z_SEAT, Z_SEAT+9, DR_D-.7))
    me = Pos(0, y, 0) * (cyl(0, 0, Z_MESH+.9, Z_SEAT, DR_MESH_D) + Pos(0, 0, Z_MESH+.9) * (cyl(0, 0, -.9, 0, DR_MESH_D-5)))
    zb = Z_SEAT+DR_FRAME; ring = Pos(0, y, 0) * (cyl(0, 0, zb-.8, zb-.05, 43.4) - cyl(0, 0, 0, 99, DR_MAG_D+.6))
    for a in (25, 205): ring -= Pos(0, y, 0) * Rot(0, 0, a) * Pos(18.6, 0, zb-1) * extrude(SlotOverall(7, 2.6), 3)
    mag = Pos(0, y, 0) * (cyl(0, 0, zb-.8, Z_MAG, DR_MAG_D)); mag = chamfer(mag.faces().sort_by(Axis.Z)[-1].edges(), .5)
    tb = Pos(0, y, 0) * Rot(0, 0, 115) * Pos(18.8, 0, zb+.35) * Box(4.4, 9, .8)
    pads = [Pos(0, y, 0) * Rot(0, 0, 115) * Pos(18.8, s*2.4, zb+.8) * Cylinder(1.1, .25) for s in (1, -1)]
    return dict(gold=fr, black=me, white=ring, zinc=mag, pcbgreen=tb, steel=Compound(children=pads))
def usbc(w=9.0, d=7.4, h=3.2):
    "plug side at y = 0, body towards +y, standing on z = 0"
    o = extrude(Plane.XZ.offset(0) * Pos(0, h/2) * RectangleRounded(w, h, h/2-.05), -d); i = extrude(Plane.XZ * Pos(0, h/2) * RectangleRounded(w-.7, h-.7, h/2-.4), -(d-1.5))
    return o-i, box(-3.3, 3.3, .8, d-1, h/2-.35, h/2+.35)
def xy_la02():
    "board frame: centre of the board, jack end at +y, component side up, z = 0 under the board"
    D = {k: [] for k in ('pcb', 'pcbblue', 'steel', 'brushed', 'black', 'red', 'blue', 'white', 'cream', 'green', 'gold')}; t = BT_T; add = lambda m, *s: D[m].extend(s)
    b = extrude(RectangleRounded(BT_W, BT_H, .8), t); holes = [(x, y) for x in (17.8, -17.8) for y in (19.45, -32.75)]
    b -= [cyl(x, y, -1, 3, 3.2) for x, y in holes]; hy = [12.35-2.54*i for i in range(12)]; b -= [cyl(-19.65, y, -1, 3, 1.0) for y in hy]; add('pcb', b)
    add('gold', *[cyl(x, y, t, t+.05, 6.2)-cyl(x, y, 0, 3, 3.2) for x, y in holes], *[cyl(-19.65, y, t, t+.05, 1.8)-cyl(-19.65, y, 0, 3, 1.0) for y in hy])
    s, tg = usbc(); q = Pos(9.45, -BT_H/2-.5, t); add('brushed', q*s); add('black', q*tg)
    add('pcbblue', box(-16.25, -2.05, -27.25, -8.35, t, t+.8)); add('black', box(-14.6, -8.6, -16.2, -10.2, t+.8, t+1.7), box(-13.6, -8.8, -24.6, -18.8, t+.8, t+1.9)); add('brushed', box(-6.6, -3.6, -21.6, -17.4, t+.8, t+1.7))
    for x, y in ((12.25, -20.15), (12.25, -12.85), (6.25, .55), (-15.05, .85)):
        c = cyl(x, y, t+1.3, t+7.7, 6.3); c = fillet(c.faces().sort_by(Axis.Z)[-1].edges(), .5); add('steel', c); add('black', box(x-3.2, x+3.2, y-3.2, y+3.2, t, t+1.2)); add('red', Pos(x, y, t+7.72) * extrude(make_face(Polyline((-2.55, -.6), (2.55, -.6)) + ThreePointArc((2.55, -.6), (0, 2.62), (-2.55, -.6))), .05))
    cap = lambda x0, x1, y0, y1, h=7.4: fillet(box(x0, x1, y0, y1, t+.2, t+h).edges().filter_by(Axis.Z), .25)
    add('red', *[cap(-1.05, 6.65, -18.6+3.12*i, -15.6+3.12*i) for i in range(3)], *[cap(.85, 8.35, -9.1+3.1*i, -6.1+3.1*i) for i in range(2)], cap(-.6, 2.0, -2.8, 4.9), cap(-11.4, -8.5, -4.5, 4.2))
    add('black', box(-6.7, -2.3, -4.1, 2.4, t+.1, t+1.2)); add('steel', *[box(sx*3.2-4.5-.5, sx*3.2-4.5+.5, -4+.65*i, -3.78+.65*i, t, t+.5) for sx in (1, -1) for i in range(10)])
    for x, y in ((17.05, -5.75), (15.75, 13.85)):
        c = cyl(x, y, t+.4, t+11.4, 6.3); add('blue', c); add('steel', cyl(x, y, t+11.4, t+11.46, 5))
    add('black', box(14.2, 20.8, .2, 6.4, t+.1, t+2.4)); add('steel', box(14.6, 20.4, 6.4, 7.6, t, t+.6), box(15.0, 15.9, -2.0, .2, t, t+.5), box(19.1, 20, -2.0, .2, t, t+.5))
    add('cream', fillet(box(-10.65, -.65, 7.75, 14.25, t+.3, t+5.6).edges().filter_by(Axis.Z), .4)); add('green', *[Pos(x, 12.3, t+3.2) * Sphere(1.25) for x in (-12.65, -15.35)], *[cyl(x, 12.3, t, t+3.2, 2.2) for x in (-12.65, -15.35)])
    for x0, n in ((6.0, 2), (-4.6, 3), (-15.0, 3)):
        w = 2.54*(n-1)+4.9; add('white', box(x0, x0+w, 16.7, 22.45, t, t+7)-box(x0+.8, x0+w-.8, 17.5, 21.6, t+1.2, t+9)-box(x0+1.6, x0+w-1.6, 16, 18, t+2.4, t+9)); add('steel', *[box(x0+2.45+2.54*i-.32, x0+2.45+2.54*i+.32, 19.2, 19.84, t, t+5.6) for i in range(n)])
    add('black', box(9.5, 18.5, 35.0, 38.9, t, t+11)-rod((14, 39, t+6.4), (0, -1, 0), 9, 6.2), rod((14, 35, t+5.4), (0, -1, 0), 10.2, 8.4), box(10, 18, 24.8, 35, t, t+4.6)); add('steel', rod((14, 38, t+6.4), (0, -1, 0), 8, 2))
    for x in (-14.4, -.5):
        add('black', box(x-3.1, x+3.1, 24.2, 36.15, t, t+5), rod((x, 36.1, t+2.6), (0, 1, 0), 2.6, 5)-rod((x, 34, t+2.6), (0, 1, 0), 9, 3.6)); add('brushed', box(x-3.2, x+3.2, 32.2, 34.6, t, t+5.1)-box(x-3.05, x+3.05, 32, 35, t, t+5))
    add('black', box(-21.2, -18.2, -22.4, -18.9, t, t+1.3)); add('steel', cyl(-19.7, -20.6, t+1.3, t+2, 1.7)); add('gold', cyl(-18.5, -26.9, t+.4, t+1.3, 2)); add('white', box(-19.9, -17.1, -28.3, -25.5, t, t+.4))
    ant = [box(-13.6+2.6*i, -13.1+2.6*i, -35.4, -31.6, t, t+.05) for i in range(6)]+[box(-13.6+2.6*i, -10.5+2.6*i, *((-35.4, -34.9) if i % 2 else (-32.1, -31.6)), t, t+.05) for i in range(5)]; add('gold', *ant)
    return {k: Compound(children=[s for q in v for s in q.solids()]) for k, v in D.items() if v}
def audio_board():
    "perfboard with the amplifier, six resistors and a capacitor. Frame: centre, x along the board, z = 0 under it. All wires of the headband and the speakers are soldered at the end -x, the sound comes in at +x"
    w, h, t = AB; grid = [(-w/2+1.29+2.54*i, -h/2+1.29+2.54*j) for i in range(14) for j in range(9)]; b = extrude(RectangleRounded(w, h, .6), t); b -= [cyl(x, y, -1, 9, 1.0) for x, y in grid]
    D = {k: list(Compound(children=v.solids()).solids()) for k, v in amp().items()}; at_ = Pos(-3.95, 0, t+1.2) * Rot(0, 0, -90); out = {k: [at_*s for s in v] for k, v in D.items()}; pins = [cyl(*(lambda p: (p.X, p.Y))((at_*Pos(x, y, 0)).position), t-.9-t, t+3.0, .6) for x, y in AMP_PADS]
    res, band = [], {'brown': [], 'blackband': [], 'red': []}
    for k in range(6):
        y = 10.16-2.54*(k+(2 if k >= 0 else 0)); q = Pos(0, y, t+1.25); x0, x1 = 6.35, 13.97; body = q*(rod((x0+.95, 0, 0), (1, 0, 0), 5.72, 1.9)+rod((x0+.95, 0, 0), (1, 0, 0), 1.3, 2.35)+rod((x1-2.25, 0, 0), (1, 0, 0), 1.3, 2.35)); res.append(body)
        for x in (x0, x1): pins.append(cyl(x, y, -.9, t+1.25, .55)+rod((min(x, x0+1), y, t+1.25), (1, 0, 0), 1.2, .55) if x == x0 else cyl(x, y, -.9, t+1.25, .55)+rod((x-1.2, y, t+1.25), (1, 0, 0), 1.2, .55))
    cap = rod((3.0, 8.6, t+2.75), (1, 0, 0), 11.0, 5.0); cap = fillet(cap.faces().sort_by(Axis.X)[0].edges(), .5)
    out['pcbgreen'] = [b]; out['steel'] = pins; out['cream2'] = res; out['blue'] = [cap]
    return {k: Compound(children=[s for q in v for s in q.solids()]) for k, v in out.items()}
AMP_PADS = [(-9.9, 6.3-2.54*i) for i in range(3)]+[(9.9, y) for y in (6.3, 3.76, -3.86, -6.4)]+[(-2.54+2.54*i, -7.75) for i in range(3)]            # CTRL, L+, L-, R+, R-, GND, VCC, L, G, R
def plug(size, n, pitch, two=True):
    "a plug and its socket on two cables, pushed together. Frame: middle, cables along x, width along y"
    w, d, l = size; a = l*.46; f = lambda s: fillet(s.edges().filter_by(Axis.X), .4)
    front = f(box(-l/2, -l/2+a, -w/2+.35, w/2-.35, -d/2+.25, d/2-.25)); back = f(box(-l/2+a, l/2, -w/2, w/2, -d/2, d/2)); back -= [box(-l/2+a-1, -l/2+a+2.2, y-.45*pitch, y+.45*pitch, d/2-.5, d/2+1) for y in [pitch*(i-(n-1)/2) for i in range(n)]]
    for i in range(n): y = pitch*(i-(n-1)/2); front -= rod((-l/2-1, y, 0), (1, 0, 0), 3, 1.35); back -= rod((l/2-2, y, 0), (1, 0, 0), 3, 1.35)
    return dict(white=front, natural=back)
def cable_tie():
    "small cable tie, 2.5 mm wide, closed around the cable of the headband. Frame: cable along x"
    r = CABLE/2-.3; p = rod((-1.25, 0, 0), (1, 0, 0), 2.5, 2*r+2.0) - rod((-3, 0, 0), (1, 0, 0), 6, 2*r); return p + (box(-1.75, 1.75, -1.7, 1.7, r+.3, r+3.2) - box(-.9, .9, -3, 3, r+1.4, r+2.2))
def shrink():
    "heat-shrink tube over the joint of the three common wires. Frame: middle, wires along x"
    p = rod((-4.5, 0, 0), (1, 0, 0), 9, 3.1); return fillet(p.edges(), .5)
def xh_plug(n=3):
    "XH plug sitting in a socket of the Bluetooth board. Frame: middle of the socket, z = 0 on the board"
    w = 2.54*(n-1)+4.9; p = box(-w/2+.95, w/2-.95, -1.95, 1.95, 2.2, 7.2) + fillet(box(-w/2+.1, w/2-.1, -2.75, 2.75, 7.05, XH_UP).edges().filter_by(Axis.Z), .3)
    return dict(natural=p - [rod((2.54*(i-(n-1)/2), 0, XH_UP+1), (0, 0, -1), 3, 1.4) for i in range(n)] - [box(2.54*(i-(n-1)/2)-.45, 2.54*(i-(n-1)/2)+.45, -.45, .45, 1, 6.2) for i in range(n)])
XH_AT = {'A': (.48, 19.6), 'B': (-9.92, 19.6)}                              # middle of the two sound sockets on the Bluetooth board: A in the middle, B at the edge
def amp():
    "board frame: centre, z = 0 under the board"
    w, h, t = AMP; pads = AMP_PADS
    b = extrude(RectangleRounded(w, h, 1), t) - [cyl(x, y, -1, 9, 1.0) for x, y in pads]; r = [box(sx*7-1.2, sx*7+1.2, 6.2-1.75*i, 7.4-1.75*i, t, t+.6) for sx in (1, -1) for i in range(6)]+[box(-3.6+1.8*i, -2.5+1.8*i, 4.6, 6.8, t, t+.7) for i in range(4)]
    return dict(pcbred=b, black=box(-1.6, 1.6, -.6, 2.6, t, t+.8), cream=Compound(children=r), gold=Compound(children=[cyl(x, y, t, t+.05, 1.9)-cyl(x, y, 0, 9, 1.0) for x, y in pads]))
def charger():
    "USB-C at y = 0, board towards +y, z = 0 under the board"
    w, l, t = CHG; s, tg = usbc(); q = Pos(0, -.6, t)
    return dict(pcb=box(-w/2, w/2, 0, l, 0, t), brushed=q*s, black=Compound(children=[q*tg, box(-4.9, -.7, 9.4, 13.4, t, t+3), box(1, 4.4, 10, 13, t, t+1)]), gold=Compound(children=[cyl(x, l-1.2, t, t+.05, 1.7) for x in CHG_PADS]))
CHG_PADS = (-4.5, -1.5, 1.5, 4.5)                                             # assumed: 5 V -, 5 V +, battery +, battery -
def gauge():
    w, h, t = GAUGE; return dict(pcb=box(-w/2, w/2, -h/2, h/2, 0, t), ledg=Compound(children=[box(-3.35+1.9*i-.55, -3.35+1.9*i+.55, -.9, .9, t, t+.5) for i in range(4)]))
def battery():
    w, h, t = BAT[1], BAT[0], BAT[2]; b = box(-w/2, w/2, -h/2, h/2-4, 0, t); b = fillet(b.edges().filter_by(Axis.Y), 1.6)
    return dict(cell=b, accent=box(-w/2+1.2, w/2-1.2, h/2-4, h/2, 1.4, t-1.6))
def button():
    "12 mm push button, extra short, without light, wires on a small plug at the back. Seat of the head at z = 0, body towards +z, the wires leave towards +y"
    hd = cyl(0, 0, -1.5, 0, BTN_HEAD); hd = chamfer(hd.faces().sort_by(Axis.Z)[0].edges(), .55) - cyl(0, 0, -3, -.7, 9.5); cap = cyl(0, 0, -3, -.5, 8.9); cap = fillet(cap.faces().sort_by(Axis.Z)[0].edges(), .5)
    th = cyl(0, 0, 0, BTN_THREAD, 11.8)
    for i in range(7): th -= cyl(0, 0, 1.2+.95*i, 1.6+.95*i, 14)-cyl(0, 0, 0, 20, 11.1)
    nut = hexrod((0, 0, 2.62), (0, 0, 1), 2.4, BTN_NUT) - cyl(0, 0, 0, 20, 11.75); z = BTN_THREAD
    return dict(steel=Compound(children=[hd, cap]), brushed=Compound(children=[th, nut]), black=cyl(0, 0, z, z+1.4, 10.2), white=box(-3.6, 3.6, -2.6, 2.4, z+1.4, BTN_LEN)-box(-2.9, 2.9, 1.2, 3, z+2.0, BTN_LEN-.7))
def switch():
    "12 mm power switch with light, stays pressed. Seat of the head at z = 0, body towards +z"
    L = SW_LEN; led = True; hd = cyl(0, 0, -1.9, 0, SW_HEAD); hd = chamfer(hd.faces().sort_by(Axis.Z)[0].edges(), .6) - cyl(0, 0, -3, -1.1, 10.2)
    cap = cyl(0, 0, -2.3, -.9, 7.4); cap = fillet(cap.faces().sort_by(Axis.Z)[0].edges(), .35); th = cyl(0, 0, 0, 11.5, 11.8)
    for i in range(12): th -= cyl(0, 0, 1.6+.8*i, 1.95+.8*i, 14)-cyl(0, 0, 0, 20, 11.2)
    d = dict(steel=Compound(children=[hd, cap]), brushed=th+(hexrod((0, 0, 2.62), (0, 0, 1), 2.4, SW_NUT)-cyl(0, 0, 0, 20, 11.7)), black=cyl(0, 0, 11.5, L-4.6, 10.4), gold=Compound(children=[Rot(0, 0, 45+90*i)*(box(3.0, 3.5, -1, 1, L-4.6, L-2.9)+box(3.0, 6.2, -1, 1, L-3.4, L-2.9)-cyl(5.2, 0, 0, 40, 1.0)) for i in range(4)]))                # the four contacts, bent flat to the outside
    d['led'] = cyl(0, 0, -1.95, -1.0, 9.6)-cyl(0, 0, -3, 0, 7.6)
    return d
def aux():
    n = hexrod((0, 0, -1.8), (0, 0, 1), 1.8, 8)-cyl(0, 0, -5, 5, 5.9); th = cyl(0, 0, -2.4, 3.4, 5.9)-cyl(0, 0, -5, 12, 3.6)
    return dict(steel=Compound(children=[n, th]), black=cyl(0, 0, 3.4, AUX_LEN, 8.4)-cyl(0, 0, -5, 12, 3.6))
