"""Headband. World frame: x to the right ear, y to the front, z up, ears at the origin.
Distances s run along the steel and are counted from the lower end of the right shoulder. The middle line is the middle of the soft edges of the mesh, the steel lies IN further outside."""
from shapes import *
from fit import REST, REACH, HALF, RHO, S2
XB = GAP/2+CU_T+CU_BOSS                                              # cup plane when nobody wears it
LEN = 2*HALF
_S = np.linspace(-40, LEN+40, 8001); _Q = [REST.at(HALF-q) for q in _S]; _A = np.array([a for _, a in _Q]); _X, _Z = np.array([p-IN*np.array([math.sin(a), math.cos(a)]) for p, a in _Q]).T
def at(s): return np.array([np.interp(s, _S, _X), 0, np.interp(s, _S, _Z)])
def tangent(s): a = np.interp(s, _S, _A); return np.array([-math.cos(a), 0, math.sin(a)])
def arc_at(s):
    "like station(), but the arc of the right shoulder simply goes on: for cuts that reach a little further than the shoulder"
    a = REST.a1+(END-s)/ARC_R; return Plane(origin=(REST.centre[0]+RHO*math.sin(a), 0, REST.centre[1]+RHO*math.cos(a)), x_dir=(0, 1, 0), z_dir=(-math.cos(a), 0, math.sin(a)))
def solid(p): q = [s if s.volume > 0 else -s for s in p.solids()]; return q[0] if len(q) == 1 else Compound(children=q)
def arc(face, s0, s1):
    "a section swept along the arc of the right shoulder. Its x points to the front, its y to the head"
    return solid(revolve(arc_at(s1)*face, Axis((REST.centre[0], 0, REST.centre[1]), (0, 1, 0)), math.degrees((s1-s0)/ARC_R)))
def ring_piece(face, s0, s1):
    "a section swept along the free part between the shoulders, which is one arc when nobody wears the headphones"
    q = station(s1); o = at(HALF); return solid(revolve(Plane(origin=q.origin, x_dir=(0, 1, 0), z_dir=q.z_dir)*face, Axis((0, 0, float(o[2])-BEND_R+IN), (0, 1, 0)), math.degrees((s1-s0)/BEND_R)))
def station(s): return Plane(origin=Vector(*at(s)), x_dir=Vector(0, 1, 0), z_dir=Vector(*tangent(s)))    # local y points to the head
def arm_y(s, s0=22., s1=53.): t = min(1, max(0, (s-s0)/(s1-s0))); return RAIL_Y*t*t*(3-2*t)
def skin(rows, k=32): return Solid.loft([ring(w/2, t/2, n, 0, k).moved(station(s)*Pos(0, off)) for s, w, t, n, off in rows])
def strap(s0, s1, y0, y1, h, off=0., line=None):
    "a piece that follows the middle line from s0 to s1: from y0 to y1 across, h thick (a number or a function of s). off moves it towards the head"
    K = np.linspace(s0, s1, max(6, int((s1-s0)/(2.5 if callable(h) else 4))+2)); H = [h(s) if callable(h) else h for s in K]; P = [(line or station)(s) for s in K]; up, lo = ([q.origin+q.y_dir*(off+k*t/2)+Vector(0, y0, 0) for q, t in zip(P, H)] for k in (-1, 1))
    r = Solid.extrude(Face(Wire([Edge.make_spline(up), Edge.make_line(up[-1], lo[-1]), Edge.make_spline(lo[::-1]), Edge.make_line(lo[0], up[0])])), Vector(0, y1-y0, 0)); return r if r.volume > 0 else -r
