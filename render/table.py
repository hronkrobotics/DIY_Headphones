"""Pictures of things on a table, with their names: docs/img/bought.webp and docs/img/tools.webp.   python render/table.py [--draft] [bought tools]"""
import pathlib, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = pathlib.Path(__file__).resolve().parent.parent; sys.path[:0] = [str(ROOT/'render'), str(ROOT/'cad')]
from build123d import Box, Cone, Cylinder, Plane, Polygon, Polyline, Pos, RectangleRounded, RegularPolygon, Rot, Transition, extrude, fillet, sweep
from soft import tess
from shoot import keep, shoot
import steps
from pictures import job
def turn(axis, a): c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); return np.array({'x': [[1, 0, 0], [0, c, -s], [0, s, c]], 'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]], 'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axis])
def bought():
    "rows of (name, [(material, corners, faces, directions, places in the pattern)]), the last row lies in front"
    S = steps.load()
    def part(names, M=np.eye(3)):
        out = []
        for k in steps.pick(S, names): V, F, N, T = S[k]; s = k.split('|')[0][-1]; R, o = steps.frame('in', s if s in 'RL' else 'R'); i = np.unique(F); at = np.full(len(V), -1); at[i] = np.arange(len(i)); out.append((k.split('|')[1], (V[i]@R.T+o)@M.T, at[F], N[i]@R.T@M.T, T[i] if len(T) else T))
        return out
    def next_to(*groups, gap=5):
        out, x = [], 0.
        for g in groups: P = np.vstack([q[1] for q in g]); d = np.array([x-P[:, 0].min(), -P[:, 1].min(), -P[:, 2].min()]); out += [(m, V+d, F, N, T) for m, V, F, N, T in g]; x += np.ptp(P[:, 0])+gap
        return out
    return [[('Cushion', part(['foam_R', 'frame_R', 'magnets_R', 'basket_R'])), ('Speaker', part(['driver_R'])), ('Battery', part(['battery_L'])), ('Bluetooth board', part(['bluetooth_R']))],
            [('Amplifier', part(['audio_board_R'], turn('y', -90))), ('Charger', part(['charger_L'], turn('z', -26))), ('Power switch', part(['switch_L'])), ('Button', part(['button_1_R'], turn('z', 21))), ('AUX socket', part(['aux_R'], turn('z', -47))), ('Plugs', next_to(part(['plug4_R'], turn('z', 90)), part(['plug2_L']), part(['plugm_R']))), ('Magnets', solid([('zinc', Pos(7*(i % 3), 8*(i//3), 0)*Cylinder(2.5, 2)) for i in range(6)]))],
            [('Spring steel strip', solid([('brushed', Box(210, 8, .8))]))]]
def solid(parts): return [(m, V, F, N, np.zeros((0, 2), 'f4')) for m, p in parts for V, F, N in [tess(p, .03, .12)]]
def tools():
    lie = Rot(0, 90, 0); soft = lambda p, r: fillet(p.edges(), r)
    iron = [('petg', soft(lie*Pos(0, 0, 45)*Cylinder(10, 90), 3)), ('ring', soft(lie*Pos(0, 0, 93)*Cylinder(12.5, 6), 1.5)), ('steel', lie*Pos(0, 0, 118)*Cylinder(3.6, 46)), ('brushed', lie*Pos(0, 0, 148)*Cone(2.8, .5, 16)), ('dark', lie*Pos(0, 0, -14)*Cylinder(2.6, 30))]
    plate = lambda pts, h: extrude(Polygon(*pts, align=None), h)
    calipers = [('brushed', Pos(100, 0, 0)*Box(200, 15, 3.4)), ('brushed', plate([(0, 7), (0, -45), (3, -45), (13, -20), (13, 7)], 3.4)), ('brushed', Pos(0, 0, 0)*plate([(0, 7), (9, 7), (2.5, 27), (0, 27)], 3.4)), ('petg', soft(Pos(63, 0, 3)*Box(52, 27, 9), 2)), ('brushed', plate([(36, 7), (36, -45), (39, -45), (49, -20), (49, 7)], 3.6)), ('brushed', plate([(36, 7), (45, 7), (38.5, 27), (36, 27)], 3.6)), ('cream', Pos(62, 3, 7.6)*Box(36, 13, .6)), ('zinc', Pos(94, -9, 2)*Cylinder(5, 5))]
    case = extrude(RectangleRounded(74, 140, 12), 30); meter = [('ring', soft(case, 3)), ('petg', Pos(0, 0, 30)*extrude(RectangleRounded(60, 126, 8), 1.6)), ('cream', Pos(0, 40, 31.6)*extrude(RectangleRounded(48, 30, 3), .5)), ('dark', soft(Pos(0, -8, 34)*Cylinder(16, 6), 1)), ('white', Pos(0, 2, 37)*Box(2.5, 11, .8))]+[(m, Pos(x, -47, 32.4)*Cylinder(4.4, 1.6)) for x, m in ((-18, 'black'), (0, 'black'), (18, 'red'))]
    key = lambda size, long, y: [('steel', sweep(Plane(origin=(0, y, 0), z_dir=(1, 0, 0))*RegularPolygon(size/1.732, 6), path=Polyline((0, y, 0), (long, y, 0), (long, y+18+size, 0)), transition=Transition.ROUND))]
    blade = lambda s: ('brushed', extrude(Polygon((0, 0), (0, s*1.8), (60, s*7.5), (118, s*4.4), (118, s*3.6), (60, s*6), (12, 0), align=None), 7)); file = [('ring', soft(lie*Pos(0, 0, 36)*Cylinder(11, 72), 4)), ('zinc', Pos(135, 0, 0)*Box(126, 15, 4))]
    return [[('Multimeter', solid(meter)), ('Calipers', solid(calipers))], [('Soldering iron', solid(iron)), ('File', solid(file))], [('Hex keys', solid(key(2.5, 84, 0)+key(2, 74, 11)+key(1.5, 64, 22))), ('Tweezers', solid([blade(1), blade(-1)]))]]
def lay(rows, gap=20, line=17):
    "puts every row on the table, names below: the meshes, and where the names go. A part gets at least the room of its name"
    out, marks, y = {}, {}, 0.
    size = [[np.maximum(np.ptp(np.vstack([q[1] for q in g]), axis=0), [3.7*len(n), 0, 0]) for n, g in r] for r in rows]; wide = max(sum(s[0] for s in r)+gap*(len(r)-1) for r in size)
    for r, S in zip(rows, size):
        deep = max(s[1] for s in S); space = (wide-sum(s[0] for s in S))/max(1, len(r)-1) if len(r) > 1 else 0; x = -wide/2 if len(r) > 1 else -S[0][0]/2
        for (name, g), s in zip(r, S):
            P = np.vstack([q[1] for q in g]); d = np.array([x+s[0]/2-(P[:, 0].min()+P[:, 0].max())/2, y-deep-P[:, 1].min(), -P[:, 2].min()])
            for m, V, F, N, T in g: k = f'{name}{len(out)}|{m}|'; out[k+'v'], out[k+'f'], out[k+'n'], out[k+'t'] = (V+d).astype('f4'), F.astype('i4'), N.astype('f4'), T
            marks[name] = [float(x+s[0]/2), float(y-deep-9), 0.]; x += s[0]+space
        y -= deep+gap+line
    return out, marks
def main(names):
    for n in names:
        out, marks = lay(globals()[n]()); f = ROOT/f'cad/out/{n}.npz'; np.savez(f, **out); j = job(n, [0, -.62, 1.4], npz=f'cad/out/{n}.npz', bg=steps.SOFT, w=1600, h=dict(bought=1080, tools=1150)[n], zoom=.95, marks=marks, colors=dict(ring='#c8501a', petg='#3a3d42'))
        at = shoot([j])[j['path']]; im = Image.open(ROOT/j['path']).convert('RGB'); d = ImageDraw.Draw(im); w, h = im.size; font = ImageFont.truetype(str(ROOT/'docs/fonts/noto-sans.woff2'), round(.0215*w)); font.set_variation_by_axes([600])
        for k, (x, y) in at.items(): d.text((x*w, y*h), k, '#363636', font, anchor='mm')
        keep(im, ROOT/f'docs/img/{n}.webp', quality=88, method=6); print(n, im.size)
if __name__ == '__main__': main([a for a in sys.argv[1:] if not a.startswith('--')] or ['bought', 'tools'])
