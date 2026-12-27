"""The parts you print or cut. Cup frame, unless noted."""
from shapes import *
from bought import XH_AT as bought_xh
FA, FB, FN = dome_at(Z_FACE); FA, FB = FA-FACE_RIM, FB-FACE_RIM           # recess for the face plate
LEDGE = Z_FACE-FACE_T-1.4
HOLES = {'R': [(sx*17.8, y) for sx in (1, -1) for y in (19.45, -32.75)],       # M3 holes of the Bluetooth board
         'L': [(sx*23.4, y) for sx in (1, -1) for y in (13.0, -19.0)]}         # and of the battery cradle
def boss_at(deg): return se(33, 43, N, deg)
def seat_depth(deg, r, z=Z_BTN):
    "how deep a flat round seat must go so that it touches the wall all around"
    f = frame(deg, z); worst = 0
    for i in range(24):
        q = f.from_local_coords(Vector(r*math.cos(i*math.pi/12), r*math.sin(i*math.pi/12), 0)); a, b, n = dome_at(q.Z); lo, hi = -6., 12.
        for _ in range(30):
            m = (lo+hi)/2; w = q+f.z_dir*m; lo, hi = (lo, m) if abs(w.X/a)**n+abs(w.Y/b)**n <= 1 else (m, hi)
        worst = max(worst, hi)
    return worst+.1
def seat(deg, r): return frame(deg, Z_BTN, seat_depth(deg, r))
SEATS = {'R': [270-BTN_DEG, 270, 270+BTN_DEG], 'L': [270, 270+BTN_DEG]}; AUX_DEG, USB_DEG, GAUGE_DEG = 317, 244, 218
BTN_AT = {d: seat(d, 7.4) for d in SEATS['R']}; AUX_AT = frame(AUX_DEG, Z_BTN, seat_depth(AUX_DEG, 5.2)+2.9)
USB_AT, GAUGE_AT = frame(USB_DEG, Z_BTN, .7), frame(GAUGE_DEG, Z_BTN, 1.1)
AUDIO_AT = Plane(origin=(32.3, 8.5, 16.2), x_dir=(-math.sin(math.radians(5)), math.cos(math.radians(5)), 0), z_dir=(-math.cos(math.radians(5)), -math.sin(math.radians(5)), 0))   # amplifier board on edge along the front wall: x up, y to the open side, z to the driver
def tie_at(side_):
    "the cable of the headband goes through a hole in the rib of this screw post: x along the cable, coming from the hinge"
    (x, y), v = boss_at(TIE[side_]), side(TIE[side_], 6)[1]; k = 1 if side_ == 'R' else -1; return Plane(origin=(x-4.4*v[0], y-4.4*v[1], 10.4), x_dir=(k*v[1], -k*v[0], 0), z_dir=(0, 0, 1))
