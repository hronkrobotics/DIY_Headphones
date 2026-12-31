"""Drawing sheets (A4, ASME Y14.5 style) of the parts that fit together.   python cad/drawings.py [name ...] [--png]
Views come straight from the build123d models and every size from the code. The size limits are what a printed part must measure,
the same ranges cad/tolerances.py adds up: outside sizes +-0.1, holes and slots from 0.2 under to the size in the code."""
import math, pathlib, subprocess, sys, warnings
warnings.filterwarnings('ignore')
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); OUT = HERE.parent/'docs/drawings'
from made import *
import band, tolerances as T
sys.path.append(str(HERE.parent/'render')); from shoot import stamp

FS, CW = 4.3, 4.3*.55                                  # text size (capitals are 3 mm high) and width of one letter
F = lambda v: f'{v:.2f}'
def shaft(n): return f'{n-.1:.2f}-{n+.1:.2f}'          # outside size
def bore_(n): return f'{n-.2:.2f}-{n:.2f}'             # hole, slot, pocket
def tw(s): return len(s)*CW

class Sheet:
    def __init__(s, key, title, material, printed, scale, number): s.key, s.e, s.t = key, [], (title, material, printed, scale, number)
    def line(s, pts, w=.18, dash='', col='#000', close=False):
        s.e.append(f'<path d="M'+' L'.join(f'{x:.2f},{y:.2f}' for x, y in pts)+(' Z' if close else '')+f'" fill="none" stroke="{col}" stroke-width="{w}"'+(f' stroke-dasharray="{dash}"' if dash else '')+'/>')
    def text(s, x, y, t, anchor='middle', size=FS, bold=False, halo=True):
        "one line of text. y = baseline. The diameter sign is drawn, not typed"
        cw = size*.55; w = len(t)*cw; x0 = x-(w/2 if anchor == 'middle' else w if anchor == 'end' else 0)
        if halo: s.e.append(f'<rect x="{x0-.3:.2f}" y="{y-size*.78:.2f}" width="{w+.6:.2f}" height="{size:.2f}" fill="#fff"/>')
        for i, c in enumerate(t):
            cx = x0+(i+.5)*cw
            if c == '⌀': s.e.append(f'<circle cx="{cx:.2f}" cy="{y-size*.33:.2f}" r="{size*.24:.2f}" fill="none" stroke="#000" stroke-width=".32"/>'); s.line([(cx-size*.25, y+size*.01), (cx+size*.25, y-size*.67)], .32)
            elif c != ' ': s.e.append(f'<text x="{cx:.2f}" y="{y:.2f}" font-size="{size}" text-anchor="middle"'+(' font-weight="bold"' if bold else '')+f'>{c.replace("&", "&amp;").replace("<", "&lt;")}</text>')
    def label(s, x, y, t, anchor='middle'):
        "text; [text] is a basic dimension and gets a box"
        if not t.startswith('['): return s.text(x, y, t, anchor)
        t = t[1:-1]; w = tw(t)+2; x0 = x-(w/2 if anchor == 'middle' else w if anchor == 'end' else 0)
        s.e.append(f'<rect x="{x0:.2f}" y="{y-4.3:.2f}" width="{w:.2f}" height="5.8" fill="#fff" stroke="#000" stroke-width=".25"/>'); s.text(x0+w/2, y, t, halo=False)
    def arrow(s, tip, frm):
        a = math.atan2(tip[1]-frm[1], tip[0]-frm[0]); p = lambda r, d: (tip[0]-r*math.cos(a+d), tip[1]-r*math.sin(a+d))
        s.e.append('<path d="M%.2f,%.2f L%.2f,%.2f L%.2f,%.2f Z"/>' % (*tip, *p(2.6, .19), *p(2.6, -.19)))
    def dim(s, a, b, at, t, axis='h', where=None):
        "dimension between two page points. at = y (axis h) or x (axis v) of the dimension line. where = text position along the line"
        i = 0 if axis == 'h' else 1; P = lambda u, v: (u, v) if axis == 'h' else (v, u); (u1, u2), w = sorted((a[i], b[i])), tw(t.strip('[]'))+2
        for q in (a, b): sg = 1 if at > q[1-i] else -1; s.line([P(q[i], q[1-i]+sg*.8), P(q[i], at+sg*1.5)], .13)
        inside = u2-u1 > 7; n = u2-u1
        s.line([P(u1, at), P(u2, at)] if inside else [P(u1-5, at), P(u2+5, at)], .13)
        s.arrow(P(u1, at), P((u1+u2)/2 if inside else u1-5, at)); s.arrow(P(u2, at), P((u1+u2)/2 if inside else u2+5, at))
        fits = where is None and inside and (n > w+6 if axis == 'h' else n > 12)
        c = where if where is not None else (u1+u2)/2 if fits else u2+6+(w/2 if axis == 'h' else 3)
        if where is not None or not fits: s.line([P(u2, at), P(c, at)], .13)
        if axis == 'h': s.label(c, at-1.3, t)
        else: s.label(at+(1.5 if at > a[0] else -1.5), c+1.5, t, 'start' if at > a[0] else 'end')
    def leader(s, tip, knee, lines, right=True):
        "note with an arrow. Text starts at the knee"
        end = (knee[0]+(3 if right else -3), knee[1]); s.line([tip, knee, end], .18); s.arrow(tip, knee)
        for i, t in enumerate(lines): s.label(end[0]+(.8 if right else -.8), end[1]+1.4+6.4*i, t, 'start' if right else 'end')
    def datum(s, tip, box, letter):
        "datum triangle on a surface at tip, the lettered frame at box"
        a = math.atan2(box[1]-tip[1], box[0]-tip[0]); n = (-math.sin(a), math.cos(a)); base = (tip[0]+2.6*math.cos(a), tip[1]+2.6*math.sin(a))
        s.e.append('<path d="M%.2f,%.2f L%.2f,%.2f L%.2f,%.2f Z"/>' % (tip[0]+1.6*n[0], tip[1]+1.6*n[1], tip[0]-1.6*n[0], tip[1]-1.6*n[1], *base))
        s.line([base, box], .18); s.e.append(f'<rect x="{box[0]-3.2:.2f}" y="{box[1]-3.2:.2f}" width="6.4" height="6.4" fill="#fff" stroke="#000" stroke-width=".35"/>'); s.text(box[0], box[1]+1.5, letter, halo=False)
    def fcf(s, x, y, kind, tol, datums=(), tip=None):
        "feature control frame, x,y = upper left corner. tip: leader to the feature"
        cells = [8, tw(tol)+2.6]+[6]*len(datums); W, h = sum(cells), 6.4
        if tip: a = (x if tip[0] < x else x+W if tip[0] > x+W else min(max(tip[0], x+2), x+W-2)), (y+h/2 if tip[0] < x or tip[0] > x+W else y if tip[1] < y else y+h); s.line([tip, a], .18); s.arrow(tip, a)
        s.e.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{W:.2f}" height="{h}" fill="#fff" stroke="#000" stroke-width=".3"/>'); u = x
        for c in cells[:-1]: u += c; s.line([(u, y), (u, y+h)], .25)
        cx, cy = x+4, y+h/2; L = lambda *p, **k: s.line([(cx+a, cy+b) for a, b in p], .35, **k)
        circ = lambda r: s.e.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r}" fill="none" stroke="#000" stroke-width=".35"/>')
        if kind == 'position': circ(1.5); L((-2.4, 0), (2.4, 0)); L((0, -2.4), (0, 2.4))
        elif kind == 'flatness': L((-2.6, 1.3), (-1.1, -1.3), (2.6, -1.3), (1.1, 1.3), close=True)
        elif kind == 'perpendicularity': L((-2.4, 1.8), (2.4, 1.8)); L((0, 1.8), (0, -2.2))
        elif kind == 'parallelism': L((-2, 2), (0, -2)); L((.6, 2), (2.6, -2))
        elif kind == 'cylindricity': circ(1.25); L((-2.7, 1.9), (-.4, -2.1)); L((.4, 2.1), (2.7, -1.9))
        elif kind == 'profile': s.e.append(f'<path d="M{cx-2.4:.2f},{cy+1.2:.2f} A2.4,2.4 0 0 1 {cx+2.4:.2f},{cy+1.2:.2f} Z" fill="none" stroke="#000" stroke-width=".35"/>')
        u = x+8
        for c, t in zip(cells[1:], (tol, *datums)): s.text(u+c/2, y+h/2+1.55, t, halo=False); u += c
    def title(s, x, y, t): s.text(x, y, t, bold=True)
    def save(s):
        name, material, printed, scale, number = s.t; b = Sheet('', '', '', '', '', 0)
        b.line([(5, 5), (292, 5), (292, 205), (5, 205)], .5, close=True); x, y = 172, 178
        b.line([(x, 205), (x, y), (292, y)], .5); [b.line([(x, v), (292, v)], .2) for v in (y+9, y+18)]; b.line([(262, y), (262, y+9)], .2); b.line([(232, y+18), (232, 205)], .2)
        b.text(x+2, y+6.2, name, 'start', 4.8, True); b.text(277, y+6.2, 'ROOK', size=4.8, bold=True)
        b.text(x+2, y+15, f'{material}. {printed}', 'start'); b.text(x+2, y+24.3, f'Scale {scale}  mm', 'start'); b.text(262, y+24.3, f'Sheet {number} of 8', size=FS)
        b.text(8, 196, 'Limits are what the printed part must measure.', 'start'); b.text(8, 202, 'ASME Y14.5. Boxed sizes are basic (exact).', 'start')
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 297 210" width="1188" height="840" font-family="Consolas, Menlo, \'DejaVu Sans Mono\', monospace">'
               '<defs><pattern id="h" width="1.8" height="1.8" patternTransform="rotate(45)" patternUnits="userSpaceOnUse"><line x1="0" y1="0" x2="0" y2="1.8" stroke="#555" stroke-width=".18"/></pattern></defs>'
               '<rect width="297" height="210" fill="#fff"/>'+''.join(s.e+b.e)+'</svg>')
        OUT.mkdir(parents=True, exist_ok=True); (OUT/f'{s.key}.svg').write_text(svg, encoding='utf8'); stamp(OUT/f'{s.key}.svg')

