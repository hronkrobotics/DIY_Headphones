"""Weight, balance and air volumes, and the files for printing.   python cad/report.py [--export]"""
import json, sys
from parts import *
OUT = HERE/'out'; RHO = dict(asa=1.13, petcf=1.30, petg=1.27, steel=7.85, brass=8.5, tpu=1.21, magnet=7.5, wire=1.8)         # g/cm3
PLASTIC = dict(baffle='asa', shell_right='asa', shell_left='asa', face_right='asa', face_left='asa', screws_right='steel', screws_left='steel', cradle='petcf', usb_tray='petcf', tray_screw='steel', inserts_right='brass', inserts_left='brass', arm='petcf', socket='petcf', rail='petcf', shoulder='petcf', cover_right='petcf', cover_left='petcf', pad='tpu', slide_ring='tpu', mesh='tpu', light='petg', set_screw='steel', lid_screw='steel', holders='magnet', driver_screws='steel', clamp='petcf')
COUNT = dict(baffle=2, arm=2, socket=4, pad=4, slide_ring=2, shoulder=2, rail=2)                                       # copies you print, one of all others
GRAMS = dict(foam=30, frame=0, magnets=0, basket=0, driver=28, bluetooth=25, audio_board=6, plug4=.9, plug2=.5, plugm=.3, xh_plug=.6, ziptie=.2, shrink=.1, charger=3, gauge=1, battery=36, button=6, switch=11, aux=4, slot_seal=0, oring=.1)        # bought parts, to be weighed
def length(P): return sum(math.dist(a, b) for a, b in zip(P, P[1:]))
def volume(p): return sum(s.volume for v in p.values() for s in v.solids())/1000
GLUE = 3                                                                    # glue, solder, foam tape and felt in each cup
def masses(P): return {n: (GRAMS[p] if p in GRAMS else volume(P[p])*RHO['wire' if p.startswith('cable_') else PLASTIC[p]], c) for n, p, _, c in layout()}
def air(P, c):
    "cm3 behind the driver: everything inside the outline of the cup, minus parts, minus the well in front of the driver"
    well = loft_z([(Z_LIP, BK_TOP[0]+WELL_GAP+1, BK_TOP[1]+WELL_GAP+1, N), (Z_MESH-.1, BK_END[0]+WELL_GAP, BK_END[1]+WELL_GAP, 2.8)]).volume/1000 + (slab(36.2, 46.2, Z_LIP, 0)-slab(BK_TOP[0]+2, BK_TOP[1]+2, -9, 9)).volume/1000
    inside = [p for n, p, _, k in layout() if k == c and p not in ('foam', 'frame', 'magnets', 'basket', 'arm', 'slide_ring')]
    return dome(Z_LIP, Z_FACE).volume/1000-well-sum(volume(P[p]) for p in inside), well
def bed(n):
    "the way each part lies on the printer"
    t = dict(baffle=Location(), shell_right=Location(), shell_left=Location(), face_right=Rot(180, 0, 0), face_left=Rot(180, 0, 0), cradle=Location(), usb_tray=Rot(-90, 0, 0), clamp=Location(), arm=Rot(0, 90, 0), socket=Rot(180, 0, 0), slide_ring=Rot(90, 0, 0), light=Rot(180, 0, 0), rail=Rot(-90, 0, 0), mesh=Location(), pad=Location(), test_plate=Rot(180, 0, 0)).get(n)
    if n == 'shoulder': q = band.station(33); t = Plane(origin=(0, 0, 0), x_dir=q.x_dir, z_dir=q.y_dir).location.inverse()
    if n.startswith('cover'): q = band.station(53); t = Plane(origin=(0, 0, 0), x_dir=q.x_dir, z_dir=q.z_dir).location.inverse()
    return t
def turn(n, s): s = bed(n)*s; b = s.bounding_box(); return Pos(-(b.min.X+b.max.X)/2, -(b.min.Y+b.max.Y)/2, -b.min.Z)*s
def looks():
    "colours of the materials, the same as in the pictures"
    src = (HERE.parent/'render/studio.py').read_text(encoding='utf8'); a = src.index('MATS = {'); ns = {}; exec(src[a:src.index('\nKNIT', a)], ns); return ns['MATS']