def shell(side_):
    o = dome(PLATE, Z_FACE); p = o - dome(PLATE-.01, LEDGE, WALL) - slab(FA, FB, Z_FACE-FACE_T, 60, FN) - slab(FA-1.6, FB-1.6, LEDGE-1, 60, FN)
    p += (dome(PLATE, 6.4, .9) - loft_z([(PLATE-.01, *dome_at(PLATE, 3.1)), (4.6, *dome_at(4.6, 3.1)), (6.41, *dome_at(6.4, WALL-.05))]))       # wide rim for the seal
    a, b, n = dome_at(LEDGE-5.4, WALL); p += dome(LEDGE-5.4, LEDGE+.1, .9) - loft_z([(LEDGE-5.41, a+.25, b+.25, n), (LEDGE+.11, FA-1.6, FB-1.6, FN)])                                # 45 degree slope under the ledge, so it prints without support
    body = dome(PLATE, 34, .9); add, cut = [], []
    for d in SCREWS:
        x, y = boss_at(d); v = side(d, 6)[1]; add.append(cyl(x, y, PLATE, 11.8, 7.8)); w, h = (6, 11) if d == TIE[side_] else (3.6, 8.6); add.append(Plane(origin=(x, y, PLATE), x_dir=(-v[0], -v[1], 0), z_dir=(0, 0, 1)) * Pos(6, 0, h/2) * Box(12, w, h)); cut.append(cyl(x, y, PLATE-1, PLATE+7, INS))
    add.append(box(-SOCK_X-3.7, SOCK_X+3.7, PIN_Y-3.4, 52, PIN_Z+SOCK_T+.1, 33.6)); add += [box(min(s*7.1, s*(SOCK_X+3.7)), max(s*7.1, s*(SOCK_X+3.7)), PIN_Y-3.4, 52, PIN_Z+EAR_T+.25, 33.6) for s in (1, -1)]          # block between the hinge and the wall: takes the blow when the cup falls on its edge
    y, z = PIN_Y+SOCK_H+.35, PIN_Z+EAR_T+.25; add += [Plane((s*(SOCK_X+.1), 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))*extrude(Polygon((y-1.4, z+.05), (52, z+.05), (52, z-1.4), (y, z-1.4), align=None), 3.6, both=True) for s in (1, -1)]          # slope in the corner under the steps, a sharp one would crack first
    y = PIN_Y+SOCK_H+.35; add.append(box(-SOCK_X-3.7, SOCK_X+3.7, y, 52, SLOT[1]+1, PIN_Z+SOCK_T+.4)); add += [box(min(s*7.7, s*(SOCK_X+3.7)), max(s*7.7, s*(SOCK_X+3.7)), y, 52, PLATE, PIN_Z+SOCK_T+.4) for s in (1, -1)]          # thick frame around the slot: the arm stops against it
    for sx in (1, -1):                                                       # two posts for the hinge. They drop into the hollows of its outer half
        x = sx*SOCK_X; add += [cyl(x, PIN_Y, POST_Z, 31.5, 7.4), Pos(x, PIN_Y, PIN_Z+EAR_T-.05)*Cone(3.7, 4.3, .6) & box(min(sx*7.1, sx*30), max(sx*7.1, sx*30), 0, 60, 0, 60)]; cut.append(cyl(x, PIN_Y, POST_Z-1, POST_Z+7, INS))
    for d in SEATS[side_]: f = BTN_AT[d]; add.append(f * Pos(0, 0, 0) * Cylinder(9.4, 5.2)); l = 22 if side_ == 'L' and d == 270 else 12.5; cut += [f * Pos(0, 0, -5) * Cylinder(7.2, 10), f * Pos(0, 0, 2.6+l/2) * Cylinder(9.6, l), f * Cylinder(BTN_HOLE/2, 30)]
    cut.append(slot())
    cut.append(tie_at(side_) * rod((-9, 0, 0), (1, 0, 0), 18, CABLE+.3))                                                                        # hole for the cable
    if side_ == 'R':
        w, h, t = AB; rail = lambda s: AUDIO_AT * Pos(s*(w/2+.3), -.35, -1.9) * Box(4.2, h+1.8, 11.2)                                                # two rails: the amplifier board slides in from the open side
        room = AUDIO_AT * Pos(0, 5, t/2) * Box(w+.5, h+10.2, t+.45) + AUDIO_AT * Pos(0, 5, t/2) * Box(w-3.6, h+40, 30); add += [rail(1) - AUDIO_AT * box(0, 30, -20, -.6, t+.1, 20) - room, rail(-1) - room]
        f = AUX_AT; add.append(f * Pos(0, 0, -1.2) * Cylinder(7, 6.8)); cut += [f * Pos(0, 0, -5) * Cylinder(5.1, 10), f * Pos(0, 0, 12.2) * Cylinder(7.2, 20), f * Cylinder(AUX_HOLE/2, 30)]
        vent = 217
    else:
        f = USB_AT; cut.append(f * Pos(0, 0, 0) * extrude(SlotOverall(9.7, 3.9), 8, both=True)); cut.append(f * Pos(0, 0, 1.55) * extrude(SlotOverall(13.0, 7.2), -6))
        add += [f * Pos(0, 0, 1.2) * Box(15, 8, 2), f * Pos(0, -2, 2.4) * Box(15, 4, 4.4)]; t = f * Pos(TRAY_X, 0, TRAY_Z) * Rot(90, 0, 0)                                            # flat rest for the front edge of the charger with a rib beside its holder, and the post for the screw of the holder
        add += [t * Pos(0, 0, -5.4-7) * Cylinder(3.9, 14), t * Pos(0, -TRAY_Z/2, -5.4-7) * Box(4, TRAY_Z+.4, 14)]; cut.append(t * Pos(0, 0, -5.4-3) * Cylinder(INS/2, 6.02))
        g = GAUGE_AT; cut += [g * Pos(-3.35+1.9*i, 0, 0) * Box(1.2, 3.6, 12) for i in range(4)]; cut.append(g * Pos(0, 0, 3) * Box(GAUGE[0]+.5, GAUGE[1]+.5, 6)); vent = 323
        line = Pos(-.5, 0)*(RectangleRounded(11.0, 6.4, 1.4)-RectangleRounded(9.6, 5.0, .7)+Pos(6.1, 0)*Rectangle(1.2, 2.6)); cut += [q - dome(PLATE, 34, .5) for q in (g * Pos(0, 0, -4) * extrude(line, 8)).solids()]          # a battery drawn around the lights
    f = frame(vent, 11); cut.append(f * Cylinder(1.25, 12))
    keep = [a & body for a in add]; p = p + [q for q in keep if q] - cut
    p -= loft_z([(PLATE-.02, *dome_at(PLATE, SEAL[1])), (PLATE+SEAL[0], *dome_at(PLATE, SEAL[1]))]) - loft_z([(PLATE-.03, *dome_at(PLATE, 3.5)), (PLATE+SEAL[0]+.01, *dome_at(PLATE, 3.5))])          # step for the foam seal
    p -= box(-BT_W/2-.35, BT_W/2+.35, -BT_H/2-.4, BT_H/2+.4, 30, Z_PCB+BT_T) + box(-19, -9, 30, 39.5, 22, Z_PCB+BT_T) if side_ == 'R' else cradle(.4); p -= [cyl(x, y, LEDGE-2, 60, 7.4) & slab(FA-.6, FB-.6, 0, 60, FN) for x, y in HOLES[side_]]+[cyl(x, y, 13, LEDGE-1, 6.1) & slab(FA-.6, FB-.6, 0, 60, FN) for x, y in HOLES[side_]]   # the second one lets the heads of the screws pass
    return p