def bore(s0, s1, d, f): return arc(flat_round(d, f), s0, s1)            # along the arm, flat in front and at the back
WEB, ARM, BAR, BARW = 2.9, 4.8, 6.7, 6.6                              # half thickness of the web, of the two branches where they start, half thickness and half width of the barrel around the arm
SEAM = .3                                                             # small bevel on both sides of the seam between shoulder and mesh
def soft(t): t = min(1, max(0, t)); return t*t*(3-2*t)
def web(s): return WEB-(WEB-RAIL[1]/2)*soft((s-42)/(END-42))          # gets thinner until it is as thick as the edges of the mesh
IN_, OUT_ = 17.0, 12.5                                                # the barrel runs out over this length: on the side of the head, outside
def sink(s, run=IN_): return (BAR-web(s))*soft((s-49.5)/run)          # it runs out softly into the web
def branch(s): "half width and half height of a branch: round where it leaves the barrel, as flat as the edge of the mesh where the steel comes out"; u = soft((s-38)/(END-38)); return ARM+(RAIL[0]/2-ARM)*u, ARM-(ARM-RAIL[1]/2)*u
def nose(k=0.):
    "a quarter of the strap's outline: from the middle of an edge around its corner to the outermost point. It leaves the flat outside at 45 degrees, so the mesh prints without support. k: this much smaller all around"
    W, t, a, b, m, c = RAIL_Y+RAIL[0]/2-k, RAIL[1]/2-k, .7-k, 1.2-k, .15, math.sqrt(.5); x0, y1 = W-(a*c+m+b*(1-c)), t-(a*(1-c)+m+b*c); at_ = lambda x, y, r, g: (x+r*math.cos(math.radians(g)), y+r*math.sin(math.radians(g)))
    return [(float(x), t) for x in np.linspace(RAIL_Y, x0, 5)]+[at_(x0, t-a, a, g) for g in (67.5, 45)]+[at_(W-b, y1, b, g) for g in (45, 30, 15, 0)]+[(W, y1/2), (W, 0.)]
def along_(P, T): P = np.array(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return np.c_[np.interp(np.array(T)*L[-1], L, P[:, 0]), np.interp(np.array(T)*L[-1], L, P[:, 1])]
_N = np.array(nose()); _T = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_N, axis=0), axis=1))]; _T /= _T[-1]
def outline(s, run=IN_):
    "cross-section of a shoulder: the barrel for the arm in the middle, two branches for the steel, a web between them. Returns the points of one quarter: barrel, web, branch"
    y, d, (W, a), w0 = arm_y(s), sink(s, run), branch(s), web(s); tip = max(BARW, y+W); e0 = math.sqrt(1-(w0/BAR)**2); foot = BARW*e0*(1-.42*soft((s-49.5)/(run-1))); w = soft((s-47.5)/8); q1 = W*math.sqrt(max(0, 1-(w0/a)**2))
    def barrel(x):
        "an ellipse, which turns into a low bump without a kink where the arm ends"
        if s <= 47.5: return BAR*math.sqrt(max(0, 1-(x/BARW)**2))
        u = min(1, x/foot); return w0+(BAR-d-w0)*((1-w)*(BAR*math.sqrt(1-(u*e0)**2)-w0)/(BAR-w0)+w*(1-u*u)**1.5)
    def h(x): return max(barrel(x), a*math.sqrt(max(0, 1-((x-y)/W)**2)), w0 if x < y else 0)
    if y-q1 > foot+.05: v = y-q1                                                                           # where the web meets the branch
    elif y > 4.6: g = np.linspace(0, tip-.4, 900); H = np.array([h(x) for x in g]); m = (g > 2) & (g < y); v = g[m][np.argmin(H[m])]     # where the barrel meets the branch
    else: v = BARW*math.sin(math.radians(46))+max(0, s-24)*.08
    b = max(2.6, min(foot if y-q1 > foot+.05 else 9, v-.9)); K = np.linspace(1, 0, 200)
    if y > 5.2: a0 = math.atan2(h(v)/a, (v-y)/W); arm = [(y+W*math.cos(q), a*math.sin(q)) for q in a0*K]        # the branch's own ellipse
    else: arm = [(tip*math.cos(q), h(tip*math.cos(q))) for q in math.acos(min(1, v/tip))*K[:-1]]+[(tip, 0.)]
    arm = along_(arm, _T); u = soft((s-44)/(END-44)); arm = (1-u)*arm+u*np.c_[y+(_N[:, 0]-RAIL_Y)*W/(RAIL[0]/2), _N[:, 1]*a/(RAIL[1]/2)]; arm[-1, 1] = 0; v, t = arm[0]           # and turns into the outline of the mesh's edge
    return [(x, h(x)) for x in np.linspace(0, b, 6)], [(b, h(b)), ((b+v)/2, h((b+v)/2) if u == 0 else w0+(t-w0)/4), (v, t)], [tuple(q) for q in arm]