class View:
    "a view looking along d with up upwards, scaled, its middle at the page point mid. cut = (point, normal towards the viewer): section"
    def __init__(v, sheet, shape, d, up, scale, mid, cut=None, hidden=False):
        d, up = Vector(*d), Vector(*up); v.r, v.u, v.k = d.cross(up), up, scale; faces = []
        if cut is not None:
            p, n = Vector(*cut[0]), Vector(*cut[1]); shape = shape - Plane(origin=p, z_dir=n)*Pos(0, 0, 250)*Box(500, 500, 500)
            shape = Compound(children=shape.solids())
            faces = [f for f in shape.faces() if f.geom_type == GeomType.PLANE and abs(abs(f.normal_at().dot(n))-1) < 1e-3 and abs((f.center()-p).dot(n)) < 1e-3]
        vis, hid = shape.project_to_viewport(tuple(-d*1000), tuple(up), (0, 0, 0))
        def pts(e):
            try: n = 1 if e.geom_type == GeomType.LINE else min(max(int(e.length*scale/.7), 12), 400); return [(q.X, q.Y) for q in (e.position_at(i/n) for i in range(n+1))]
            except Exception: return []                                   # an edge of no length
        bb = shape.bounding_box(); C = [Vector(x, y, z) for x in (bb.min.X, bb.max.X) for y in (bb.min.Y, bb.max.Y) for z in (bb.min.Z, bb.max.Z)]; lo, hi = [(min(c.dot(w) for c in C)-.1, max(c.dot(w) for c in C)+.1) for w in (v.r, v.u)]
        V = [q for q in map(pts, vis) if q and all(lo[0] < x < lo[1] and hi[0] < y < hi[1] for x, y in q)]; X = [x for P in V for x, _ in P]; Y = [y for P in V for _, y in P]
        v.c = (min(X)+max(X))/2, (min(Y)+max(Y))/2; v.m = mid; v.box = (mid[0]-(max(X)-min(X))*scale/2, mid[1]-(max(Y)-min(Y))*scale/2, mid[0]+(max(X)-min(X))*scale/2, mid[1]+(max(Y)-min(Y))*scale/2)
        for f in faces:
            path = ''
            for w in f.wires():
                P = []
                E = [[v(e @ (i/24)) for i in range(25)] for e in w.edges()]; P = E.pop(0)
                while E:
                    d2, i, r = min((math.dist(P[-1], q[-1 if r else 0]), i, r) for i, q in enumerate(E) for r in (False, True)); q = E.pop(i); P += q[::-1] if r else q
                path += 'M'+' L'.join(f'{x:.2f},{y:.2f}' for x, y in P)+' Z '
            sheet.e.append(f'<path d="{path}" fill="url(#h)" fill-rule="evenodd" stroke="none"/>')
        if hidden:
            for e in hid:
                if pts(e): sheet.line([v.flat(q) for q in pts(e)], .13, '1.6,1', '#999')
        for P in V: sheet.line([v.flat(q) for q in P], .35)
    def flat(v, q): return v.m[0]+v.k*(q[0]-v.c[0]), v.m[1]-v.k*(q[1]-v.c[1])
    def __call__(v, p, y=None, z=None):
        p = Vector(p, y, z) if y is not None else Vector(*p) if isinstance(p, tuple) else p
        return v.flat((p.dot(v.r), p.dot(v.u)))