TRAY_X, TRAY_Z = 13.0, 16.0                                              # its screw, clear of the post above it, so that a hex key gets there
def usb_tray():
    """holds the charger. The board slides in from the front until it meets the stop at the back. One screw holds the tray, and the wall of the shell closes its front.
    Frame of USB_AT: x along the wall, y to the face plate, z into the cup"""
    w, l = CHG[0]/2+.2, CHG[1]; z0, z1 = 2.4, 2.3+l+.1; y0 = 2.8-CHG[2]                                           # y0: top of the board
    p = box(-w-1.5, w+1.5, 2.9, 4.5, z0, z1+1.5) + box(-w-1.5, w+1.5, y0+.15, 4.5, z1, z1+1.5)                        # floor and stop
    for s in (1, -1): p += box(min(s*w, s*(w+1.5)), max(s*w, s*(w+1.5)), y0-1.4, 4.5, z0, z1+1.5) + box(min(s*(w-.95), s*w), max(s*(w-.95), s*w), y0-1.4, y0-.25, z0, z0+9.5)   # sides with a lip over the edge of the board
    p += box(w+1, TRAY_X+4.2, 2.9, 5.35, 3, TRAY_Z+4.2); p -= Pos(TRAY_X, 0, TRAY_Z) * Rot(90, 0, 0) * Cylinder(1.7, 30)
    return p & (USB_AT.location.inverse() * dome(PLATE, 34, WALL+.25))
