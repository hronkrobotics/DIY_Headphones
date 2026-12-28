"""The printed tool that bends the two strips of spring steel for the headband, and the gauge that shows when the curve is right.
Tool frame: x along the strip, y to the back, z up. The strip runs over two rollers, a third one is pressed on it from above with a screw.
Bought: three 608 bearings, four M8 x 40 hex bolts and four nuts: three are the axles of the rollers, the fourth presses."""
from shapes import *
from roll import SPAN, ROLL, PITCH, MARKS, roll, depth_for
W, T = STEEL
PIECE = 240.0                                                                 # bend a piece of this length, then cut the strip out of its middle: the first and last 30 mm stay straight
BW = 3.5                                                                     # half the width of a bearing, which is the roller
GAP_Y, CHEEK = W/2+.3, 12.0                                                  # from the middle to the inner face of a side wall, its thickness
OUTER = GAP_Y+CHEEK
EDGE_X = 45.0                                                                # half length of the side walls
TOUCH = 2*ROLL+T                                                             # height of the middle roller when it touches a straight strip
OPEN, LOW = TOUCH+3.0, TOUCH-12.5                                            # its highest and lowest place
LEG, BRIDGE, SLOT = 7.0, (12.0, 22.0), 10.0                                  # yoke: length of its legs below the axle, its bridge above it, half width
TOP0 = OPEN+BRIDGE[1]+.5; NUT0 = TOP0+2.0; TOP = NUT0+7.0+8.0                 # window, nut and top of the body
BASE = (-20.2, -12.2)
AF, HEAD, NUT = 13.0, 5.3, 6.5                                               # M8: across flats, height of head and nut
def hexagon(af): return RegularPolygon(af/2, 6, major_radius=False)
def across(x, z, y0, y1, d): return Pos(x, (y0+y1)/2, z)*Rot(90, 0, 0)*Cylinder(d/2, y1-y0)
def front(sketch, y0, y1): return Pos(0, y1, 0)*Rot(90, 0, 0)*extrude(sketch, y1-y0)             # a sketch in x and z, from y0 to y1
def body():
    "one piece, printed the way it stands. No supports"
    a, b = EDGE_X, 19.0
    side_ = make_face(Polyline((b, TOP), (-b, TOP), (-b, 52))+Spline((-b, 52), (-a, 25), tangents=[(0, -1), (0, -1)])+Polyline((-a, 25), (-a, BASE[0]+1), (a, BASE[0]+1), (a, 25))+Spline((a, 25), (b, 52), tangents=[(0, 1), (0, 1)])+Line((b, 52), (b, TOP)))
    p = front(side_, -OUTER, OUTER); e = [q for q in p.edges() if abs(abs(q.center().X)-b) < .1 and abs(q.center().Z-TOP) < .1 and abs(q.center().Y) < .1]; p = fillet(e, 5)
    p -= box(-80, 80, -GAP_Y, GAP_Y, BASE[1], TOP0)                                                                     # room for the strip and the rollers, open to both ends
    foot = Pos(0, 0, (BASE[0]+BASE[1])/2)*Box(134, 46, BASE[1]-BASE[0]); foot = fillet(foot.edges().filter_by(Axis.Z), 9); foot = chamfer([q for q in foot.edges() if abs(q.center().Z-BASE[1]) < .01], 1.2); p += foot
    s = SLOT+.2; z0 = LOW-LEG-.5; w = make_face(Polyline((-s, z0), (s, z0), (s, TOP0-3), (s-3, TOP0), (-s+3, TOP0), (-s, TOP0-3), close=True)); p -= front(w, -30, 30)                                # window for the yoke
    for k in (1, -1):
        for q in (1, -1): p += across(k*SPAN, 0, *sorted((q*(GAP_Y+.5), q*(BW+.05))), 12)                                                                  # these rings touch only the inner ring of a bearing
        p -= across(k*SPAN, 0, -30, 30, 8.3); p -= Pos(k*SPAN, OUTER-3+5, 0)*Rot(90, 0, 0)*Pos(0, 0, -5)*extrude(Rot(0, 0, 30)*hexagon(AF+.35), 10) & box(-80, 80, OUTER-3, 60, -30, 30)       # the heads of the bolts sit in the back
        p -= Pos(k*56, 0, -16)*Cylinder(2.75, 20)
    p -= box(-AF/2-.15, AF/2+.15, 0, 30, NUT0, NUT0+7) + Pos(0, 0, NUT0)*extrude(Rot(0, 0, 30)*hexagon(AF+.3), 7); p -= Pos(0, 0, TOP)*Cylinder(4.25, 60) & box(-30, 30, -30, 30, NUT0-3, TOP+9)
    for c in carve(Plane(origin=(0, -OUTER, NUT0+5), x_dir=(1, 0, 0), z_dir=(0, -1, 0)), logo(6), .6, 3): p -= c
    return p