def arm_sheet():
    s = Sheet('arm', 'Arm', 'PET-CF', 'Print lying on a flat', '2:1, end 4:1', 1); a = arm(); D, Ff, R = ARM_D/2, ARM_F/2, BALL; end = arm_end(); tip = end.origin-end.y_dir*D
    gw = T.code('made.py', r'p -= bow\(Pos\(0, q\+2\)\*Rectangle\(([\d.]+), 4\), a, b\)'); gz = ARM_D/2-SLIM-T.code('made.py', r'q = ARM_D/2-SLIM-([\d.]+); p -= bow')
    v = View(s, a, (-1, 0, 0), (0, 0, 1), 2, (100, 58)); w = View(s, a, (0, 0, -1), (-1, 0, 0), 2, (100, 130)); um = sum(REACH)/2-(OPEN-STOP)
    e = View(s, arm_end(um).location.inverse()*a & box(-10, 10, -10, 10, -1, 1), (0, 0, 1), (0, -1, 0), 4, (240, 66), cut=((0, 0, 0), (0, 0, -1)))
    s.title(100, 14, 'SIDE: flat face towards you'); s.title(100, 103, 'From OUTSIDE'); s.title(240, 38, 'SECTION through the groove')
    s.line([v(0, -R-3, 0), v(0, NECK, 0)]+[v(arm_end(ARM_ARC*i/40).origin) for i in range(43)], .13, '6,1.5,1,1.5'); s.line([v(0, 0, -R-3), v(0, 0, R+3)], .13, '6,1.5,1,1.5')
    s.dim(v(0, 0, 0), v(tip), 25, f'{tip.Y-.2:.1f}-{tip.Y+.2:.1f}'); s.dim(v(0, 0, 0), v(0, NECK, 0), 92, f'[{NECK:.0f}]')
    m = arm_end(ARM_ARC*.52).origin; s.leader(v(m), (v(m)[0]-16, 88), [f'[R{RHO:.1f}]'], False)
    s.leader(v(0, -R*.7, -R*.7), (46, 80), [f'S⌀{shaft(2*R)}'], False); q = arm_end(ARM_ARC*.7); q = v(q.origin-q.y_dir*D); s.fcf(q[0]+12, q[1]-19, 'profile', '0.20', ('A',), tip=q)
    s.datum(v(0, -R, 0), (v(0, -R, 0)[0]-9, 58), 'A')
    s.dim(w(-Ff+2*SLIM, tip.Y-12, 0), w(Ff, tip.Y-12, 0), w.box[2]+8, shaft(ARM_F-2*SLIM), 'v'); s.datum(w(-Ff, 42, 0), (w(0, 42, 0)[0], w(-Ff, 0, 0)[1]-9), 'B')
    s.fcf(48, w(-Ff, 0, 0)[1]-13, 'flatness', '0.10', tip=w(-Ff, 18, 0)); s.fcf(100, w(Ff, 0, 0)[1]+8, 'parallelism', '0.15', ('B',), tip=w(Ff, 34, 0))
    s.dim(e(-Ff+2*SLIM, 0, 0), e(Ff, 0, 0), 96, shaft(ARM_F-2*SLIM), where=e(0, 0, 0)[0]+30); s.leader(e(-D*.55, -D*.83, 0), (212, 48), [f'⌀{shaft(2*D-2*SLIM)}'], False)
    s.leader(e(ARM_ID/2*.7, -ARM_ID/2*.7, 0), (262, 46), [f'⌀{bore_(ARM_ID)}'])
    s.leader(e(0, gz, 0), (238, 114), ['Groove for the', 'stop screw', f'{gw:.1f} wide, floor', f'{shaft(gz)} from', 'the middle'])
    s.text(112, 158, 'Ball flats and shaft flats are one surface.', 'start'); s.text(112, 165, 'Lying on a table it touches everywhere.', 'start'); s.save()