def section(s, less=0., k=0.):
    "closed outline from eight curves, so every ridge of the shoulder is a real edge. less: a little smaller, k: the very end, bevelled by this much"
    q = station(s); (bar, web_, arm), (low, wel, _) = outline(s), outline(s, OUT_); f = 1-less/BAR; V = lambda x, y: q.origin+q.x_dir*float(x*f)+q.y_dir*float(y*f); up = lambda P, sx=1, sy=1: [V(sx*x, sy*y) for x, y in P]
    if k: arm = nose(k); bar, web_, low, wel = ([(x, arm[0][1]) for x, _ in P] for P in (bar, web_, low, wel))
    both = lambda P: [(-x, y) for x, y in P[:0:-1]]+P; arm = arm+[(x, -y) for x, y in arm[-2::-1]]; E = [up(both(bar)), up(web_), up(arm), up(wel, 1, -1)[::-1], up([(-x, y) for x, y in both(low)], 1, -1), up(wel, -1, -1), up(arm, -1, -1), up(web_, -1, 1)[::-1]]
    return Wire([Edge.make_spline(e) for e in E])
def through(wires):
    "loft with evenly spaced parameters. The default setting overshoots badly with this many sections"
    from nanocct.BRepOffsetAPI import BRepOffsetAPI_ThruSections
    from nanocct.Approx import Approx_ParametrizationType
    b = BRepOffsetAPI_ThruSections(True, False, 1e-4); b.CheckCompatibility(False); b.SetParType(Approx_ParametrizationType.Approx_IsoParametric)
    for w in wires: b.AddWire(w.wrapped)
    b.Build(); return Solid(b.Shape())
BOSS, LID, POST, LID_E = 58.5, 1.1, .6, 65.2                          # behind the hole for the arm begins a pocket for the wires: screw of its lid, underside of the lid, top of the post for the screw, end of the lid. From there the shoulder is closed all around
def room(s): return arm_y(s)-5.9                                      # half width of the pocket
def on(s, y=0., off=0.): "plane that lies on the band: x to the front, z to the head"; q = station(s); return Plane(origin=q.origin+Vector(0, y, 0)+q.y_dir*off, x_dir=(0, 1, 0), z_dir=q.y_dir)
def blank(): return through([section(s) for s in np.linspace(1.5, END-SEAM, 34)])
def vee(h, w):
    "a wedge at the seam that points into the shoulder. The mesh has it, the shoulder has the groove for it, so both ends centre themselves"
    return Solid.extrude(Face(Wire.make_polygon([Vector(-w, y, z) for y, z in ((h, .3), (h, 0), (0, -h), (-h, 0), (-h, .3))])), Vector(2*w, 0, 0))
def shoulder():
    p = blank()
    for (a, la), (b, lb) in (((0, .8), (.3, .35)), ((.3, .35), (1.5, 0))): p += Solid.loft([section(a, la), section(b, lb)], ruled=True)          # rounded mouth, still flat enough to stand on when it is printed
    p += Solid.loft([section(END-SEAM), section(END, k=SEAM)], ruled=True)
    p += on(5.5)*Pos(0, 0, BAR-.4)*Cone(5.4, 3.1, 2.6)                                                          # low round pad, so that the set screw has enough thread
    pocket = skin([(s, 2*room(s), 10.3-.2*u, 9, 3.85+.205*u) for s, u in ((OPEN, 0), (54, 0), (56, 0), (58, 0), (60, .5), (62.5, 1), (LID_E, 1))]) - on(BOSS)*Pos(0, 0, (POST-3)/2)*Cylinder(3.5, POST+3) - strap(BOSS, LID_E+1, -3.5, 3.5, POST+3, (POST-3)/2)       # here the wires part, two to each side. The post in the middle holds the lid
    cut = [pocket, lid_block(), bore(-4, OPEN+.01, ARM_D+2*SLIDE, ARM_F+2*SLIDE), bore(-4, .3, ARM_D+2*SLIDE+.5, ARM_F+2*SLIDE+.5), on(BOSS)*Pos(0, 0, (POST-2.2)/2)*Cylinder(1.3, POST+2.4), on(5.5, 0, 3)*Pos(0, 0, 4)*Cylinder(1.25, 8), station(END+.01)*vee(1.0, 10)]
    for q in (1, -1):
        w = lambda a, b: (q*a, q*b) if q > 0 else (q*b, q*a)
        cut += [strap(END-GRIP-.3, END+2, *w(RAIL_Y-SLOT[0]/2, RAIL_Y+SLOT[0]/2), SLOT[1]+.05, -IN, arc_at)]                    # slot for the end of the steel
        cut += [strap(END-2.5, END+.5, *w(RAIL_Y-SLOT[0]/2, RAIL_Y+SLOT[0]/2), lambda s: SLOT[1]+.05+.3*soft((s-END+2.5)/2.5), -IN, arc_at)]          # its mouth is a little wider, so the steel never presses on the thin edge
        cut += [strap(*WAY[:2], *w(RAIL_Y-SLOT[0]/2, WAY[2]), WAY[4]-WAY[3], (WAY[3]+WAY[4])/2, arc_at), strap(WAY[0], LID_E+.2, *w(11, RAIL_Y-SLOT[0]/2+.05), WAY[4]+.8, (WAY[4]-.8)/2, arc_at), strap(*KEY_S(.1), *w(10.5, RAIL_Y-STEEL[0]/2+NOTCH[1]), 11, 4.1)]         # way of the wires over the steel, place for the ears of the lid
    for c in cut: p -= c
    return p
