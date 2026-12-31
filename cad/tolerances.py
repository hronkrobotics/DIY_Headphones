"""Tolerance stack-ups of the fits.   python cad/tolerances.py   ->  table and cad/out/tolerances.json

Every size is read from params.py, made.py, band.py, bought.py and parts.py. Sizes that are written inside a function there are picked
out of the source by pattern. If the code changes shape, code() stops with the name of the pattern.
Worst case: every size at the end of its range, in the worst combination. Typical: the middle of 100 000 random builds."""
import itertools, json, math, pathlib, re, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
from made import *
import band, fit
SLOT = band.SLOT                                                        # made.py uses this name for the opening of the shell

def code(file, pattern):
    "numbers written inside a function, read from the source"
    m = re.search(pattern, (HERE/file).read_text(encoding='utf8'))
    if not m: raise SystemExit(f'tolerances.py: pattern not found in {file}: {pattern}')
    v = [float(x) for x in m.groups()]; return v[0] if len(v) == 1 else v

# ---- sizes taken from the code ------------------------------------------------------------------------------------
C = {}
C['slot_more'], = [code('band.py', r'RAIL_Y\+SLOT\[0\]/2\), SLOT\[1\]\+([\d.]+), -IN, arc_at\)')]                    # slot of the shoulder: this much higher than the hollow in the mesh
C['ear_less'], C['ear_short'] = code('band.py', r'strap\(\*KEY_S\(-g/2\), .*?NOTCH\[1\]-([\d.]+)\)\) for k'), .15                                             # ear of the lid: this much shorter than the notch is deep, and than its place
C['ridge'], C['groove'] = code('band.py', r'w = vee\(([\d.]+), 9\.7\)'), code('band.py', r'station\(END\+\.01\)\*vee\(([\d.]+), 10\)')
C['seal_tape'] = code('params.py', r'SEAL = .*?([\d.]+) mm')
C['driver_post'] = code('made.py', r'Z_SEAT\+DR_FRAME-([\d.]+), 8\)')
C['post_off'] = code('made.py', r'p \+= cyl\(x, y, Z_PCB\+BT_T\+([\d.]+), Z_FACE')
C['half_face'] = code('made.py', r'p = Pos\(0, 0, ([\d.]+)\)\*chamfer')
C['bore_hole'] = code('made.py', r'p -= \[cyl\(x, y, -3, 9, ([\d.]+)\), Pos\(x, y')
C['screw_d'] = code('made.py', r'cyl\(x, y, z, z\+l, ([\d.]+)\) if up')
C['recess_gap'] = code('made.py', r'p = slab\(FA-([\d.]+), FB-[\d.]+, Z_FACE-FACE_T, Z_FACE\+PROUD, FN\)')
C['board_hole'] = code('bought.py', r'b -= \[cyl\(x, y, -1, 3, ([\d.]+)\) for x, y in holes\]')
C['post_hole'] = code('made.py', r'p -= cyl\(x, y, 0, Z_FACE-[\d.]+, ([\d.]+)\)')
C['post_d'] = code('made.py', r'p \+= cyl\(x, y, Z_PCB\+BT_T\+[\d.]+, Z_FACE-FACE_T\+\.1, ([\d.]+)\)')
C['thread_d'] = code('bought.py', r'th = cyl\(0, 0, 0, BTN_THREAD, ([\d.]+)\)')
C['head_recess'] = 2*code('made.py', r'Pos\(0, 0, -5\) \* Cylinder\(([\d.]+), 10\), f \* Pos\(0, 0, 2\.6')
C['lid_gap'] = code('band.py', r'g = ([\d.]+); b = blank')
C['open_w'], C['open_h'], C['floor_z'], C['rec_w'], C['rec_h'] = code('made.py', r'SlotOverall\(([\d.]+), ([\d.]+)\), 8, both=True\)\); cut\.append\(f \* Pos\(0, 0, ([\d.]+)\) \* extrude\(SlotOverall\(([\d.]+), ([\d.]+)\)')
C['slot_end'] = code('band.py', r'strap\(END-GRIP-([\d.]+), END\+2')                                      # the slot is this much deeper than the end of the steel needs
C['stop_play'] = code('made.py', r'z0, z1 = [\d.]+, [\d.]+\+l\+([\d.]+)')
C['usb_front'] = code('bought.py', r'q = Pos\(0, -([\d.]+), t\)')
C['charger_z'] = code('parts.py', r"made\.USB_AT\.location \* Pos\(0, [\d.]+, ([\d.]+)\) \* Rot\(90, 0, 0\)")
C['usb_surface'] = code('made.py', r'USB_AT, GAUGE_AT = frame\(USB_DEG, Z_BTN, ([\d.]+)\)')