def socket_sheet():
    s = Sheet('socket', 'Hinge halves (2 of each)', 'PET-CF', 'Flat face on the bed', '4:1, 3:1', 2); p = socket(); face = T.C['half_face']; r = BALL+PAD; top = SOCK_T
    hw = ARM_F/2+T.code('made.py', r'q = ARM_F/2\+([\d.]+)'); ho = T.code('made.py', r'cyl\(s\*SOCK_X, 0, -1, 40, ([\d.]+)\)')
    v = View(s, p, (0, 0, 1), (0, 1, 0), 4, (88, 82)); e = View(s, p, (-1, 0, 0), (0, 0, -1), 4, (232, 82), cut=((0, 0, 0), (1, 0, 0)))
    s.title(88, 18, 'INNER HALF, mating face'); s.title(232, 18, 'SECTION through the pocket')
    for x in (-SOCK_X, SOCK_X): s.line([v(x, -4, face), v(x, 4, face)], .13, '6,1.5,1,1.5')
    s.line([v(-SOCK_X-4, 0, face), v(SOCK_X+4, 0, face)], .13, '6,1.5,1,1.5')
    s.dim(v(-SOCK_X, 0, face), v(SOCK_X, 0, face), 36, f'[{2*SOCK_X:.1f}]')
    s.dim(v(hw, -SOCK_H+.3, face), v(-hw, -SOCK_H+.3, face), 115, bore_(2*hw))
    s.dim(v(SOCK_W, -2, face), v(-SOCK_W, -2, face), 127, shaft(2*SOCK_W))
    s.leader(v(SOCK_X, ho/2*.9, face), (43, 47), [f'2x ⌀{bore_(ho)}'], False)
    s.fcf(13, 52, 'position', '⌀0.30', ('A',))
    s.datum(e(0, SOCK_H-.4, face), (e(0, SOCK_H, 0)[0], 40), 'A'); s.fcf(e(0, 0, 0)[0]+8, 28, 'flatness', '0.05', tip=e(0, -SOCK_H+.8, face))
    c = e(0, 0, 0); a = e(0, r*.72, r*.69); s.line([c, a], .18); s.arrow(a, c); s.line([(c[0]-3, c[1]), (c[0]+3, c[1])], .2); s.line([(c[0], c[1]-3), (c[0], c[1]+3)], .2)
    s.leader(a, (a[0]-8, 130), [f'SR{r-.1:.2f}-{r:.2f}'], False)
    s.dim(e(0, -SOCK_H+.6, face), e(0, -SOCK_H+1.6, top), 191, shaft(top-face), 'v')
    s.dim(e(0, 0, 0), e(0, SOCK_H-.4, face), 268, f'[{face:.2f}]', 'v', where=62)
    f = View(s, socket_nose(), (0, 1, 0), (0, 0, 1), 3, (66, 166)); s.title(66, 139, 'OUTER HALF with its nose, from above'); s.dim(f(SOCK_W-1, 0, face), f(SOCK_W-1, 0, EAR_T), f.box[2]+6, shaft(EAR_T-face), 'v'); n = SLOT_W/2-.15; s.dim(f(-n, 0, 8.5), f(n, 0, 8.5), 147, shaft(2*n)); s.text(66, 187, 'All other sizes as on the inner half.', size=3.6)
    s.text(160, 152, 'Ball centre lies outside the part,', 'start'); s.text(160, 159, f'so two halves leave a {2*face:.1f} gap.', 'start')
    s.text(160, 166, f'Soft pads {shaft(PAD)} thick fill the pocket.', 'start'); s.save()