def yoke():
    "carries the middle roller. Frame: its axle at the origin"
    s, o = SLOT, OUTER-.2; p = box(-s, s, -o, o, -LEG, BRIDGE[1]) - box(-s-1, s+1, -GAP_Y, GAP_Y, -LEG-1, BRIDGE[0]); e = [q for q in p.edges() if abs(q.center().Z-BRIDGE[1]) < .01 and abs(abs(q.center().X)-s) < .01]; p = chamfer(e, 3.2)
    for q in (1, -1): p += across(0, 0, *sorted((q*(GAP_Y+.5), q*(BW+.05))), 12)
    return p - across(0, 0, -30, 30, 8.2) - Pos(0, 0, BRIDGE[1])*Cylinder(4.6, 2.4)
def knob():
    "sits on the head of the screw. Twelve notches, like the hours of a clock"
    d, h = 42.0, 11.0; p = Pos(0, 0, h/2)*Cylinder(d/2, h); e = [q for q in p.edges() if q.length > 100]; p = chamfer(e, 1.2)
    for i in range(MARKS): p -= Pos(*[(d/2+2.2)*f(2*math.pi*i/MARKS+math.pi/MARKS) for f in (math.cos, math.sin)], h/2)*Cylinder(4.6, h+2)
    p -= Pos(0, 0, -.01)*extrude(hexagon(AF+.12), HEAD+.3); p -= Pos(0, 0, h)*(Pos(d/2-5.5, 0, 0)*Cylinder(1.9, 1.6)+Pos(d/2-10.5, 0, 0)*Box(8, 1.6, 1.6)); return p
# --- gauge ----------------------------------------------------------------------------------------------
END_S, NOTCH_S, HIGH = FREE+GRIP, FREE+END-sum(KEY)/2, 5.5                    # half length of a strip, from its middle to a notch, height of the walls
SPREAD, PLAY = 3.0, .7                                     # half length of the strip, tolerance of its radius, from the middle of the strip to the walls of the slot
def free(r, s, off=0.):
    "point on the finished strip: s along it from its middle, off = to the outside"
    a = s/r; return (r+off)*math.sin(a), (r+off)*math.cos(a)-r
def ribbon(r, o0, o1, s0=-END_S, s1=END_S, n=81): K = np.linspace(s0, s1, n); A, B = [free(r, s, o0) for s in K], [free(r, s, o1) for s in K]; return make_face(Polyline(*A, *B[::-1], close=True))
def gauge():
    "flat plate with a curved slot: a strip with the right curve drops in by itself. Its walls end where the strip is cut, the gaps show the two notches. The lower edge has the radius of the strip's inside"
    hi, lo = BEND_R+SPREAD, BEND_R-SPREAD; rim = [free(hi, s, PLAY+2+2.5) for s in np.linspace(-END_S, END_S, 61)]; r = BEND_R-T/2; w = 40.; zc = -33.+math.sqrt(r*r-w*w); low = [(r*math.sin(a), zc-r*math.cos(a)) for a in np.linspace(math.asin(w/r), -math.asin(w/r), 41)]
    p = extrude(make_face(Polyline(*rim, *low, close=True)), 2.4); up = ribbon(hi, PLAY, PLAY+2.0)-[ribbon(hi, PLAY-1, PLAY+4, *sorted((k*(NOTCH_S-NOTCH[0]/2), k*(NOTCH_S+NOTCH[0]/2))), 5) for k in (1, -1)]; dn = ribbon(lo, -PLAY-2.0, -PLAY)
    return p + Pos(0, 0, 2.3)*extrude(up, HIGH) + Pos(0, 0, 2.3)*extrude(dn, HIGH) - Pos(0, -40, 0)*Cylinder(2.5, 20)
# --- bought parts, simplified ------------------------------------------------------------------------------
def tubes(r1, r0, h): return Cylinder(r1, h)-Cylinder(r0, h+1)
def bearing(): return dict(steel=tubes(11, 9.5, 2*BW)+tubes(6.0, 4, 2*BW), black=tubes(9.5, 6.0, 2*BW-.7))
def thread(l, d=7.9, pitch=PITCH):
    "a shank with grooves like a thread, from z = 0 down"
    n = int(l/pitch); r, c = d/2, .62; P = [(0, 0), (r, 0)]+[q for i in range(n) for q in ((r, -i*pitch-.12), (r-c, -i*pitch-pitch/2), (r, -(i+1)*pitch+.12))]+[(r, -l+.8), (r-.9, -l), (0, -l)]; return revolve(Plane.XZ*make_face(Polyline(*P, close=True)), Axis.Z)