WORD = dict(w_red='red', w_black='black', w_blue='blue', w_white='white', w_yellow='yellow', w_green='green', braid='braided sleeve', jacket='jacket', brushed='metal', steel='steel', zinc='steel', gold='contacts', pcb='board', pcbgreen='board', pcbred='amplifier', pcbblue='small board', black='black parts', white='white parts', cream='sockets', cream2='resistors', natural='housing', accent='label', cell='cell', knit='fabric', mesh='mesh', led='light', ledg='lights', red='red parts', blue='capacitors', green='green parts')
def assembly(P):
    "everything in its place, in three groups, with names and colours"
    from web import INFO, OF
    M = {**{k: v[0] for k, v in looks().items()}, 'knit': '#5a5e65', 'mesh': '#1c1d20'}; G = {'R': [], 'L': [], None: []}
    for n, p, loc, c in layout():
        i = INFO.get(OF.get(p, p)); name = i[0] if i else n; k = []
        for mat, s in P[p].items(): q = Compound(children=[loc*x for x in s.solids()]) if len(s.solids()) > 1 else loc*s.solids()[0]; q.label = f'{name}, {WORD.get(mat, mat)}' if len(P[p]) > 1 else name; q.color = Color(M.get(mat, '#888888')); k.append(q)
        G[c].append(k[0] if len(k) == 1 else Compound(label=name, children=k))
    return Compound(label='ROOK headphones', children=[Compound(label=t, children=G[c]) for t, c in (('Right cup', 'R'), ('Left cup', 'L'), ('Headband', None))])
if __name__ == '__main__':
    t = time.time(); P = build(True); m = masses(P); side = lambda c: sum(v for v, k in m.values() if k == c)+(GLUE if c else 0); (ar, w), (al, _) = air(P, 'R'), air(P, 'L')
    info = dict(total=round(side('R')+side('L')+side(None)), right=round(side('R')), left=round(side('L')), band=round(side(None)), air_right=round(ar), air_left=round(al), well=round(w), band_length=round(band.LEN), rail_length=round(band.LEN-2*RAIL_IN), mesh_length=round(band.LEN-2*END),
                width=round(2*(band.XB+Z_FACE+PROUD)), height=round(APEX+RAIL[1]/2+B), plastic={k: round(sum(volume(P[p])*COUNT.get(p, 1) for p, q in PLASTIC.items() if q == k)*RHO[k], 1) for k in ('asa', 'petcf', 'petg', 'tpu')}, wire_m=round(sum(length(w[2]) for q in WIRES for w in q['wires'] if w[0].startswith('w_'))/1000, 1), parts={k: round(v[0], 1) for k, v in sorted(m.items(), key=lambda q: -q[1][0])})
    print({k: v for k, v in info.items() if k != 'parts'}); (OUT/'report.json').write_text(json.dumps(info, indent=1))
    if '--export' in sys.argv:
        for d in ('step', 'stl'): (OUT/d).mkdir(exist_ok=True)
        for n in [*MADE, 'rail_soft', 'rail_firm']:
            s = FLAT[n]() if n in FLAT else band.rail(RAILS[n[5:]]) if n not in MADE else P[n][next(iter(P[n]))]; q = turn(n if n in MADE else 'rail', s); export_step(s, str(OUT/f'step/{n}.step')); f = OUT/f'stl/{n}.stl'; mesh = closed_mesh(q, f, (.02, .12), (.02, .1), (.01, .1), (.01, .06)); v = volume({0: s}); assert mesh.is_watertight and abs(mesh.volume/1000/v-1) < .02, f'{n}: the print file has a hole or a wrong face, {mesh.volume/1000:.2f} instead of {v:.2f} cm3'
        export_step(assembly(P), str(OUT/'step/headphones.step')); import zipfile
        with zipfile.ZipFile(OUT/'step/headphones.zip', 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z: z.write(OUT/'step/headphones.step', 'headphones.step')
    print(round(time.time()-t), 's')
