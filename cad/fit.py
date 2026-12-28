"""Does it fit a head, and how hard does it press? The curve of the headband, at rest and bent open on a head.   python cad/fit.py
Seen from the front: two strips of spring steel are free in the middle, the shoulders hold their ends, and the arms slide in the shoulders. Ends, shoulders and arms lie on one arc.
Distances u run along the steel, from the middle of the band outwards. x to the side, z up, z = 0 is the ear."""
import functools, json, math, pathlib, numpy as np
from scipy.optimize import fsolve
from params import *
EI = 2*STEEL_E*STEEL[0]*STEEL[1]**3/12                                      # stiffness of both strips, N mm2
HALF = FREE+END                                                             # lower end of a shoulder
S2 = HALF-OPEN                                                              # the arms can go up to here
RHO = ARC_R-IN                                                              # radius of the arc in the middle of the arms
FOAM = CU_T+CU_BOSS-CU_WORN                                                 # from the head to the cup plane when worn
ABOVE = SAG+MESH_T/2+IN                                                     # from the top of the head to the steel
_s = np.linspace(0, FREE, 201)
class Curve:
    "one shape of the band. e = length of the arc between the top of the hole and the straight end of the arm; F = force on each cushion"
    def __init__(c, e, F=0., bend=BEND_R):
        ds = _s[1]; k = np.full_like(_s, 1/bend); c.e, c.F = e, F
        for _ in range(80):
            a = np.r_[0, np.cumsum((k[1:]+k[:-1])/2*ds)]; m = (a[1:]+a[:-1])/2; x = np.r_[0, np.cumsum(np.cos(m)*ds)]; z = -np.r_[0, np.cumsum(np.sin(m)*ds)]; A = float(a[-1])
            c.p1 = np.array([x[-1], z[-1]]); c.centre = c.p1-ARC_R*np.array([math.sin(A), math.cos(A)])
            c.a3 = A+(S2-FREE+e)/ARC_R; c.pin = c.centre+RHO*np.array([math.sin(c.a3), math.cos(c.a3)])+NECK*np.array([math.cos(c.a3), -math.sin(c.a3)])
            n = 1/bend-F*(z-c.pin[1]+PIN_Y)/EI                               # the cushion presses at ear height, and the stiff hinge passes that on
            if np.abs(n-k).max() < 1e-10: break
            k = n
        up = PIN_Y-c.pin[1]; c.k, c.a, c.a1, c.x, c.z, c.top, c.width, c.lean = k, a, A, x, z+up, float(up), float(c.pin[0]), 90-math.degrees(c.a3)
        for p in (c.p1, c.centre, c.pin): p[1] += up
        c.stress = F*c.top*STEEL[1]/2/(EI/STEEL_E)
    def at(c, u):
        "point (x, z) on the line of the steel and its direction, as an angle below the horizontal. Negative u is the left half"
        if u < 0: p, a = c.at(-u); return p*[-1, 1], -a
        if u <= FREE: return np.array([np.interp(u, _s, c.x), np.interp(u, _s, c.z)]), float(np.interp(u, _s, c.a))
        a = c.a1+(u-FREE)/ARC_R; return c.centre+ARC_R*np.array([math.sin(a), math.cos(a)]), a
@functools.lru_cache(None)
def wear(width, top=HEADS['average'][1]):
    "the band on a head: bent open until the cushions touch, arms pulled out until the mesh touches the top"
    def f(q): c = Curve(q[1], q[0]); return c.width-(width/2+FOAM+PIN_Z), c.top-(top+ABOVE)
    F, e = fsolve(f, (4.5, 75.)); return Curve(float(e), float(F))
def opened(c, more=17.):
    "force that opens the band this much more on each side, to put it on"
    return float(fsolve(lambda F: Curve(c.e, F[0]).width-c.width-more, (c.F*2,))[0])
def arm_out(e): return (e-OPEN)*RHO/ARC_R+NECK                              # from the shoulder to the middle of the ball
def data(c): F = opened(c); return dict(force_N=round(c.F, 1), arm_mm=round(arm_out(c.e), 1), arm_angle=round(c.lean, 1), radius_mm=round(1/c.k[0]), stress_MPa=round(c.stress), open_N=round(F, 1), open_MPa=round(Curve(c.e, F).stress), hinge_Nmm=round(c.F*PIN_Y))
REACH = wear(*HEADS['small']).e-.5, wear(*HEADS['large']).e+.5               # the arms slide this far
ARM_ARC = REACH[0]-.2                                                       # length of the curved part of an arm. Lengths on this arc are measured on the line of the steel
OUT, SHOW = tuple(arm_out(q) for q in REACH), arm_out(REST_E)               # shortest and longest arm between shoulder and ball, and the arm in the pictures
REST = Curve(REST_E)                                                        # as drawn: nobody wears it
if __name__ == '__main__':
    q = {n: data(wear(*h)) for n, h in {**HEADS, 'drawn': DRAWN}.items()}; [print(f'{n:8s}', v) for n, v in q.items()]
    print('at rest: GAP = %.2f, LEAN = %.2f, steel %.1f above the ear' % (2*(REST.width-PIN_Z-CU_T-CU_BOSS), REST.lean, REST.top)); d = wear(*DRAWN)
    print('arm out', [round(v, 1) for v in OUT], 'as drawn', round(SHOW, 1), 'in the hole when it is out all the way', round(OPEN-(REACH[1]-REACH[0])-.2, 1), 'length of an arm above the ball', round(NECK+ARM_ARC*RHO/ARC_R, 1))
    q['bend'] = {str(round(BEND_R+k)): round(float(fsolve(lambda F: Curve(d.e, F[0], BEND_R+k).width-d.width, (4,))[0]), 1) for k in (-4, -2, 0, 2, 4)}; print('force with the steel bent to another radius', q['bend'])
    (pathlib.Path(__file__).parent/'out/fit.json').write_text(json.dumps(q, indent=1))