def tray_screw(): return USB_AT.location.inverse() * (USB_AT.location * Pos(TRAY_X, 0, TRAY_Z) * Rot(90, 0, 0) * (cyl(0, 0, -2.85, -2.85+3, 5.5) + cyl(0, 0, -10.85, -2.8, 2.95) - extrude(Pos(0, 0, -1.2)*RegularPolygon(1.25, 6, major_radius=False), 3)))
def face(side_):
    "outer plate. The Bluetooth board (right) or the battery cradle (left) is screwed to it from inside, and the shell's ledge is clamped in between"
    p = slab(FA-.15, FB-.15, Z_FACE-FACE_T, Z_FACE+PROUD, FN); p = chamfer(p.faces().sort_by(Axis.Z)[-1].edges(), .35); p += slab(FA-2, FB-2, Z_FACE-FACE_T-.8, Z_FACE-FACE_T+.1, FN); lim = slab(FA-.8, FB-.8, 0, 60, FN)          # thicker in the middle: carries 30 kg
    for x, y in HOLES[side_]: p += cyl(x, y, Z_PCB+BT_T+.15, Z_FACE-FACE_T+.1, 6.8) & lim; p -= cyl(x, y, 0, Z_FACE-.8, 2.6)
    return p - carve(Plane(origin=(0, -23, Z_FACE+PROUD), x_dir=(1, 0, 0), z_dir=(0, 0, 1)), logo(7), .4)
BAT_Y, CRADLE_T = -3.0, 1.2
def cradle(grow=0.):
    "holds the battery in the left cup, between driver and outer plate"
    w, h, t = BAT[1]+1.0+2*grow, BAT[0]+1.5+2*grow, CRADLE_T; top = Z_PCB+BT_T; zb = top-t-BAT[2]-.6-grow
    p = box(-w/2-t, w/2+t, BAT_Y-h/2-t, BAT_Y+h/2+t, zb, top+grow); p = fillet(p.edges().filter_by(Axis.Z), 2)
    c, q = w/2+t, 5.1+grow
    for y in (13.0, -19.0):                                                  # four tabs for the screws, wider where they meet the box
        p += Pos(0, y, Z_PCB-grow) * extrude(SlotOverall(2*28.6+2*grow, 2*q), BT_T+2*grow)
        p += Pos(0, y, Z_PCB-grow) * extrude(Polygon((-c-3, -q), (-c, -q-3), (c, -q-3), (c+3, -q), (c+3, q), (c, q+3), (-c, q+3), (-c-3, q), align=None), BT_T+2*grow)
    if grow: return p & box(-99, 99, -99, 99, 0, top)                                                        # as room in the shell: the ledge stays down on the tabs, so the screws clamp them
    p -= box(-w/2, w/2, BAT_Y-h/2, BAT_Y+h/2, zb+t, 60)
    for y in (-18, 0, 18): p -= Pos(0, BAT_Y+y, zb) * extrude(SlotOverall(26, 11), 6, both=True)          # saves weight
    p -= [cyl(x, y, 0, 60, 3.4) for x, y in HOLES['L']]
    return p - box(-6, 6, BAT_Y+h/2-1, BAT_Y+h/2+4, zb+t+2.5, 60)                                          # way out for the battery wires
def screws(side_):
    "M3: six countersunk through the baffle, two long ones with washers for the hinge, four short ones that hold the outer plate"
    s = lambda x, y, z, l, up=1: cyl(x, y, z, z+l, 2.95) if up > 0 else cyl(x, y, z-l, z, 2.95); r = []
    for d in SCREWS: x, y = boss_at(d); r.append(s(x, y, .1, 8)+Pos(x, y, .85)*Cone(2.95, 1.45, 1.6)-Pos(x, y, 0)*extrude(RegularPolygon(1, 6, major_radius=False), 1.1))
    for sx in (1, -1): x, z = sx*SOCK_X, 2*PIN_Z-POST_Z-2.0; r += [s(x, PIN_Y, z, 16)+cyl(x, PIN_Y, z-3, z, 5.5)-extrude(Pos(x, PIN_Y, z-3.1)*RegularPolygon(1.25, 6, major_radius=False), 1.7), cyl(x, PIN_Y, z, z+.5, 7.0)-cyl(x, PIN_Y, 0, 60, 3.2)]
    for x, y in HOLES[side_]: r.append(s(x, y, Z_PCB-.1, 5)+cyl(x, y, Z_PCB-1.9, Z_PCB-.06, 5.4)-extrude(Pos(x, y, Z_PCB-2)*RegularPolygon(1, 6, major_radius=False), 1.2))
    return Compound(children=[q for z in r for q in z.solids()])
