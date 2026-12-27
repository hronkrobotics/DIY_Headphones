"""Small helpers on top of build123d."""
import math, numpy as np
from build123d import *
from params import *

def se(a, b, n, deg):
    "point of a superellipse in this direction"
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    r = (abs(c/a)**n + abs(s/b)**n)**(-1/n)
    return r*c, r*s
def ring(a, b, n, z=0, k=48):
    return Wire([Edge.make_spline([Vector(*se(a, b, n, -90+360*i/k), z) for i in range(k)], periodic=True)])
def loft_z(rows): return Solid.loft([ring(a, b, n, z) for z, a, b, n in rows])
def closed_mesh(s, f, *sizes):
    "write the shape as STL. The first of these tolerances that gives a closed surface is used"
    import trimesh
    for tol, ang in sizes:
        export_stl(s, str(f), tolerance=tol, angular_tolerance=ang); m = trimesh.load(f); m.merge_vertices()
        if m.is_watertight: break
    return m
def slab(a, b, z0, z1, n=N): return Solid.extrude(Face(ring(a, b, n, z0)), Vector(0, 0, z1-z0))
def box(x0, x1, y0, y1, z0, z1): return Pos((x0+x1)/2, (y0+y1)/2, (z0+z1)/2) * Box(x1-x0, y1-y0, z1-z0)
def cyl(x, y, z0, z1, d): return Pos(x, y, (z0+z1)/2) * Cylinder(d/2, z1-z0)
def rod(p, v, l, d, back=0):
    "cylinder from p along v"
    v = Vector(*v).normalized(); p = Vector(*p) - v*back
    return Plane(origin=p, z_dir=v) * Pos(0, 0, (l+back)/2) * Cylinder(d/2, l+back)
def flat_round(d, f): return Circle(d/2) & Rectangle(f, d+2)                 # a circle with two flat sides
def hexrod(p, v, l, af):
    v = Vector(*v).normalized()
    return Plane(origin=Vector(*p), z_dir=v) * extrude(RegularPolygon(af/2, 6, major_radius=False), l)

P, Q, SX, SY = 3.6, 2.0, 1.0, .55                 # how round the dome is, how fast it narrows in x and y
EDGE = ((Z_LIP, 2.7), (-2.05, 1.95), (-1.3, 1.3), (0, .85), (PLATE, .38), (5.6, .1), (Z_SIDE, 0.))   # the side bulges a little
def dome_at(z, off=0.):
    "half sizes and squareness of the cup at a height; off = distance inwards"
    if z <= Z_SIDE: d = float(np.interp(z, [e[0] for e in EDGE], [e[1] for e in EDGE])); return A-off-d, B-off-d, N
    f = (z-Z_SIDE)/(Z_TOP-1.22*off-Z_SIDE); r = (1-f**Q)**(1/P); return (A-off)*r**SX, (B-off)*r**SY, N+.5*(1-r)
def dome(z0, z1, off=0.):
    zs = [e[0] for e in EDGE if z0+.05 < e[0] < min(z1, Z_SIDE)-.05]+[z for z in (11, 14.5, 18, 21.5, 25, 28.5, 31.5, 34, 36.2, 38.2) if z0+.6 < z < z1-.6]
    return loft_z([(z, *dome_at(z, off)) for z in [z0]+zs+[z1]])
def side(deg, z=Z_BTN, off=0.):
    "point on the cup's side wall in this direction and the unit vector pointing in"
    a, b, n = dome_at(z, off); x, y = se(a, b, n, deg)
    gx, gy = math.copysign(abs(x/a)**(n-1)/a, x), math.copysign(abs(y/b)**(n-1)/b, y); g = math.hypot(gx, gy)
    return (x, y), (-gx/g, -gy/g)
def frame(deg, z, depth=0.):
    "plane on the side wall: x along the wall, y towards the face, z pointing in"
    (x, y), v = side(deg, z); return Plane(origin=(x+v[0]*depth, y+v[1]*depth, z), x_dir=(-v[1], v[0], 0), z_dir=(v[0], v[1], 0))
def stroke(P, w): "a line of constant width with round ends"; r = [Pos(*p)*Circle(w/2) for p in P]; return r+[Plane.XY*Pos((a[0]+b[0])/2, (a[1]+b[1])/2)*Rot(0, 0, math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])))*Rectangle(math.dist(a, b), w) for a, b in zip(P, P[1:])]
def letter(c, h):
    "the letters of the name as lines, h high"
    arc = lambda x, y, r, a, b, n=9: [(x+r*math.cos(math.radians(a+(b-a)*i/n)), y+r*math.sin(math.radians(a+(b-a)*i/n))) for i in range(n+1)]; k = h/10
    P = dict(R=[[(0, 0), (0, 10), (3, 10)]+arc(3, 7.4, 2.6, 90, -90)+[(0, 4.8)], [(3, 4.8), (5.6, 0)]], O=[arc(3.2, 6.8, 3.2, 0, 180)+arc(3.2, 3.2, 3.2, 180, 360)+[(6.4, 6.8)]], K=[[(0, 0), (0, 10)], [(5.6, 10), (0, 4.2)], [(2, 6.2), (5.8, 0)]], L=[[(0, 10), (0, 0), (4.8, 0)]])[c]
    return [[(x*k, y*k) for x, y in q] for q in P]
def logo(h=4.):
    "ROOK. A band over the two O's makes them a pair of headphones. Centre of the letters at the origin"
    k = h/10; x = 0; L = []
    for c, w in (('R', 5.6), ('O', 6.4), ('O', 6.4), ('K', 5.8)): L += [[(a+x, b) for a, b in q] for q in letter(c, h)]; x += (w+3.4)*k
    m, r = (5.6+3.4+6.4+1.7)*k, 4.9*k; L.append([(m+r*math.cos(math.radians(a)), 10*k+(1.75+3.1*math.sin(math.radians(a)))*k) for a in np.linspace(0, 180, 15)]); W = x-3.4*k; return [q for P in L for q in stroke([(a-W/2, b-h/2) for a, b in P], 1.7*k)]
def carve(plane, sketch, depth, up=6.):
    "the strokes as solids to cut away. They are joined first, many small cuts one after another can go wrong"
    s = sketch[0]
    for q in sketch[1:]: s = s+q
    return [plane*Pos(0, 0, -depth)*extrude(f, depth+up) for f in s.faces()]