def reach(out): return out                                             # middle of the ball to the lower end of the shoulder
def engaged(out): return min(band.OPEN, band.OPEN-(band.OPEN+(out-NECK)*ARC_R/band.RHO-fit.ARM_ARC))      # arm inside its hole, along the arc
STRIP, SPRINGY = (.1, .03), GRIP**2/8*(1/BEND_R-1/ARC_R)                  # how exact a bought strip is: width, thickness; its ends are a little rounder than the slot, which takes up some of the play

# ---- the printer ---------------------------------------------------------------------------------------------------
PRINTERS = dict(tuned=dict(t=.1, shrink=.1, flat=.15), rough=dict(t=.2, shrink=.1, flat=.3))
RNG = np.random.default_rng(1); NR = 100000

def stack(f, var):
    "var: name -> (low, high). Returns worst low, worst high (all corners) and random builds (bell curve, +-3 sigma = the range)"
    names = list(var); corners = np.array(list(itertools.product(*[var[n] for n in names]))).T
    w = np.atleast_1d(f(dict(zip(names, corners))))
    r = {n: np.clip(RNG.normal((a+b)/2, (b-a)/6, NR), a, b) for n, (a, b) in var.items()}
    return float(w.min()), float(w.max()), np.broadcast_to(f(r), NR)

def res(f, var, nominal, bad=None):
    lo, hi, s = stack(f, var); p = np.percentile(s, [50, .5, 99.5])
    d = dict(nominal=round(float(nominal), 3), worst_min=round(lo, 3), worst_max=round(hi, 3), typical=round(float(p[0]), 3), p05=round(float(p[1]), 3), p995=round(float(p[2]), 3))
    if bad: d['share_bad'] = round(float(np.mean(bad(s))), 3)
    return d