def orings():
    "two rubber rings, 3 x 1.5 mm, between washer and hinge half. They are the spring that presses the hinge on its ball"
    return Compound(children=[Pos(s*SOCK_X, PIN_Y, 2*PIN_Z-POST_Z-.76)*Torus(2.25, .735) for s in (1, -1)])
def baffle():
    p = dome(Z_LIP, PLATE) - slab(36.2, 46.2, Z_LIP-1, 0); g = WELL_GAP
    land = slab(33.2, 43.2, -1, MAG_Z)
    for d in SCREWS: land -= cyl(*boss_at(d), -2, 3, 7.0)
    p -= land; zf = Z_MESH-.1; wall = WELL_T; stiff = slab(32.6, 42.6, PLATE-.5, PLATE+1.0)
    for d in SCREWS: stiff -= cyl(*boss_at(d), 0, 9, 8.4)
    p += stiff
    p += loft_z([(MAG_Z, BK_TOP[0]+g+wall+.6, BK_TOP[1]+g+wall+.6, N), (PLATE+.6, BK_TOP[0]+g+wall-1.0, BK_TOP[1]+g+wall-1.0, N), (zf-1.8, BK_END[0]+g+wall+.4, BK_END[1]+g+wall+.4, 2.75)])
    a, b = BK_END[0]+g+wall+.4, BK_END[1]+g+wall+.4; p += loft_z([(zf-2.0, a, b, 2.75), (Z_SEAT-2.4, a, b, 2.75)]) + loft_z([(Z_SEAT-2.4, a, b, 2.75), (Z_SEAT, a-2.4, b-2.4, 2.75)]) + cyl(0, DR_Y, zf-2.0, Z_SEAT, 54)          # sloped edge, the cable of the headband passes there
    bs = [(28.8*math.cos(math.radians(a)), DR_Y+28.8*math.sin(math.radians(a))) for a in DRV_DEG]
    p += [cyl(x, y, zf-2.0, Z_SEAT+DR_FRAME-.3, 8) for x, y in bs] + [cyl(0, DR_Y, Z_SEAT, Z_SEAT+2.6, 53.8)]
    p -= cyl(0, DR_Y, Z_SEAT, 60, DR_D+.4); p -= cyl(0, DR_Y, zf, 60, DR_MESH_D+.8)
    p -= loft_z([(-3, BK_TOP[0]+g+1.4, BK_TOP[1]+g+1.4, N), (-.01, BK_TOP[0]+g, BK_TOP[1]+g, N), (zf, BK_END[0]+g, BK_END[1]+g, 2.8)])
    p -= [cyl(x, y, Z_SEAT+DR_FRAME-7, 60, INS) for x, y in bs]
    for d in SCREWS: x, y = boss_at(d); p -= [cyl(x, y, -3, 9, 3.6), Pos(x, y, .85) * Cone(3.3, 1.7, 1.7), cyl(x, y, -3, .02, 6.6)]
    return p