WAY = (KEY[1]-.4, END+2, 18.0, .4-IN, SLOT[1]/2-IN+SLOT[2]+.05)                              # way of the wires from the pocket into the mesh: from, to, how far to the side, between these depths
def lid_block(g=0., low=None):
    "space of the lid: a straight prism towards the head, so that the lid drops in without tilting. g makes it smaller all around"
    q = station(LID_S); d, t = np.array([*q.y_dir]), np.array([*q.z_dir]); o = np.array([*q.origin]); P = []
    for s in np.linspace(OPEN+g*3, LID_E-g, 14): p = at(s)+np.array([*station(s).y_dir])*LID; P.append(((p-o)@t, room(s)-g))
    e = Plane(origin=Vector(*o), x_dir=(0, 1, 0), z_dir=Vector(*d)); k = float(np.sign(np.array([*e.y_dir])@t)); out = [(x, k*u) for u, x in P]+[(-x, k*u) for u, x in P[::-1]]
    return e*Pos(0, 0, -4)*extrude(make_face(Polyline(*out, close=True)), 20) & Solid.loft([Wire.make_polygon([(station(s)*Pos(x, y, 0)).position for x, y in ((-16, LID), (16, LID), (16, 13), (-16, 13))]) for s in np.linspace(OPEN-6, END+2, 12)], ruled=True)
LID_S = 58.5                                                          # the lid goes in along the direction the band has here
def KEY_S(g=0.): return KEY[0]-g, KEY[1]+g                              # the ears of the lid lock the steel here
def cover(side):
    "lid over the wires, cut out of the shoulder's own surface, so it lies flush. One screw holds it, its two ears lock the steel"
    g = .15; b = blank(); q = [strap(*KEY_S(-g/2), *(w if w[0] < w[1] else w[::-1]), 12.4, 5.0) for w in ((k*(room(57)-1), k*(RAIL_Y-STEEL[0]/2+NOTCH[1]-.25)) for k in (1, -1))]
    lid = b & lid_block(g)
    for e in q: lid += b & e
    lid += on(BOSS)*Pos(0, 0, (POST+LID+.3)/2)*Cylinder(3.4, LID+.3-POST)               # stands on the post
    top = BAR-sink(BOSS); lid -= on(BOSS, 0, top)*Pos(0, 0, -1.15)*Cone(1.45, 3.15, 1.75); lid -= on(BOSS, 0, top)*Pos(0, 0, 2.7)*Cylinder(3.15, 6); lid -= on(BOSS)*Cylinder(1.7, 20)
    k = 4.4; L = letter(side, k); w = max(x for q in L for x, _ in q); s0 = 61.3; e = Plane(origin=on(s0).origin+Vector(0, 8, 0)+station(s0).y_dir*(web(s0)-.5), x_dir=(0, -1, 0), z_dir=station(s0).y_dir)
    for c in carve(e, [q for P in L for q in stroke([(x-w/2, y-k/2) for x, y in P], .8)], 0): lid -= c
    return lid
def cover_right(): return cover('R')
def cover_left(): return cover('L')
def set_screw():
    "M3 x 3. Its tip runs in the groove of the arm, so the arm cannot fall out"
    z = ARM_D/2-SLIM-.65; return on(5.5)*(cyl(0, 0, z, z+3, 2.95)-extrude(Pos(0, 0, z+1.55)*RegularPolygon(.75, 6, major_radius=False), 3))