def fits(printer):
    P = PRINTERS[printer]; t, k, fl = P['t'], P['shrink'], P['flat']
    out = lambda n: (n-t, n+t)                                          # outside size of a printed part
    hole = lambda n: (n-k-t, n-k+t)                                     # hole or slot
    pm = lambda n, d: (n-d, n+d)
    R = {}
    # a) arm in the shoulder
    cd, cf = ARM_D+2*SLIDE, ARM_F+2*SLIDE; Lmin = engaged(fit.OUT[1])
    v = dict(HD=hole(cd), D=out(ARM_D-2*SLIM), HF=hole(cf), F=out(ARM_F-2*SLIM), bow=(0, fl*Lmin/100))
    R['a_arm_slides'] = res(lambda x: np.minimum(x['HD']-x['D'], x['HF']-x['F'])-x['bow'], v, 2*(SLIDE+SLIM), lambda s: s <= 0)
    for name, o in (('short', fit.OUT[0]), ('long', fit.OUT[1])):
        Le = engaged(o); lever = reach(o)+PIN_Y+Le/2
        R[f'a_wobble_{name}'] = dict(res(lambda x: np.maximum(x['HF']-x['F'], 0)/Le*lever, dict(HF=hole(cf), F=out(ARM_F-2*SLIM)), 2*(SLIDE+SLIM)/Le*lever), engaged=round(Le, 1), lever=round(lever, 1))
    flat_len = 2*math.sqrt((ARM_D/2)**2-(ARM_F/2)**2)
    R['a_twist_deg'] = res(lambda x: np.degrees(np.maximum(x['HF']-x['F'], 0)/flat_len), dict(HF=hole(cf), F=out(ARM_F-2*SLIM)), math.degrees(2*(SLIDE+SLIM)/flat_len))
    # b) ball, two halves, pads
    sn = math.sin(math.radians(sum(SEAT)/2)); face = C['half_face']; sq = .2
    v = dict(rb=pm(BALL, t/2), pA=out(PAD), pB=out(PAD), rsA=((hole(2*(BALL+PAD))[0])/2, (hole(2*(BALL+PAD))[1])/2), rsB=((hole(2*(BALL+PAD))[0])/2, (hole(2*(BALL+PAD))[1])/2),
             fA=pm(face, t), fB=pm(face, t), flat=(0, 2*fl*2*SOCK_W/100))
    touch = lambda x: x['fA']+x['fB']+((x['rb']+x['pA']-x['rsA'])+(x['rb']+x['pB']-x['rsB']))/sn-x['flat']
    R['b_gap_after_clamping'] = res(lambda x: touch(x)-2*sq/sn, v, 2*face-2*sq/sn, lambda s: s <= 0)
    R['b_squeeze_possible'] = res(lambda x: np.clip(touch(x)*sn/2, 0, x['pA']), v, min(PAD, face*sn))
    R['b_gap_after_clamping']['squeeze_assumed'] = sq
    R['b_half_to_wall'] = res(lambda x: x['wall']-x['half'], dict(wall=pm(PIN_Y+SOCK_H+.35, t), half=pm(PIN_Y+SOCK_H, t)), .35, lambda s: s <= 0)                # corners of the halves against the shell
    # c) end of the steel in the shoulder
    st = dict(w=pm(STEEL[0], STRIP[0]), t=pm(STEEL[1], STRIP[1])); slot = SLOT[1]+C['slot_more']
    R['c_steel_width'] = res(lambda x: x['H']-x['w'], dict(H=hole(SLOT[0]), w=st['w']), SLOT[0]-STEEL[0], lambda s: s < 0)
    R['c_steel_thick'] = res(lambda x: x['H']-x['t'], dict(H=hole(slot), t=st['t']), slot-STEEL[1], lambda s: s < 0)
    R['c_play_at_ear'] = dict(res(lambda x: np.maximum(x['H']-x['t']-SPRINGY, 0)*130/GRIP, dict(H=hole(slot), t=st['t']), (slot-STEEL[1]-SPRINGY)*130/GRIP), engaged=GRIP, bent=round(SPRINGY, 3))
    # l) notches of the steel, made by hand, and the ears of the lid
    ear = KEY[1]-KEY[0]-C['ear_short']
    R['l_ear_length'] = res(lambda x: (x['n']-x['e'])/2-abs(x['at']), dict(n=pm(NOTCH[0], .3), e=out(ear), at=(-.3, .3)), (NOTCH[0]-ear)/2, lambda s: s < 0)
    R['l_ear_depth'] = res(lambda x: x['d']-x['e'], dict(d=pm(NOTCH[1], .3), e=pm(NOTCH[1]-C['ear_less'], t)), C['ear_less'], lambda s: s < 0)
    # n) length of the steel: its ends rest on the bottom of the slots before the ears of the lids are pushed
    R['n_steel_end'] = res(lambda x: x['slot']-x['long']/2, dict(slot=pm(C['slot_end'], t), long=(0, .5)), C['slot_end'], lambda s: s < 0)
    # o) nose of the outer half of the hinge in the shell
    R['o_nose_side'] = res(lambda x: x['H']-x['S'], dict(H=hole(SLOT_W), S=out(SLOT_W-.3)), .3, lambda s: s < 0)
    # d) steel and two wires in the edge of the mesh. The soft plastic gives 0.15
    bought_w = .05; soft = -.15
    R['d_steel_width'] = res(lambda x: x['g']-x['w'], dict(g=hole(SLOT[0]), w=st['w']), SLOT[0]-STEEL[0], lambda s: s < soft)
    R['d_steel_and_wire'] = res(lambda x: x['g']-x['t']-x['w'], dict(g=hole(SLOT[1]+SLOT[2]), t=st['t'], w=pm(WIRE, bought_w)), SLOT[1]+SLOT[2]-STEEL[1]-WIRE, lambda s: s < soft)
    # m) seam between shoulder and mesh: a ridge centres it
    R['m_seam_step'] = res(lambda x: x['a']-x['b'], dict(a=pm(0, t/2), b=pm(0, t/2)), 0)
    R['m_ridge'] = res(lambda x: x['g']-x['r'], dict(g=pm(C['groove'], t/2), r=pm(C['ridge'], t/2)), C['groove']-C['ridge'], lambda s: s < 0)
    # e) baffle on shell
    c = dict(H=hole(C['bore_hole']), F=pm(C['screw_d']-.03, .05))
    R['e_screw_room'] = res(lambda x: (x['H']-x['F'])/2, c, (C['bore_hole']-C['screw_d'])/2)
    ex, ey = (RNG.normal(0, math.hypot(t, t+.05)/3, NR) for _ in range(2))      # insert (printed hole plus setting it by hand) against countersink
    room = (RNG.normal(C['bore_hole']-k, t/3, NR)-RNG.normal(C['screw_d']-.03, .05/3, NR))/2
    R['e_screw_room']['share_bad'] = round(float(np.mean(np.hypot(ex, ey) > room)), 3)
    R['e_screw_room']['position_allowed_diameter'] = round(max(0, hole(C['bore_hole'])[0]-C['screw_d'])/2, 3)
    R['e_screw_room']['position_printed_diameter'] = round(2*math.sqrt(2)*t, 3)
    g = fl*2*B/100
    R['e_joint_gap'] = res(lambda x: x['a']+x['b'], dict(a=(0, g), b=(0, g)), 0)
    R['e_seal_squeeze'] = res(lambda x: x['tape']-x['step']-x['a']-x['b'], dict(tape=pm(C['seal_tape'], .1), step=pm(SEAL[0], t), a=(0, g), b=(0, g)), C['seal_tape']-SEAL[0], lambda s: s <= 0)
    R['k_driver_clamped'] = res(lambda x: x['frame']-x['post'], dict(frame=pm(C['driver_post'], .1), post=pm(0, t)), C['driver_post'], lambda s: s <= 0)
    # f) magnets, pressed into their pockets. Three small ribs give way for them
    mag = pm(MAG[0], .1); f_ = lambda v: (v[0]+.05, v[1]+.05)                                            # the holes are short and open, so they come out a little less small
    R['f_magnet_grip'] = res(lambda x: x['m']-x['ribs'], dict(m=mag, ribs=f_(hole(MAG_HOLE[1]))), MAG[0]-MAG_HOLE[1], lambda s: s <= 0)
    R['f_magnet_room'] = res(lambda x: x['H']-x['m'], dict(H=f_(hole(MAG_HOLE[0])), m=mag), MAG_HOLE[0]-MAG[0], lambda s: s < 0)
    R['f_magnet_gap'] = res(lambda x: x['skin'], dict(skin=pm(MAG_LOW, .05 if printer == 'tuned' else .1)), MAG_LOW)
    # g) outer plate
    R['g_plate_in_recess'] = res(lambda x: x['H']-x['S'], dict(H=hole(2*FA), S=out(2*(FA-C['recess_gap']))), 2*C['recess_gap'], lambda s: s < 0)
    board_pos = .1
    R['g_screw_position'] = dict(nominal=round(C['board_hole']-C['screw_d'], 3), allowed_diameter=round(C['board_hole']-.05-C['screw_d']-board_pos, 3), printed_diameter=round(2*math.sqrt(2)*t, 3))
    ex, ey = (RNG.normal(0, t/3, NR) for _ in range(2))
    R['g_screw_position']['share_bad'] = round(float(np.mean(np.hypot(ex, ey) > (RNG.normal(C['board_hole'], .05/3, NR)-C['screw_d'])/2)), 3)
    # board (right) and battery holder (left) against the ledge of the shell: negative = clamped by the screws, positive = free to move
    R['g_board_gap'] = res(lambda x: x['shell']-x['post'], dict(shell=pm(0, t), post=pm(C['post_off'], t)), -C['post_off'], lambda s: s > .1)
    R['g_cradle_gap'] = res(lambda x: x['shell']-x['holder']-x['post'], dict(shell=pm(0, t), holder=pm(0, t), post=pm(C['post_off'], t)), -C['post_off'], lambda s: s > .1)
    # h) buttons
    d = min((BTN_AT[a].origin-BTN_AT[b].origin).length for a, b in zip(SEATS['R'], SEATS['R'][1:]))
    v = dict(d=pm(d, t), h1=pm(BTN_HEAD/2, .05), h2=pm(BTN_HEAD/2, .05), H=hole(BTN_HOLE), T=pm(C['thread_d'], .05), Rc=hole(C['head_recess']))
    float_ = lambda x: np.maximum(0, np.minimum((x['H']-x['T'])/2, (x['Rc']-2*x['h1'])/2))
    R['h_head_gap'] = res(lambda x: x['d']-x['h1']-x['h2']-2*float_(x), v, d-BTN_HEAD, lambda s: s <= 0)
    R['h_thread_in_hole'] = res(lambda x: x['H']-x['T'], dict(H=hole(BTN_HOLE), T=pm(C['thread_d'], .05)), BTN_HOLE-C['thread_d'], lambda s: s < 0)
    R['h_head_gap']['centres'] = round(d, 2)
    # i) lid
    w = 2*band.room(55)
    R['i_lid_side'] = res(lambda x: (x['H']-x['S'])/2, dict(H=hole(w), S=out(w-2*C['lid_gap'])), C['lid_gap'], lambda s: s < 0)
    R['i_lid_step'] = res(lambda x: x['a']-x['b'], dict(a=pm(0, t), b=pm(0, t)), 0)
    # j) USB-C
    mouth = C['charger_z']-C['usb_front']; setback = mouth-C['floor_z']; allow = .7
    v = dict(mouth=pm(mouth, t), floor=pm(C['floor_z'], t), slide=(0, max(0, C['stop_play']-k/2+t)), board=pm(0, .1))
    R['j_usb_setback'] = dict(res(lambda x: x['mouth']-x['floor']+x['slide']+x['board'], v, setback, lambda s: s > allow), allowed=allow, depth_from_surface=round(mouth+C['usb_surface'], 2))
    R['j_usb_recess_w'] = res(lambda x: x['H']-x['P'], dict(H=hole(C['rec_w']), P=(12.15, 12.35)), C['rec_w']-12.35, lambda s: s < 0)
    R['j_usb_recess_h'] = res(lambda x: x['H']-x['P'], dict(H=hole(C['rec_h']), P=(6.3, 6.5)), C['rec_h']-6.5, lambda s: s < 0)
    return R