DRV_DEG = (46, 134, 214, 326)                                             # screws of the driver, not where the amplifier board stands. The ears pass the screw posts of the shell when the cup is closed
CLAMP = 2.2                                                               # thickness of the clamp ring
def clamp():
    "ring that holds the speaker. It presses on the whole rim, so the foam under the speaker seals all around"
    z = Z_SEAT+DR_FRAME; p = cyl(0, DR_Y, z, z+CLAMP, 51.2)
    for a in DRV_DEG: x, y = 28.8*math.cos(math.radians(a)), DR_Y+28.8*math.sin(math.radians(a)); u, v = math.cos(math.radians(a)), math.sin(math.radians(a)); p += cyl(x, y, z, z+CLAMP, 7.4) + Pos(x-3*u, y-3*v, z+CLAMP/2)*Rot(0, 0, a)*Box(6, 7.4, CLAMP)
    p -= [cyl(0, DR_Y, 0, 60, 45.8), box(-11, 11, 15, 40, z+1.3, z+9)]          # thinner at the top, two cables cross there
    p -= [box(min(s*15.9, s*19.5), max(s*15.9, s*19.5), 13.3, 17.5, z+.5, z+9) for s in (1, -1)]          # the tallest part of the Bluetooth board stands here. On both sides, so the ring fits either way round
    return p - [cyl(28.8*math.cos(math.radians(a)), DR_Y+28.8*math.sin(math.radians(a)), 0, 60, 3.4) for a in DRV_DEG]
def driver_screws():
    z = Z_SEAT+DR_FRAME+CLAMP; r = []
    for a in DRV_DEG: x, y = 28.8*math.cos(math.radians(a)), DR_Y+28.8*math.sin(math.radians(a)); r.append(cyl(x, y, z, z+1.65, 5.7)-extrude(Pos(x, y, z+.6)*RegularPolygon(1, 6, major_radius=False), 3)+cyl(x, y, z-8, z+.05, 2.95))
    return Compound(children=[s for q in r for s in q.solids()])
MAG_DEG = []                                                              # places of the magnets around the cup, away from the screws
for q in range(360):
    x, y = se(29.3, 39.3, N, q)
    if all(math.dist((x, y), boss_at(d)) > 6.3 for d in SCREWS) and all(math.dist((x, y), se(29.3, 39.3, N, k)) > MAG_STEP for k in MAG_DEG): MAG_DEG.append(q)
def holders():
    "round magnets, glued on the step of the baffle. They snap to the cushion's own magnets first, so each finds its place and its right side by itself"
    return Compound(children=[cyl(*se(29.3, 39.3, N, q), MAG_Z-MAG[1], MAG_Z, MAG[0]) for q in MAG_DEG])
# --- hinge: a ball at the lower end of the arm, held between two halves. Frame: middle of the ball, x to the front, y up, z away from the head
def wedge(a, b, r=30.): "between two directions, measured from up towards z, 16 mm wide"; P = [(0, 0)]+[(r*math.cos(math.radians(a+(b-a)*i/6)), r*math.sin(math.radians(a+(b-a)*i/6))) for i in range(7)]; return Solid.extrude(Face(Wire.make_polygon([Vector(-8, y, z) for y, z in P])), Vector(16, 0, 0))
def ball(r): return Rot(0, 90, 0)*Sphere(r)                                # its poles lie where the flat sides cut them off
def arm():
    "one print, lying on its flat side: the ball below, the arm that slides in the shoulder above, a hole for the cable all the way through"
    up = Plane(origin=(0, 0, 0), x_dir=(1, 0, 0), z_dir=(0, 1, 0)); p = up*extrude(flat_round(ARM_D, ARM_F), ARM_L) + (ball(BALL) & box(-ARM_F/2, ARM_F/2, -20, 20, -20, 20)); r = ARM_ID/2; c = .5**.5
    def mouth(y0, R, k): e = Line((0, y0), (r, y0)) + ThreePointArc((r, y0), (r+R*(1-c), y0+k*R*c), (r+R, y0+k*R)) + Line((r+R, y0+k*R), (r+R, y0+k*(R+4))) + Line((r+R, y0+k*(R+4)), (0, y0+k*(R+4))) + Line((0, y0+k*(R+4)), (0, y0)); return revolve(make_face(e), Axis.Y)
    p -= [rod((0, -9, 0), (0, 1, 0), ARM_L+20, ARM_ID), mouth(TUBE_END, 2.6, -1), mouth(ARM_L-.8, .8, 1)]
    a, b = (5.5+(B+q-PIN_Y)/math.cos(math.radians(LEAN)) for q in ARM_OUT); p -= Plane(origin=(0, (a+b)/2, .7-ARM_D/2), x_dir=(0, 1, 0), z_dir=(0, 0, -1)) * extrude(SlotOverall(b-a+3.3, 3.3), 4)      # groove for the tip of the set screw, its ends are the stops
    k = Plane(origin=(0, ARM_L-6.1, 0), x_dir=(1, 0, 0), z_dir=(0, 1, 0)); return p - k*extrude(flat_round(14, 14)-flat_round(ARM_D-2, ARM_F-1.2), 2.8)                                        # seat of the soft ring