def bolt(l=40): h = extrude(hexagon(AF), HEAD) & Pos(0, 0, HEAD/2)*Cylinder(AF*.56, HEAD); return h+thread(l)
def nut(): return (extrude(hexagon(AF), NUT) & Pos(0, 0, NUT/2)*Cylinder(AF*.56, NUT))-Pos(0, 0, NUT/2)*Cylinder(3.9, NUT+1)
def strip_in_tool(sy=1250., front=150.):
    "the strip at the end of the last pass: line in x and z, and the height of the middle roller"
    d = depth_for(BEND_R, sy); r = roll(d, sy); PL, PR = r['PL'], r['PR'][::-1]; t = np.array([math.cos(r['thL']), math.sin(r['thL'])]); P = [PL[0]-t*q for q in np.linspace(PIECE-front-SPAN, 3, 14)]+list(PL[::8])+list(PR[8::8]); a = -r['thR']; l = np.linalg.norm(np.diff(PR, axis=0), axis=1).sum(); q = PR[-1]; m = 24; ds = (front-SPAN-l)/m
    for _ in range(m): q = q+ds*np.array([math.cos(a+ds/2/BEND_R), math.sin(a+ds/2/BEND_R)]); a += ds/BEND_R; P.append(q)
    for s in np.linspace(3, SPAN, 6): P.append(q+s*np.array([math.cos(a), math.sin(a)]))
    return np.array(P), TOUCH-d
def bent(P):
    "solid strip along a line in x and z"
    t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); n = np.stack([-t[:, 1], t[:, 0]], 1); A, B = ([Vector(float(x), -W/2, float(z)) for x, z in P+k*T/2*n] for k in (1, -1))
    w = Wire([Edge.make_spline(A), Edge.make_line(A[-1], B[-1]), Edge.make_spline(B[::-1]), Edge.make_line(B[0], A[0])]); s = Solid.extrude(Face(w), Vector(0, W, 0)); return s if s.volume > 0 else -s
def finished():
    "the finished strip, lying in the gauge"
    P = np.array([free(BEND_R, s) for s in np.linspace(-END_S, END_S, 61)]); p = Rot(-90, 0, 0)*bent(P); z = p.bounding_box().min.Z; p = Pos(0, 0, 2.4-z)*p
    for k in (1, -1): x, y = free(BEND_R, k*NOTCH_S); p -= Pos(x, y, 2.4+W)*Rot(0, 0, -math.degrees(k*NOTCH_S/BEND_R))*Box(NOTCH[0], 4, 2*NOTCH[1])
    return p
def tool():
    "every piece of the tool in its place: (name, material, solid)"
    P, h = strip_in_tool(); L = [('tool_body', 'tool', body()), ('tool_yoke', 'tool2', Pos(0, 0, h)*yoke())]; tip = h+BRIDGE[1]-1.2; L.append(('tool_knob', 'tool2', Pos(0, 0, tip+40-.01)*Rot(0, 0, 25)*knob())); L.append(('screw', 'steel', Pos(0, 0, tip+40)*Rot(0, 0, 25)*bolt())); L.append(('screw_nut', 'steel', Pos(0, 0, NUT0+.4)*Rot(0, 0, 30)*nut()))
    for n, x, z in (('a', -SPAN, 0), ('b', SPAN, 0), ('m', 0, h)):
        L += [(f'bearing_{n}', m, Pos(x, 0, z)*Rot(90, 0, 0)*s) for m, s in bearing().items()]
        back = OUTER-3 if n != 'm' else OUTER-.2; L.append((f'bolt_{n}', 'steel', Pos(x, back, z)*Rot(-90, 0, 0)*Rot(0, 0, 30)*bolt())); L.append((f'nut_{n}', 'steel', Pos(x, -OUTER+(.2 if n == 'm' else 0), z)*Rot(90, 0, 0)*Rot(0, 0, 30)*nut()))
    return L+[('strip', 'brushed', bent(P))]
def table():
    "the tool with a strip in it, and in front of it the gauge with a finished strip"
    g = Pos(4, -104, BASE[0]); return tool()+[('gauge', 'tool2', g*gauge()), ('finished', 'brushed', g*finished())]
if __name__ == '__main__':
    import time, itertools; t = time.time(); print('touch', TOUCH, 'open', OPEN, 'low', LOW, 'top', TOP)
    for f in (body, yoke, knob, gauge, finished): s = f(); b = s.bounding_box(); print(f'{f.__name__:9s}', [round(q.volume/1000, 2) for q in s.solids()], 'cm3', 'valid' if s.is_valid else 'BROKEN', 'size', [round(v, 1) for v in b.size], round(time.time()-t, 1), 's')
    L = tool(); print('strip', L[-1][2].is_valid, round(L[-1][2].volume/W/T, 1), 'mm long'); bad = 0
    for (a, _, p), (b, _, q) in itertools.combinations(L, 2):
        if a[-1] == b[-1] and {a[:4], b[:4]} == {'bolt', 'nut_'} or {a, b} == {'screw', 'screw_nut'}: continue
        x, y = p.bounding_box(), q.bounding_box()
        if any(getattr(x.max, c) <= getattr(y.min, c)+.01 or getattr(y.max, c) <= getattr(x.min, c)+.01 for c in 'XYZ'): continue
        r = p & q; v = sum(s.volume for s in (r.solids() if hasattr(r, 'solids') else r)) if r else 0
        if v > .3: bad += 1; print(f'  {a} / {b}: {v:.1f} mm3')
    r = finished() & gauge(); print(bad, 'clashes in the tool, strip in the gauge:', round(sum(s.volume for s in (r.solids() if hasattr(r, 'solids') else r)) if r else 0, 2), 'mm3', round(time.time()-t, 1), 's')