def pull_ratio(gap, n=1500):
    "pull of two equal disc magnets at this gap, against touching. Magnet charge model, numerical"
    r = np.random.default_rng(2); R0, h = MAG[0]/2, MAG[1]
    def disc(): a = r.random(n)*2*math.pi; q = R0*np.sqrt(r.random(n)); return q*np.cos(a), q*np.sin(a)
    (x1, y1), (x2, y2) = disc(), disc(); rr = (x1[:, None]-x2[None, :])**2+(y1[:, None]-y2[None, :])**2
    def F(g): return sum(s*np.mean(z/(rr+z*z)**1.5) for s, z in ((1, g+.05), (-2, g+h), (1, g+2*h)))     # +.05 keeps the sum finite
    return float(F(max(gap, 0))/F(0))

def run():
    R = {p: fits(p) for p in PRINTERS}
    for p in R:
        g = R[p]['f_magnet_gap']; g['pull_nominal'], g['pull_typical'], g['pull_worst'] = (round(pull_ratio(g[q]), 2) for q in ('nominal', 'typical', 'worst_max'))
    return dict(assumptions=dict(printers=PRINTERS, note='printed sizes +-t, holes and slots come out `shrink` too small, flatness `flat` mm per 100 mm, bought parts +-0.05 to 0.1 mm, random draws are a bell curve cut at the ends of the range',
        ball_squeeze_mm=.2, usb_setback_allowed_mm=.7, usb_c_grip_max=[12.35, 6.5], steel_play_distance_mm=130, steel_mm=dict(width=STRIP[0], thickness=STRIP[1]), draws=NR), code=C, **R)

if __name__ == '__main__':
    R = run(); (HERE/'out').mkdir(exist_ok=True); (HERE/'out/tolerances.json').write_text(json.dumps(R, indent=1))
    print(f"{'fit':22s}{'nom':>7s}{'typ':>7s}{'worst':>15s}{'bad':>5s} | rough: worst{'bad':>10s}")
    for k, v in R['tuned'].items():
        r = R['rough'][k]; rng = lambda q: f"{q['worst_min']:6.2f}..{q['worst_max']:5.2f}" if 'worst_min' in q else f"{q['allowed_diameter']}/{q['printed_diameter']}"
        print(f"{k:22s}{v['nominal']:7.2f}{v.get('typical', 0):7.2f}{rng(v):>15s}{v.get('share_bad', 0)*100:5.0f} | {rng(r):>13s}{r.get('share_bad', 0)*100:5.0f}")
    print({k: R['tuned']['f_magnet_gap'][k] for k in ('pull_nominal', 'pull_typical', 'pull_worst')}, 'usb depth', R['tuned']['j_usb_setback']['depth_from_surface'], 'ball', R['tuned']['b_squeeze_possible']['worst_min'])