def shoulder_sheet():
    s = Sheet('shoulder', 'Shoulder', 'PET-CF', 'Print standing on its mouth', '1.5, 2.5, 2:1', 3); world = band.shoulder(); D, Ff = (ARM_D+2*SLIDE)/2, (ARM_F+2*SLIDE)/2; SL = band.SLOT; h = SL[1]+T.C['slot_more']; W, H = 2*(RAIL_Y+RAIL[0]/2), RAIL[1]
    p = band.arc_at(0).location.inverse()*world; v = View(s, p, (-1, 0, 0), (0, -1, 0), 1.5, (76, 62), cut=((0, 0, 0), (1, 0, 0))); e = View(s, p & box(-11, 11, -11, 11, -5, 14), (0, 0, 1), (0, -1, 0), 2.5, (212, 58))
    q = band.arc_at(END-GRIP/2).location.inverse()*world; x = View(s, q, (0, 0, 1), (0, -1, 0), 2.5, (76, 152), cut=((0, 0, 0), (0, 0, -1)))
    r = band.arc_at(END).location.inverse()*world; t = View(s, r & box(-30, 30, -10, 10, -4, 3), (0, 0, -1), (0, -1, 0), 2, (222, 134))
    s.title(76, 14, 'SECTION along the arm hole'); s.title(212, 20, 'MOUTH of the arm hole'); s.title(76, 116, 'SECTION across the slots for the steel'); s.title(222, 112, 'END that meets the mesh')
    m = band.arc_at(24).origin; P = [v(band.arc_at(0).to_local_coords(band.arc_at(k).origin)) for k in np.linspace(-4, END+3, 40)]; s.line(P, .13, '6,1.5,1,1.5'); s.leader(P[16], (P[16][0]-4, 98), [f'[R{band.RHO:.1f}]'], False)
    top = band.arc_at(0).to_local_coords(band.arc_at(band.OPEN).origin); s.dim(v(0, 0, 0), v(0, top.Y, top.Z), 24, f'{top.Z-.2:.1f}-{top.Z+.2:.1f}')
    s.leader(e(0, -D*.98, 0), (238, 27), [f'⌀{bore_(2*D)}']); s.dim(e(-Ff, D*.3, 0), e(Ff, D*.3, 0), 92, bore_(2*Ff)); s.fcf(241, 33, 'profile', '0.20'); s.datum((262.4, 36.2), (274, 36.2), 'A')
    s.dim(x(-RAIL_Y-SL[0]/2, h/2-IN, 0), x(-RAIL_Y+SL[0]/2, h/2-IN, 0), 178, bore_(SL[0])); s.dim(x(-RAIL_Y, -h/2-IN, 0), x(RAIL_Y, -h/2-IN, 0), 128, f'[{2*RAIL_Y:.2f}]')
    s.dim(x(RAIL_Y+SL[0]/2-.2, -h/2-IN, 0), x(RAIL_Y+SL[0]/2-.2, h/2-IN, 0), x.box[2]+6, bore_(h), 'v', where=x(0, 0, 0)[1]+9); s.fcf(12, 185, 'profile', '0.20', ('A',), tip=x(-RAIL_Y-SL[0]/4, h/2-IN, 0)); s.text(44, 189.5, 'both slots', 'start')
    s.dim(t(-W/2, H/2-.6, 0), t(W/2, H/2-.6, 0), 152, shaft(W)); s.dim(t(-W/2+1, -H/2, 0), t(-W/2+1, H/2, 0), t.box[0]-5, shaft(H), 'v', where=t(0, 0, 0)[1]-9)
    s.text(176, 163, f'Groove {T.C["groove"]:.1f} deep, slots {GRIP:.1f} deep.', 'start'); s.text(176, 170, 'The mesh ends with the same outline.', 'start'); s.save()