TUBE_END = -3.6                                                             # the hole starts to widen here, below the middle of the ball
def slide_ring():
    "soft ring near the upper end of the arm: it bends a little on two sides, so the arm slides smoothly and does not rattle"
    d = ARM_D+2*SLIDE+.3; k = Plane(origin=(0, ARM_L-6, 0), x_dir=(1, 0, 0), z_dir=(0, 1, 0)); return k*extrude(flat_round(d, ARM_F+2*SLIDE+.1)-flat_round(d-1.6, ARM_F-1.1), 2.6)
SOCK_T, EAR_T, POST_Z = BALL+PAD+FLOOR, 7.0, PIN_Z+5.5                         # height of a half in the middle and at its two ears, end of the posts in the shell
SEAT = (48, 102)                                                          # the soft pads lie here, measured from up towards the outside
def socket():
    "half of the clamp around the ball. Both halves are the same part, the inner one is turned upside down"
    p = extrude(RectangleRounded(2*SOCK_W, 2*SOCK_H, 2.5), SOCK_T-.5); p = Pos(0, 0, .5)*chamfer(p.faces().sort_by(Axis.Z)[-1].edges(), .5)
    lim = Pos(0, -PIN_Y, -PIN_Z)*dome(PLATE, 30, WALL+.4); p = p & lim & Rot(180, 0, 0)*lim; p -= [Pos(s*13.2, -SOCK_H, SOCK_T)*Rot(45, 0, 0)*Box(12, 5.5, 5.5) for s in (1, -1)]                          # sloped corners: room for a plug of the Bluetooth board
    way = lambda P: Solid.extrude(Face(Wire.make_polygon([Vector(-q, y, z) for y, z in P])), Vector(2*q, 0, 0)); q = ARM_F/2+.5; a, b = math.radians(-HINGE[0]+1), math.radians(HINGE[1]+1); w = ARM_D/2+.3
    p -= [ball(BALL+PAD) & box(-q, q, -20, 20, -20, 20), way([(-.1, -1), (-.1, w), (14, w/math.cos(a)+14*math.tan(a)), (14, -1)]), way([(.1, -1), (.1, w/math.cos(b)), (-14, w/math.cos(b)+14*math.tan(b)), (-14, -1)])]
    p -= Rot(-(90-sum(SEAT)/2), 0, 0)*box(-5.9, 5.9, -1.65, 1.65, 0, BALL+PAD)                                                                          # notches for the ears of the pad
    p -= [box(min(s*6.7, s*30), max(s*6.7, s*30), -20, 20, EAR_T, 40) for s in (1, -1)]+[Pos(s*18.35, SOCK_H, EAR_T)*Rot(45, 0, 0)*Box(23.3, 1.9, 1.9) for s in (1, -1)]          # room for the slope in the shell
    return p - [q for s in (1, -1) for q in (cyl(s*SOCK_X, 0, -1, 40, 3.4), cyl(s*SOCK_X, 0, POST_Z-PIN_Z, 40, 7.8), Pos(s*SOCK_X, 0, EAR_T-.35)*Cone(3.9, 4.65, .75))]
def pad():
    "soft pad between ball and socket, as it sits. Its two ears keep it in place"
    m = 90-sum(SEAT)/2; s = ball(BALL+PAD)-ball(BALL); return (s & box(-3.8, 3.8, -20, 20, -20, 20) & wedge(*SEAT)) + (s & Rot(-m, 0, 0)*box(-5.7, 5.7, -1.5, 1.5, 0, 12))