def steel():
    "one of the two strips. Between the shoulders it has the radius it was bent to, the slots of the shoulders hold its ends on their arc. The ears of the two lids sit in its notches"
    K = (END-GRIP, END-GRIP/2, END, HALF, LEN-END, LEN-END+GRIP/2, LEN-END+GRIP); up, lo = ([on(s, RAIL_Y-STEEL[0]/2, o-IN).origin for s in K] for o in (-STEEL[1]/2, STEEL[1]/2)); arcs = lambda P: [Edge.make_three_point_arc(*P[i:i+3]) for i in (0, 2, 4)]
    p = solid(Solid.extrude(Face(Wire([*arcs(up), Edge.make_line(up[-1], lo[-1]), *arcs(lo[::-1]), Edge.make_line(lo[0], up[0])])), Vector(0, STEEL[0], 0)))
    p = fillet([e for e in p.edges() if abs(e.length-STEEL[1]) < .01 and abs(e.center().Y-RAIL_Y) > 3.9], 1.2); m = sum(KEY)/2
    return p-[on(s, RAIL_Y-STEEL[0]/2)*Box(2*NOTCH[1], NOTCH[0], 4) for s in (m, LEN-m)]
MW = RAIL_Y-RAIL[0]/2                                                 # half width of the mesh between its thick edges
TOP, REC = RAIL[1]/2, .12                                             # half thickness of the edges. The mesh lies this much below their outside, only in the model, so its border shows as a line
V0 = -TOP+REC+MESH_T/2                                                # level of the mesh at its border
def sag(s): u = abs(s-HALF); return (SAG-V0+u*u*(1/76-1/ARC_R)/2)*soft((FREE-SOLID-u)/26)      # the mesh hangs a little lower to the sides, so it follows the round top of a head
def dip(s, y): "how far the mesh lies below the middle line. It leaves the edges flush with their outside, and at its closed ends it is flat"; return V0+sag(s)*soft((MW-abs(y))/MW)
def wider(s): "printed flat, the mesh is this much wider on each side, so it hangs down in the middle"; f = sag(s)*np.array([soft(q) for q in np.linspace(0, 1, 60)]); return float(np.hypot(np.diff(f), MW/59).sum()-MW)
def poly(P): return Wire.make_polygon([Vector(*q) for q in P])
def rim(k=0., e=0.):
    "outline of the strap. The mesh has it from end to end, and both shoulders end with it. k: smaller all around, e: wider on each side"
    n = nose(k); up = [Vector(a+e, b) for a, b in n+[(a, -b) for a, b in n[-2::-1]]]; lo = [Vector(-v.X, -v.Y) for v in up]; return Wire([Edge.make_spline(up), Edge.make_line(up[-1], lo[0]), Edge.make_spline(lo), Edge.make_line(lo[-1], up[0])])
def gap(e=0.):
    "what is open between the thick edges. Their corners are round on the side of the head"
    x, r, c = MW+e, 1.2, 1.2*math.sqrt(.5); half = lambda q: [Edge.make_line((q*x, -9), (q*x, TOP-r)), Edge.make_three_point_arc((q*x, TOP-r), (q*(x+r-c), TOP-r+c), (q*(x+r), TOP)), Edge.make_line((q*(x+r), TOP), (q*(x+r), 9))]
    return Wire([Edge.make_line((-x, -9), (x, -9)), *half(1), Edge.make_line((x+r, 9), (-x-r, 9)), *half(-1)])
def pipe(q=1, e=0.):
    "hollow in a thick edge: below for the steel, above it for two wires"
    a, h, k = SLOT[0]/2, -IN-SLOT[1]/2, SLOT[2]; return poly([(q*(RAIL_Y+e)+x, y) for x, y in ((-a, h), (a, h), (a, h+SLOT[1]), (a-k, h+SLOT[1]+k), (-a+k, h+SLOT[1]+k), (-a, h+SLOT[1]))])