def steel_sheet():
    s = Sheet('steel', 'Steel strip (2 the same)', 'Hard spring steel', 'Bend with the roller tool', '1:1, 1.6:1', 4); L, (w, t) = band.LEN-2*(END-GRIP), STEEL; n0 = sum(KEY)/2-(END-GRIP); (nl, nd) = NOTCH
    p = Box(L, w, t); p = fillet([e for e in p.edges() if abs(e.length-t) < .01], 1.2); p -= [Pos(k*(L/2-n0), -w/2, 0)*Box(nl, 2*nd, 4) for k in (1, -1)]
    a = L/BEND_R; o = lambda r, g: (r*math.sin(g), 0, r*math.cos(g)); r = Solid.extrude(Face(Wire([Edge.make_three_point_arc(o(BEND_R+t/2, -a/2), o(BEND_R+t/2, 0), o(BEND_R+t/2, a/2)), Edge.make_line(o(BEND_R+t/2, a/2), o(BEND_R-t/2, a/2)), Edge.make_three_point_arc(o(BEND_R-t/2, a/2), o(BEND_R-t/2, 0), o(BEND_R-t/2, -a/2)), Edge.make_line(o(BEND_R-t/2, -a/2), o(BEND_R+t/2, -a/2))])), Vector(0, w, 0))
    v = View(s, r, (0, 1, 0), (0, 0, 1), 1, (110, 58)); f = View(s, p, (0, 0, -1), (0, 1, 0), 1.6, (140, 128))
    s.title(110, 14, 'BENT, lying free on its edge'); s.title(140, 104, 'FLAT, before bending')
    c = v(0, 0, 0); g = v(*o(BEND_R-t/2, -.35)); s.line([c, g], .18); s.arrow(g, c); s.line([(c[0]-3, c[1]), (c[0]+3, c[1])], .2); s.line([(c[0], c[1]-3), (c[0], c[1]+3)], .2); s.label(c[0]-16, c[1]-14, f'[R{BEND_R-t/2:.1f}]')
    s.fcf(196, 30, 'profile', '1.0', tip=v(*o(BEND_R+t/2, .5))); s.text(196, 46, 'Hold it against the printed gauge.', 'start'); s.text(196, 53, 'Thickness 0.77-0.83', 'start')
    s.dim(f(-L/2, -w/2, 0), f(L/2, -w/2, 0), 152, f'{L-.1:.1f}-{L+.5:.1f}'); s.dim(f(L/2-3, -w/2, 0), f(L/2-3, w/2, 0), f.box[2]+7, f'{w-.1:.2f}-{w+.1:.2f}', 'v', where=f(0, 0, 0)[1]-10)
    s.dim(f(-L/2, w/2-1, 0), f(-L/2+n0, w/2-1, 0), 114, f'{n0-.3:.1f}-{n0+.3:.1f}', where=f(-L/2, 0, 0)[0]+36)
    s.dim(f(L/2-n0-nl/2, -w/2, 0), f(L/2-n0+nl/2, -w/2, 0), 164, f'{nl-.3:.1f}-{nl+.3:.1f}', where=f(L/2, 0, 0)[0]-32); s.leader(f(-L/2+n0+nl/2, -w/2+nd, 0), (f(-L/2, 0, 0)[0]+26, 170), [f'2x notch {nd-.3:.1f}-{nd+.3:.1f} deep'])
    s.text(8, 184, 'Round all edges. A sharp strip cuts.', 'start'); s.save()

def baffle_sheet():
    s = Sheet('baffle', 'Baffle', 'ASA or PETG', 'Flat side on the bed', '1.25:1', 5); p = baffle(); k = 1.25
    h = T.C['bore_hole']; cs = 2*T.code('made.py', r'Pos\(x, y, \.85\) \* Cone\(([\d.]+), [\d.]+, [\d.]+\)\)?, cyl') if False else 2*T.code('made.py', r'Pos\(x, y, \.85\) \* Cone\(([\d.]+),')
    dd = T.code('made.py', r'p -= cyl\(0, DR_Y, Z_SEAT, 60, DR_D\+([\d.]+)\)')
    v = View(s, p, (0, 0, 1), (0, 1, 0), k, (72, 92)); e = View(s, p, (-1, 0, 0), (0, 1, 0), .8, (222, 66), cut=((0, 0, 0), (1, 0, 0)))
    s.title(72, 14, 'SIDE OF THE CUSHION'); s.title(212, 14, 'SECTION at the middle')
    rows = []
    for i, d in enumerate(SCREWS):
        x, y = boss_at(d); q = v(x, y, 0); rows.append((i+1, -x, y)); sg = 1 if q[0] > 72 else -1
        s.text(q[0]+sg*10, q[1]+1.5, str(i+1), bold=True); s.line([(q[0]+sg*3, q[1]), (q[0]+sg*7.5, q[1])], .13)
    s.text(134, 45, 'Hole   X      Y', 'start')
    for i, x, y in rows: s.label(137, 46+7.4*i, str(i), 'middle'); s.label(143, 46+7.4*i, f'[{x:.2f}]', 'start'); s.label(162, 46+7.4*i, f'[{y:.2f}]', 'start')
    s.text(134, 100, '6x countersunk', 'start'); s.text(134, 107, f'⌀{bore_(h)} thru', 'start'); s.text(134, 114, f'sink ⌀{bore_(cs)}', 'start')
    s.fcf(134, 119, 'position', '⌀0.30', ('A', 'B'))
    c = v(0, DR_Y, Z_SEAT); s.leader((c[0]+k*(DR_D+dd)/2*.71, c[1]+k*(DR_D+dd)/2*.71), (110, 172), [f'⌀{bore_(DR_D+dd)}', 'driver seat'])
    s.datum((122, 181.5), (122, 190), 'B')
    z = lambda zz, y: e(0, y, zz)
    s.datum(z(PLATE, -36), (z(PLATE, 0)[0]-16, z(0, -36)[1]), 'A'); s.fcf(z(PLATE, 0)[0]-36, 30, 'flatness', '0.15', tip=z(PLATE, 40))
    s.dim(z(0, -46), z(PLATE, -46), e.box[3]+9, shaft(PLATE))
    m = MAG_AT[1]; q = p & box(-6, 6, m-5.2, m+4.4, -1, 5); c = View(s, q, (-1, 0, 0), (0, 0, -1), 5, (238, 146), cut=((0, 0, 0), (1, 0, 0))); s.title(238, 122, 'POCKET for a magnet'); f = lambda y, zz: c(0, y, zz); d = MAG_HOLE[0]
    s.dim(f(m-d/2, 1), f(m+d/2, 1), 171, f'⌀{bore_(d)}', where=f(m, 0)[0]+34); s.dim(f(m+d/2, 0), f(m+d/2, MAG_IN), c.box[0]-6, f'{MAG_IN-.05:.2f}-{MAG_IN+.1:.2f}', 'v', where=f(m, 0)[1]-7)
    s.fcf(134, 142, 'position', '⌀0.50', ('A', 'B')); s.text(134, 159, f'{len(MAG_DEG)}x, three ribs inside', 'start'); s.text(134, 166, f'leave a circle ⌀{bore_(MAG_HOLE[1])}', 'start')
    s.save()