def pad_flat(): l = math.radians(SEAT[1]-SEAT[0])*(BALL+PAD/2)/2; return box(-3.8, 3.8, -l, l, 0, PAD)+box(-5.7, 5.7, -1.5, 1.5, 0, PAD)
def slot_z(lean, y): return PIN_Z-y*math.tan(math.radians(lean))
SLOT, SLOT_W = (slot_z(HINGE[1], 9)-ARM_D/2/math.cos(math.radians(HINGE[1]))-.3, slot_z(HINGE[0], 9)+ARM_D/2+.3), ARM_F+1.6            # room for the arm at both ends of its swing
def slot():
    "cut for the arm through the shell: its whole way from stop to stop. The two ends lie flat against the arm and are as round as the arm, so that no edge has to take the push alone"
    r, e, k = SLOT_W/2, ARM_D/2+.05, []; p = None
    for lean, s, c in ((HINGE[0]-4.3, 1, .22), (HINGE[1]+1.7, -1, 0)):           # the arm meets the ends of the slot at about these angles. The outer one leans 2 degrees more: the soft pads give, so the arm lies flat there when it is pushed hard
        a = math.radians(lean); d = Vector(0, math.cos(a), -math.sin(a)); o = Vector(0, PIN_Y, PIN_Z)-Vector(0, math.sin(a), math.cos(a))*s*(e-ARM_D/2+c)
        q = Plane(origin=o+d*4, x_dir=(1, 0, 0), z_dir=d)*extrude(Circle(e), 14); p = q if p is None else p+q; k.append([(v.Y, v.Z) for v in (o+d*4, o+d*18)])
    return p + Plane((0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))*extrude(Polygon(*k[0], *k[1][::-1], align=None), r, both=True)
def slot_seal():
    "soft foam under the slot: closes the cup around the moving arm"
    p = box(-7.5, 7.5, 45, 51, 6.95, SLOT[1]+.8) & dome(PLATE, 30, WALL+.05); a = math.radians(LEAN); return p - box(-9, 9, 40, 48.6, 0, 30) - Plane(origin=(0, PIN_Y, PIN_Z), x_dir=(1, 0, 0), z_dir=(0, math.cos(a), -math.sin(a)))*extrude(flat_round(ARM_D, ARM_F), 20)
def light():
    "clear piece that brings the light of the four battery lights to the outside. Frame of GAUGE_AT"
    p = box(-GAUGE[0]/2-.1, GAUGE[0]/2+.1, -GAUGE[1]/2-.1, GAUGE[1]/2+.1, .05, .75); bars = [box(-3.35+1.9*i-.45, -3.35+1.9*i+.45, -1.65, 1.65, -4, .3) for i in range(4)]; lim = GAUGE_AT.location.inverse()*dome(PLATE, 34, .06)
    for b in bars: p += b & lim
    return p
def insert(x, y, z, up=1, l=4.7): return cyl(x, y, min(z, z+up*l), max(z, z+up*l), INS) - cyl(x, y, -9, 60, 2.96)
def inserts(side_):
    "M3 heat-set inserts: six for the baffle, two for the hinge, four for the driver, one for the holder of the charger"
    r = [insert(*boss_at(d), PLATE) for d in SCREWS] + [insert(s*SOCK_X, PIN_Y, POST_Z) for s in (1, -1)] + [insert(28.8*math.cos(math.radians(a)), DR_Y+28.8*math.sin(math.radians(a)), Z_SEAT+DR_FRAME-.3, -1) for a in DRV_DEG]
    if side_ == 'L': r.append(USB_AT.location * Pos(TRAY_X, 0, TRAY_Z) * Rot(90, 0, 0) * (cyl(0, 0, -10.1, -5.4, INS)-cyl(0, 0, -20, 0, 2.96)))
    return Compound(children=[s for q in r for s in q.solids()])
def test_plate():
    "flat plate that stands in for the side of a head: headphone on one side, microphone pushed in from the other"
    p = extrude(RectangleRounded(110, 130, 12), 5) + cyl(0, 0, -14, 0, MIC_D+7); return p - cyl(0, 0, -20, 10, MIC_D+.2)
MIC_D = 12.0                                                             # MEASURE your microphone tip
