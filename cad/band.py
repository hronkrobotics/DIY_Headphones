"""Headband. World frame: x to the right ear, y to the front, z up, ears at the origin. Distances along the band are counted from the lower end of a shoulder."""
from shapes import *
XB = GAP/2+CU_T+CU_BOSS                                              # cup plane when nobody wears it
SL, CL = math.sin(math.radians(LEAN)), math.cos(math.radians(LEAN))
PIN, STEM_DIR = np.array([XB+PIN_Z, 0, PIN_Y]), np.array([-SL, 0, CL])
LEG, K1, K2 = 42.0, .66, .60                                         # straight part, roundness of the arch
def middle_line(n=2400):
    p0 = PIN+STEM_DIR*((B+SHOW-PIN_Y)/CL); p1 = p0+STEM_DIR*LEG; top = np.array([0, 0, APEX]); h = APEX-p1[2]; t = np.linspace(0, 1, n)[:, None]
    c1, c2 = p1+STEM_DIR*h/CL*K1, top+np.array([p1[0]*K2, 0, 0]); arc = (1-t)**3*p1+3*(1-t)**2*t*c1+3*(1-t)*t*t*c2+t**3*top
    half = np.vstack([p0+STEM_DIR*np.linspace(0, LEG, n//2, endpoint=False)[:, None], arc]); return np.vstack([half, (half*[-1, 1, 1])[::-1][1:]])
LINE = middle_line(); S = np.r_[0, np.cumsum(np.linalg.norm(np.diff(LINE, axis=0), axis=1))]; LEN = S[-1]
def at(s): return np.array([np.interp(s, S, LINE[:, i]) for i in range(3)]) if s >= 0 else LINE[0]+STEM_DIR*s
def tangent(s): d = at(s+.05)-at(s-.05); return d/np.linalg.norm(d)
def station(s): return Plane(origin=Vector(*at(s)), x_dir=Vector(0, 1, 0), z_dir=Vector(*tangent(s)))    # local y points to the head
def arm_y(s, s0=22., s1=54.): t = min(1, max(0, (s-s0)/(s1-s0))); return RAIL_Y*t*t*(3-2*t)
def skin(rows, k=32): return Solid.loft([ring(w/2, t/2, n, 0, k).moved(station(s)*Pos(0, off)) for s, w, t, n, off in rows])
def end_circle():
    "the middle line bends more and more tightly towards a shoulder. The end of a rail could not slide into such a pocket, so both follow the best circle there: centre (x, z) and radius"
    P = np.array([at(s) for s in np.linspace(RAIL_IN-.25, END+2, 80)])[:, [0, 2]]; c = np.linalg.lstsq(np.c_[2*P, np.ones(len(P))], (P**2).sum(1), rcond=None)[0]; return c[:2], math.sqrt(c[2]+c[0]**2+c[1]**2)
def on_circle(s):
    "like station(), on that circle"
    k = 1 if s < LEN/2 else -1; q = station(min(s, LEN-s)); c, r = end_circle(); v = np.array([q.origin.X, q.origin.Z])-c; v /= np.linalg.norm(v); o, t = c+r*v, np.array([-v[1], v[0]]); t = t if t@np.array([q.z_dir.X, q.z_dir.Z]) > 0 else -t
    return Plane(origin=(k*o[0], 0, o[1]), x_dir=(0, 1, 0), z_dir=(t[0], 0, k*t[1]))
def strap(s0, s1, y0, y1, h, off=0., line=None):
    "a piece that follows the middle line from s0 to s1: from y0 to y1 across, h thick (a number or a function of s). off moves it towards the head"
    K = np.linspace(s0, s1, max(6, int((s1-s0)/(2.5 if callable(h) else 4))+2)); H = [h(s) if callable(h) else h for s in K]; P = [(line or station)(s) for s in K]; up, lo = ([q.origin+q.y_dir*(off+k*t/2)+Vector(0, y0, 0) for q, t in zip(P, H)] for k in (-1, 1))
    r = Solid.extrude(Face(Wire([Edge.make_spline(up), Edge.make_line(up[-1], lo[-1]), Edge.make_spline(lo[::-1]), Edge.make_line(lo[0], up[0])])), Vector(0, y1-y0, 0)); return r if r.volume > 0 else -r
def bore(s0, s1, d, f): return Plane(origin=Vector(*at(0)), x_dir=(0, 1, 0), z_dir=Vector(*STEM_DIR)) * Pos(0, 0, s0) * extrude(flat_round(d, f), s1-s0)     # along the arm, flat in front and at the back
WEB, ARM, BAR, BARW = 2.9, 4.8, 6.7, 6.6                              # half thickness of the web, of the two branches where they start, half thickness and half width of the barrel around the arm
def web(s): return WEB-.35*soft((s-42)/24)                             # and gets thinner towards the rails
def sink(s): t = min(1, max(0, (s-46)/21)); return (BAR-web(s))*t*t*(3-2*t)                           # the barrel runs out softly into the web
def soft(t): t = min(1, max(0, t)); return t*t*(3-2*t)
def branch(s): "half width and half height of a branch: round where it leaves the barrel, flat where the rail comes out"; return ARM+.6*soft((s-36)/28), ARM-1.8*soft((s-36)/30)
def outline(s):
    "cross-section of a shoulder: the barrel for the arm in the middle, two branches for the rails, a web between them. Returns the points of one quarter: barrel, web, branch"
    y, d, (W, a), w0 = arm_y(s), sink(s), branch(s), web(s); tip = max(BARW, y+W); e0 = math.sqrt(1-(w0/BAR)**2); foot = BARW*e0*(1-.42*soft((s-46)/20)); w = soft((s-44)/8); q1 = W*math.sqrt(1-(w0/a)**2)
    def barrel(x):
        "an ellipse, which turns into a low bump without a kink where the arm ends"
        if s <= 44: return BAR*math.sqrt(max(0, 1-(x/BARW)**2))
        u = min(1, x/foot); return w0+(BAR-d-w0)*((1-w)*(BAR*math.sqrt(1-(u*e0)**2)-w0)/(BAR-w0)+w*(1-u*u)**1.5)
    def h(x): return max(barrel(x), a*math.sqrt(max(0, 1-((x-y)/W)**2)), w0 if x < y else 0)
    if y-q1 > foot+.05: v = y-q1                                                                           # where the web meets the branch
    elif y > 4.6: g = np.linspace(0, tip-.4, 900); H = np.array([h(x) for x in g]); m = (g > 2) & (g < y); v = g[m][np.argmin(H[m])]     # where the barrel meets the branch
    else: v = BARW*math.sin(math.radians(46))+max(0, s-24)*.08
    b = max(2.6, min(foot if y-q1 > foot+.05 else 9, v-.9)); arm = [(v, h(v))]; a0 = math.atan2(h(v)/a, (v-y)/W) if y > 5.2 else 0
    for t in np.linspace(0, 1, 8)[1:]:
        if y > 5.2: q = a0*(1-t); arm.append((y+W*math.cos(q), a*math.sin(q)))                                 # the branch's own ellipse
        else: q = math.acos(min(1, v/tip))*(1-t); x = tip*math.cos(q); arm.append((x, h(x)*(1 if x < tip-1e-6 else 0)))
    return [(x, h(x)) for x in np.linspace(0, b, 6)], [(x, h(x)) for x in (b, (b+v)/2, v)], arm
def section(s, less=0.):
    "closed outline from eight curves, so every ridge of the shoulder is a real edge"
    q = station(s); bar, web, arm = outline(s); f = 1-less/BAR; V = lambda x, y: q.origin+q.x_dir*float(x*f)+q.y_dir*float(y*f); up = lambda P, sx=1, sy=1: [V(sx*x, sy*y) for x, y in P]
    top = [(-x, y) for x, y in bar[:0:-1]]+bar; E = [up(top), up(web), up(arm+[(x, -y) for x, y in arm[-2::-1]]), up(web, 1, -1)[::-1], up([(-x, y) for x, y in top], 1, -1), up(web, -1, -1), up(arm+[(x, -y) for x, y in arm[-2::-1]], -1, -1), up(web, -1, 1)[::-1]]
    return Wire([Edge.make_spline(e) for e in E])
def through(wires):
    "loft with evenly spaced parameters. The default setting overshoots badly with this many sections"
    from nanocct.BRepOffsetAPI import BRepOffsetAPI_ThruSections
    from nanocct.Approx import Approx_ParametrizationType
    b = BRepOffsetAPI_ThruSections(True, False, 1e-4); b.CheckCompatibility(False); b.SetParType(Approx_ParametrizationType.Approx_IsoParametric)
    for w in wires: b.AddWire(w.wrapped)
    b.Build(); return Solid(b.Shape())
OPEN, BOSS, LID, POST = 48.3, 58.5, 1.1, .6                           # the pocket for the wires starts here, screw of its lid, underside of the lid, top of the post for the screw
def room(s): return arm_y(s)-5.9                                      # half width of the pocket
def on(s, y=0., off=0.): "plane that lies on the band: x to the front, z to the head"; q = station(s); return Plane(origin=q.origin+Vector(0, y, 0)+q.y_dir*off, x_dir=(0, 1, 0), z_dir=q.y_dir)
def blank(): return through([section(s) for s in np.linspace(1.5, END, 20)])
def shoulder():
    p = blank()
    for (a, la), (b, lb) in (((0, 1.4), (.45, .6)), ((.45, .6), (1.5, 0))): p += Solid.loft([section(a, la), section(b, lb)], ruled=True)          # rounded mouth
    p += on(5.5)*Pos(0, 0, BAR-.4)*Cone(5.4, 3.1, 2.6)                                                          # low round pad, so that the set screw has enough thread
    pocket = skin([(s, 2*room(s), 10.3-.45*u, 9, 3.85+.225*u) for s, u in ((OPEN, 0), (50, 0), (52, 0), (54, 0), (57, 0), (60, 0), (62.5, 1), (65, 1), (68, 1))]) - on(BOSS)*Pos(0, 0, (POST-3)/2)*Cylinder(3.5, POST+3)       # here the wires part, two to each rail. The post in the middle holds the mesh and the lid
    cut = [pocket, lid_block(), bore(-4, OPEN+.01, ARM_D+2*SLIDE, ARM_F+2*SLIDE), on(BOSS)*Pos(0, 0, (POST-2.6)/2)*Cylinder(1.3, POST+2.8), on(5.5, 0, 3)*Pos(0, 0, 4)*Cylinder(1.25, 8)]
    for q in (1, -1):
        w = lambda a, b: (q*a, q*b) if q > 0 else (q*b, q*a)
        cut += [strap(RAIL_IN-.25, END+2, *w(RAIL_Y-RAIL[0]/2-.15, RAIL_Y-RAIL[0]/2+TENON+.15), RAIL[1]+.25, line=on_circle)]       # end of the rail
        cut += [strap(57., 63.5, *w(11, RAIL_Y-RAIL[0]/2+.4), 1.7), strap(*KEY_S(.1), *w(10.5, RAIL_Y-RAIL[0]/2+1.9), 11, 4.1)]         # way of the wires into the groove of the rail, place for the ears of the lid
    for c in cut: p -= c
    return p
def lid_block(g=0., low=None):
    "space of the lid: a straight prism towards the head, so that the lid drops in without tilting. g makes it smaller all around"
    q = station(LID_S); d, t = np.array([*q.y_dir]), np.array([*q.z_dir]); o = np.array([*q.origin]); P = []
    for s in np.linspace(OPEN+g*1.05, END+2, 14): p = at(s)+np.array([*station(s).y_dir])*LID; P.append(((p-o)@t, room(s)-g))
    e = Plane(origin=Vector(*o), x_dir=(0, 1, 0), z_dir=Vector(*d)); k = float(np.sign(np.array([*e.y_dir])@t)); out = [(x, k*u) for u, x in P]+[(-x, k*u) for u, x in P[::-1]]
    return e*Pos(0, 0, -4)*extrude(make_face(Polyline(*out, close=True)), 20) & Solid.loft([Wire.make_polygon([(station(s)*Pos(x, y, 0)).position for x, y in ((-16, LID), (16, LID), (16, 13), (-16, 13))]) for s in np.linspace(OPEN-6, END-1.2 if g else END+2, 12)], ruled=True)
LID_S = 55.5                                                          # the lid goes in along the direction the band has here
def KEY_S(g=0.): return 54.1-g, 56.5+g                                # the ears of the lid lock the rails here
def cover(side):
    "lid over the wires, cut out of the shoulder's own surface, so it lies flush. One screw holds it, its two ears lock the rails"
    g = .15; b = blank(); q = [strap(*KEY_S(-g/2), *(w if w[0] < w[1] else w[::-1]), 12.4, 5.0) for w in ((k*(room(55)-1), k*(RAIL_Y-RAIL[0]/2+1.75)) for k in (1, -1))]
    lid = b & lid_block(g)
    for e in q: lid += b & e
    lid += strap(62.6, END-1.2, -9.5, 9.5, LID-.85+.3, .85+(LID-.85+.3)/2) & b                                     # presses on the end of the mesh
    lid += on(BOSS)*Pos(0, 0, (POST+LID+.3)/2)*Cylinder(3.4, LID+.3-POST); lid -= bore(40, OPEN+.2, ARM_D+2*SLIDE, ARM_F+2*SLIDE)               # stands on the post, stays clear of the arm
    top = BAR-sink(BOSS); lid -= on(BOSS, 0, top)*Pos(0, 0, -1.15)*Cone(1.45, 3.15, 1.75); lid -= on(BOSS, 0, top)*Pos(0, 0, 2.7)*Cylinder(3.15, 6); lid -= on(BOSS)*Cylinder(1.7, 20)
    k = 5.0; L = letter(side, k); w = max(x for q in L for x, _ in q); s0 = 52.6; e = Plane(origin=on(s0).origin+station(s0).y_dir*(BAR-sink(s0)-.95), x_dir=(0, -1, 0), z_dir=station(s0).y_dir)
    for c in carve(e, [q for P in L for q in stroke([(x-w/2, y-k/2) for x, y in P], .95)], 0): lid -= c
    return lid
def cover_right(): return cover('R')
def cover_left(): return cover('L')
def set_screw():
    "M3 x 3. Its tip runs in the groove of the arm, so the arm cannot fall out"
    z = ARM_D/2-.65; return on(5.5)*(cyl(0, 0, z, z+3, 2.95)-extrude(Pos(0, 0, z+1.55)*RegularPolygon(.75, 6, major_radius=False), 3))
FLARE = 1.7                                                           # a rail is this much thicker where it leaves the shoulder. There it is loaded most
def flare(s): t = min(1, max(0, (min(s, LEN-s)-END)/11)); return FLARE*(1-t)**2
def rail(h=RAIL[1]):
    "one of the two printed springs. It lies on its side when printed, so the layers run along it. The groove takes two wires and the edge of the mesh"
    y0, y1 = RAIL_Y-RAIL[0]/2, RAIL_Y+RAIL[0]/2; p = strap(END+.1, LEN-END-.1, y0, y1, lambda s: h+flare(s)); L = [e for e in p.edges() if e.length > 60]; p = chamfer([e for e in L if e.center().Y > RAIL_Y], .7); p = chamfer([e for e in p.edges() if e.length > 60 and abs(e.center().Y-y0) < .01], .3)
    for a, b in ((RAIL_IN, END+1.5), (LEN-END-1.5, LEN-RAIL_IN)): p += strap(a, b, y0, y0+TENON, RAIL[1], line=on_circle)                  # its ends sit in the shoulders
    p -= strap(RAIL_IN-1, LEN-RAIL_IN+1, y0+LIP[0], y0+GROOVE[0], GROOVE[1]); p -= strap(END+1.5, LEN-END-1.5, y0-1, y0+GROOVE[0]-.6, LIP[1])
    for a, b in ((RAIL_IN-1, END+2.01), (LEN-END-2.01, LEN-RAIL_IN+1)): p -= strap(a, b, y0-1, y0+GROOVE[0]-.3, GROOVE[1]+.06)          # no lips where the wires leave the groove
    for a, b in (KEY_S(.1), [LEN-s for s in KEY_S(.1)[::-1]]): p -= strap(a, b, y0-1, y0+1.9, 6)
    l = p.bounding_box().size.X, 2*abs(at(RAIL_IN)[0]); assert abs(l[0]-l[1]) < 4, f'the rail lost its ends: {l}'
    return p
def sag(s): return SAG*soft((min(s, LEN-s)-END)/26)
CELL, BAND_M = 6.9, 1.5                                               # pitch and width of the diagonal strands of the mesh
def holes(w, l0, l1):
    "the diamonds between the strands: four corners each as (along, across). They are cut off straight at the edges"
    r = CELL/2-BAND_M/math.sqrt(2); lim = w-1.7; out = []; n = int((l1-l0)/CELL)+1; k = (l0+l1)/2
    for i in range(-n, n+1):
        for j in range(-4, 5):
            if (i+j) % 2: continue
            c = [k+i*CELL/2, j*CELL/2]; P = [(c[0]-r, c[1]), (c[0], c[1]-r), (c[0]+r, c[1]), (c[0], c[1]+r)]
            for ax, q, sg in ((0, l0, 1), (0, l1, -1), (1, -lim, 1), (1, lim, -1)):                          # cut the diamond with the four edges
                Q = []
                for a, b in zip(P, P[1:]+P[:1]):
                    da, db = sg*(a[ax]-q), sg*(b[ax]-q)
                    if da >= 0: Q.append(a)
                    if da*db < 0: t = da/(da-db); Q.append((a[0]+t*(b[0]-a[0]), a[1]+t*(b[1]-a[1])))
                P = Q
                if len(P) < 3: break
            if len(P) >= 3 and abs(sum(a[0]*b[1]-a[1]*b[0] for a, b in zip(P, P[1:]+P[:1])))/2 > 2.5: out.append(P)
    return out
MW = RAIL_Y-RAIL[0]/2-.15                                             # half width of the mesh between the rails
EDGE_ = ((MW-.4, MW+.1, 1.25), (MW-.2, MW+1.2, .95), (MW+.6, MW+1.85, 1.25))          # the edge of the mesh from the inside out: a neck between the lips of the groove, then a bead behind them
def dip(s, y): return sag(s)*.5*(1+math.cos(math.pi*min(1, abs(y)/MW)))
def mesh():
    "soft mesh that rests on the head. Its edges click into the grooves of the rails, its ends hang on the posts in the shoulders"
    rows = []
    for s in np.linspace(END, LEN-END, 29):
        Y = np.linspace(-MW, MW, 13); up = Spline(*[(y, dip(s, y)-MESH_T/2) for y in Y]); lo = Spline(*[(y, dip(s, y)+MESH_T/2) for y in Y[::-1]]); rows.append((station(s)*make_face(up+Line(up@1, lo@0)+lo+Line(lo@1, up@0))).face())
    p = loft(rows); cut = []
    for P in holes(MW, END+3.2, LEN-END-3.2): cut.append(Solid.loft([Wire.make_polygon([(station(s)*Pos(y, dip(s, y)+o, 0)).position for s, y in P]) for o in (-2.5, 2.5)], ruled=True))
    p -= cut
    for k in (1, -1):
        for a, b, t in EDGE_: p += strap(END+2.6, LEN-END-2.6, *sorted((k*a, k*b)), t)
    for k in (0, 180): t = strap(BOSS+3, END+.3, -9.6, 9.6, MESH_T) + on(BOSS)*Cylinder(5.4, MESH_T) - on(BOSS)*Cylinder(3.65, 4); p += Rot(0, 0, k)*t
    return p
def mesh_flat():
    "the same mesh the way it is printed: flat. The edges are as long as the grooves, across it is a little wider, so it hangs down in the middle"
    l = LEN/2-END; w = MW+1.0; e = l-3.2; p = box(-l, l, -w, w, 0, MESH_T); L2 = [Polyline(*P, close=True) for P in holes(w, -e, e)]; p -= [extrude(make_face(q), MESH_T) for q in L2]
    for k in (1, -1): p += [box(-l+2.6, l-2.6, *sorted((k*(a+w-MW), k*(b+w-MW))), .775-t/2, .775+t/2) for a, b, t in EDGE_]+[box(min(k*(l-.3), k*(l+END-BOSS)), max(k*(l-.3), k*(l+END-BOSS)), -9.6, 9.6, 0, MESH_T), cyl(k*(l+END-BOSS), 0, 0, MESH_T, 10.8)]
    return p - [cyl(k*(l+END-BOSS), 0, -1, 9, 7.3) for k in (1, -1)]
def lid_screw():
    "M3 x 6, countersunk, cuts its thread into the post"
    top = BAR-sink(BOSS)-.3; p = cyl(0, 0, top-6, top, 2.95)+Pos(0, 0, top-.8)*Cone(1.45, 2.95, 1.6); return on(BOSS)*(p-extrude(Pos(0, 0, top-1.1)*RegularPolygon(1, 6, major_radius=False), 2))