def shell_sheet():
    s = Sheet('shell_right', 'Shell, right', 'ASA or ASA-GF', 'Open side on the bed', '1.1:1', 6); p = shell('R'); k = 1.1
    seat_d = T.C['head_recess']
    v = View(s, p & box(-60, 60, -60, 60, Z_FACE-3, 60), (0, 0, -1), (0, 1, 0), k, (86, 88)); oa, ob, on = dome_at(Z_SIDE); s.line([v(*se(oa, ob, on, i*3), Z_FACE) for i in range(121)], .35); e = View(s, p, (-1, 0, 0), (0, 0, 1), k, (225, 56), cut=((0, 0, 0), (1, 0, 0)))
    b = View(s, p & box(-60, 60, -60, -25, -10, 60), (0, 1, 0), (0, 0, 1), k, (225, 134))
    s.title(86, 14, 'OUTER SIDE'); s.title(225, 17, 'SECTION at the middle'); s.title(225, 101, 'BOTTOM: the buttons')
    s.dim(v(-FA, 0, Z_FACE), v(FA, 0, Z_FACE), 158, bore_(2*FA)); s.dim(v(0, FB, Z_FACE), v(0, -FB, Z_FACE), 35.5, bore_(2*FB), 'v')
    s.fcf(14, 165, 'profile', '0.30', ('A',)); s.text(48, 169.5, 'recess wall', 'start'); s.line([v(-FA*.8, -FB*.68, Z_FACE), (22, 165)], .18); s.arrow(v(-FA*.8, -FB*.68, Z_FACE), (22, 165))
    ledge = Z_FACE-FACE_T
    s.datum(e(0, -28, PLATE), (e(0, -28, 0)[0], e(0, 0, PLATE)[1]+10), 'A'); s.fcf(e(0, 8, 0)[0], e(0, 0, PLATE)[1]+6, 'flatness', '0.15', tip=e(0, 45, PLATE))
    s.dim(e(0, -FB*.96, PLATE), e(0, -FB+.5, ledge), e.box[0]-8, shaft(ledge-PLATE), 'v')
    d = BTN_AT[270]; q = b(d.origin)
    for a in SEATS['R']:
        o = BTN_AT[a].origin; s.line([(b(o)[0], b(o)[1]-11), (b(o)[0], b(o)[1]+11)], .13, '6,1.5,1,1.5')
    s.leader((b(BTN_AT[SEATS['R'][0]].origin)[0]-2, q[1]+6.3), (172, 168), [f'3x ⌀{bore_(BTN_HOLE)} hole', f'⌀{bore_(seat_d)} seat'], False)
    s.text(188, 162, 'Buttons', 'start'); s.label(207, 162, f'[{BTN_DEG:.0f}°]', 'start'); s.text(220, 162, 'apart round the cup', 'start')
    for i, t in enumerate(('6x insert holes', f'⌀{bore_(INS)}', 'from face A,', 'same X, Y as', 'the baffle')): s.text(136, 92+7*i, t, 'start')
    s.fcf(136, 124, 'position', '⌀0.30', ('A',))
    s.text(136, 140, 'Hinge posts', 'start'); s.label(137, 148, f'[{2*SOCK_X:.1f}]', 'start'); s.text(153, 148, 'apart', 'start'); s.save()