CELL, BAND_M = 6.9, 1.5                                               # pitch and width of the diagonal strands of the mesh
def holes(w, l0, l1):
    "the diamonds between the strands: four corners each as (along, across). They are cut off straight at the edges"
    r = CELL/2-BAND_M/math.sqrt(2); lim = w+.2; out = []; n = int((l1-l0)/CELL)+1; k = (l0+l1)/2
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
E0, E1 = END+SOLID, LEN-END-SOLID                                     # here the closed ends of the mesh stop
def frame_(place, sweep):
    "closed ends and thick edges in one piece, with the hollows for steel and wires. place(s): plane across the band, sweep(wire, from, to): solid with this section"
    p = sweep(rim, END+SEAM, LEN-END-SEAM); g = V0+MESH_T/2+.1; K = np.linspace(0, 1, 9); W = lambda s, d: place(s).origin+place(s).y_dir*float(d)+Vector(0, -24, 0)
    ramp = [(END+1+k*(SOLID-1.6), TOP+.4+(g-TOP-.4)*soft(k)) for k in K]; far = [(LEN-s, d) for s, d in ramp[::-1]]; run = lambda a, b, d: Edge.make_three_point_arc(W(a, d), W(HALF, d), W(b, d)) if abs((W(HALF, d)-(W(a, d)+W(b, d))/2).length) > .01 else Edge.make_line(W(a, d), W(b, d))
    side_ = [Edge.make_spline([W(*q) for q in ramp]), Edge.make_line(W(*ramp[-1]), W(E0, g)), Edge.make_line(W(E0, g), W(E0, -8)), run(E0, E1, -8), Edge.make_line(W(E1, -8), W(E1, g)), Edge.make_line(W(E1, g), W(*far[0])), Edge.make_spline([W(*q) for q in far]), Edge.make_line(W(*far[-1]), W(far[-1][0], 8)), run(far[-1][0], ramp[0][0], 8), Edge.make_line(W(ramp[0][0], 8), W(*ramp[0]))]
    over = solid(Solid.extrude(Face(Wire(side_)), Vector(0, 48, 0))); p -= sweep(gap, END+.5, LEN-END-.5) & over                       # between the edges, with a soft slope at both ends
    for a, b in ((END+.01, END+SEAM), (LEN-END-.01, LEN-END-SEAM)): p += solid(Solid.loft([place(a)*rim(SEAM), place(b)*rim()], ruled=True))
    for q in (1, -1): p -= sweep(lambda e=0.: pipe(q, e), END-1, LEN-END+1)
    w = vee(.9, 9.7); return p+place(END+.01)*w+place(LEN-END-.01)*(Rot(180, 0, 0)*w)
def mesh():
    "soft mesh that rests on the head, in one piece with two thick edges, which carry the steel and the wires. It sits between the shoulders, a little too long, so the seams stay closed"
    m = MW+.5; rows = []
    for s in np.linspace(E0-.6, LEN-E0+.6, 33):
        Y = np.linspace(-m, m, 19); up = Spline(*[(y, dip(s, y)-MESH_T/2) for y in Y]); lo = Spline(*[(y, dip(s, y)+MESH_T/2) for y in Y[::-1]]); rows.append((station(s)*make_face(up+Line(up@1, lo@0)+lo+Line(lo@1, up@0))).face())
    q = loft(rows) & box(0, 400, 0, 400, -400, 400); cut = []                                             # a quarter is enough, the rest is its mirror image
    for P in holes(MW, E0+1.4, E1-1.4):
        if min(s for s, y in P) < HALF and max(y for s, y in P) > 0: cut.append(Solid.loft([poly([(station(s)*Pos(y, dip(s, y)+o, 0)).position for s, y in P]) for o in (-2.5, 2.5)], ruled=True))
    q -= cut; q += mirror(q, Plane.YZ); return frame_(station, lambda f, a, b: ring_piece(Face(f()), a, b))+(q+mirror(q, Plane.XZ))
def mesh_flat():
    "the same mesh the way it is printed: flat, its outside on the printer. In the middle it is a little wider, so it hangs down there, and it is a little longer, so it touches both shoulders"
    l = FREE+.3; X = lambda s: (s-HALF)*l/FREE; place = lambda s: Plane(origin=(X(s), 0, TOP), x_dir=(0, 1, 0), z_dir=(1, 0, 0)); y = lambda s: MW+wider(s)
    p = frame_(place, lambda f, a, b: through([place(s)*f(e=wider(s)) for s in np.linspace(a, b, 27)])); S = np.linspace(E0-.6, LEN-E0+.6, 40)
    q = extrude(make_face(Polyline(*[(X(s), y(s)+.5) for s in S], *[(X(s), -y(s)-.5) for s in S[::-1]], close=True)), MESH_T); q -= [Pos(0, 0, -1)*extrude(make_face(Polyline(*[(X(s), v*y(s)/MW) for s, v in P], close=True)), MESH_T+2) for P in holes(MW, E0+1.4, E1-1.4)]
    return p + (q-Pos(0, 0, -.98)*Box(300, 100, 2))                                                        # 0.02 mm above the plate, so that no two faces lie in each other
def lid_screw():
    "M3 x 6, countersunk, cuts its thread into the post"
    top = BAR-sink(BOSS)-.3; p = cyl(0, 0, top-6, top, 2.95)+Pos(0, 0, top-.8)*Cone(1.45, 2.95, 1.6); return on(BOSS)*(p-extrude(Pos(0, 0, top-1.1)*RegularPolygon(1, 6, major_radius=False), 2))