def face_sheet():
    s = Sheet('outer_plate_right', 'Outer plate, right', 'ASA or ASA-GF', 'Outer face on the bed', '1.5:1, 2.5:1', 7); p = face('R'); c = T.C; k = 1.5
    a, b = FA-c['recess_gap'], FB-c['recess_gap']; under = Z_FACE-FACE_T; top = Z_PCB+BT_T+c['post_off']; H = HOLES['R']; hx = max(x for x, _ in H); y1 = max(y for _, y in H); y2 = min(y for _, y in H); pd, ph = c['post_d'], c['post_hole']
    v = View(s, p, (0, 0, 1), (0, 1, 0), k, (84, 94)); e = View(s, p, (0, -1, 0), (0, 0, 1), 2.5, (217, 84), cut=((0, y1, 0), (0, 1, 0)))
    s.title(84, 14, 'INSIDE, with the four posts'); s.title(217, 48, 'SECTION through two posts')
    for x, y in H: q = v(x, y, top); s.line([(q[0]-7, q[1]), (q[0]+7, q[1])], .13, '4,1,1,1'); s.line([(q[0], q[1]-7), (q[0], q[1]+7)], .13, '4,1,1,1')
    s.dim(v(hx, y1, top), v(-hx, y1, top), v(0, y1, top)[1]+11, f'[{2*hx:.1f}]')
    s.dim(v(hx, y1, top), v(hx, y2, top), v(hx, 0, 0)[0]+11, f'[{y1-y2:.2f}]', 'v', where=v(0, -3, 0)[1])
    s.dim(v(a, 0, under), v(-a, 0, under), 172, shaft(2*a)); s.dim(v(a*.3, b, under), v(a*.3, -b, under), 37, shaft(2*b), 'v')
    s.fcf(122, 150, 'profile', '0.30', ('A',), tip=v(-a*.83, -b*.66, under))
    z = lambda x, zz: e(x, y1, zz)
    s.dim(z(hx-pd/2, top), z(hx+pd/2, top), z(0, top)[1]+10, shaft(pd))
    s.leader(z(-hx+ph/2, top+.4), (z(-hx, 0)[0]-8, 122), [f'4x ⌀{bore_(ph)}'], False)
    s.fcf(z(-hx, 0)[0]-32, 127, 'position', '⌀0.30', ('A',))
    s.dim(z(hx+pd/2, top), z(a-1, under), z(a, 0)[0]+7, shaft(under-top), 'v', where=e.box[3]+8)
    s.datum(z(-6, under), (z(-6, 0)[0], 100), 'A'); s.fcf(z(2, 0)[0], 62, 'flatness', '0.15', tip=z(8, under) if False else z(6, Z_FACE+PROUD))
    s.dim(z(-a+1, under), z(-a+1, Z_FACE+PROUD), z(-a, 0)[0]-7, shaft(FACE_T+PROUD), 'v', where=e.box[1]-8)
    s.text(150, 150, '', 'start'); s.text(122, 162, 'Holes match the circuit board.', 'start'); s.save()

def clamp_sheet():
    s = Sheet('clamp', 'Speaker clamp ring', 'PET-CF', 'Flat on the bed', '2:1', 8); p = clamp(); od = 51.2; idn = 45.8
    od, idn = T.code('made.py', r'p = cyl\(0, DR_Y, z, z\+CLAMP, ([\d.]+)\)'), T.code('made.py', r'p -= \[cyl\(0, DR_Y, 0, 60, ([\d.]+)\)')
    v = View(s, p, (0, 0, -1), (0, 1, 0), 2, (105, 100)); c = v(0, DR_Y, 0); s.title(105, 20, 'TOP')
    at = lambda r, a: (c[0]+2*r*math.cos(math.radians(a)), c[1]-2*r*math.sin(math.radians(a)))
    s.leader(at(od/2, 160), (40, 45), [f'⌀{shaft(od)}'], False); s.leader(at(idn/2, 200), (40, 150), [f'⌀{bore_(idn)}'], False)
    q = at((od+idn)/4, 62); s.line([(q[0]+.4, q[1]-.8), (136, 36.4)], .18); s.e.append(f'<circle cx="{q[0]:.2f}" cy="{q[1]:.2f}" r=".8"/>'); s.fcf(130, 30, 'flatness', '0.15'); s.datum((150.1, 33.2), (160, 33.2), 'A'); s.text(166, 34.7, 'both faces', 'start')
    for i, t in enumerate((f'4x ⌀{bore_(3.4)} thru', f'on radius {DR_D/2+3.8:.1f} (basic)', f'at {", ".join(str(a) for a in DRV_DEG)} deg', f'thickness {shaft(CLAMP)}')): s.text(192, 80+8*i, t, 'start')
    s.fcf(192, 115, 'position', '⌀0.40', ('A',)); s.save()

SHEETS = dict(clamp=clamp_sheet, arm=arm_sheet, socket=socket_sheet, shoulder=shoulder_sheet, steel=steel_sheet, baffle=baffle_sheet, shell_right=shell_sheet, outer_plate_right=face_sheet)
BROWSERS = (r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe', r'C:\Program Files\Google\Chrome\Application\chrome.exe')
def png(name):
    "a picture to check the sheet by eye, in cad/out"
    exe = next(b for b in BROWSERS if pathlib.Path(b).exists()); out = HERE/f'out/t_gdt_{name}.png'
    subprocess.run([exe, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--window-size=1188,840', f'--screenshot={out}', (OUT/f'{name}.svg').as_uri()], capture_output=True, timeout=60)

if __name__ == '__main__':
    for n in [a for a in sys.argv[1:] if not a.startswith('--')] or SHEETS:
        SHEETS[n]()
        if '--png' in sys.argv: png(n)
        print(n, flush=True)
