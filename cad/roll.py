"""How a hard spring steel strip bends between three rollers: how far the screw has to go, what radius stays, how hard it pushes.   python cad/roll.py
Side view of the printed bending tool: two rollers below the strip at x = -a and a, the middle roller presses from above. The strip runs to the right.
Steel: elastic up to its yield strength, then it flows at that stress. Each cross-section bends most under the middle roller and springs back behind it."""
import json, math, pathlib, numpy as np
from scipy.optimize import least_squares, brentq
from params import *
SPAN, ROLL = 30.0, 11.0                                                       # half the distance of the lower rollers, radius of a 608 bearing
PITCH, MARKS = 1.25, 12                                                        # one turn of the M8 screw, marks on its knob
W, T = STEEL; EI = STEEL_E*W*T**3/12; Q = ROLL+T/2
def curved(M, sy):
    "curvature of a straight strip under a growing moment"
    ky, My = 2*sy/(STEEL_E*T), sy*W*T*T/6; m = np.minimum(M/My, 1.4999); return np.where(m <= 1, m*ky, ky/np.sqrt(np.maximum(3-2*m, 1e-9)))
def leg(k_of_M, th, F, S, n=160, pull=0.):
    "strip from an outer roller to the middle one. th = its slope there, F = force of the roller, S = length. Returns points, slopes, moment and curvature at the end"
    ds = S/n; x, y, a = -math.sin(th)*Q, math.cos(th)*Q, th; P = [(x, y)]; A = [a]; x0, y0 = x, y; c, s = math.cos(th), math.sin(th); k = 0.
    for i in range(n):
        xm, ym = x+ds/2*math.cos(a+k*ds/4), y+ds/2*math.sin(a+k*ds/4); M = F*((xm-x0)*c+(ym-y0)*s)+pull*(-(xm-x0)*s+(ym-y0)*c); k = float(k_of_M(M)); m = a+k*ds/2; x += ds*math.cos(m); y += ds*math.sin(m); a += k*ds; P.append((x, y)); A.append(a)
    M = F*((x-x0)*c+(y-y0)*s)+pull*(-(x-x0)*s+(y-y0)*c); return np.array(P), np.array(A), M
def roll(depth, sy, start=None):
    "the strip with the middle roller this much lower than where it touches a straight strip"
    h = 2*ROLL+T-depth; My = sy*W*T*T/6; F0 = 1.3*My/SPAN
    def shape(u):
        thL, FL, SL, thR, FR, SR, pull, FM = u*scale; PL, AL, ML = leg(lambda M: curved(max(M, 0), sy), thL, FL, SL); PL = PL+[-SPAN, 0]; kM = float(curved(ML, sy))
        PR, AR, MR = leg(lambda M: kM-(ML-M)/EI, thR, FR, SR, pull=pull); PR = PR*[-1, 1]+[SPAN, 0]; return PL, AL, ML, PR, -AR, MR, kM            # the right half is worked out mirrored
    def err(u):
        thL, FL, SL, thR, FR, SR, pull, FM = u*scale; PL, AL, ML, PR, AR, MR, kM = shape(u); a = AL[-1]; mid = PL[-1]+Q*np.array([-math.sin(a), math.cos(a)])
        f = FL*np.array([-math.sin(thL), math.cos(thL)])+FR*np.array([math.sin(thR), math.cos(thR)])+pull*np.array([math.cos(thR), -math.sin(thR)])+FM*np.array([math.sin(a), -math.cos(a)])
        return np.r_[mid-[0, h], PR[-1]-PL[-1], (AR[-1]-a)*20, (MR-ML)/My*10, f/F0*5]
    scale = np.array([1, F0, SPAN, 1, F0, SPAN, F0, 2*F0]); u = np.array([-.35, 1, 1.0, -.45, 1, 1.0, .1, 1]) if start is None else start
    q = least_squares(err, u, x_scale='jac', xtol=1e-10, ftol=1e-12, max_nfev=200); thL, FL, SL, thR, FR, SR, pull, FM = q.x*scale; PL, AL, ML, PR, AR, MR, kM = shape(q.x); k = kM-ML/EI
    m = np.linspace(0, ML, 2000); work = np.trapezoid(m, curved(m, sy))-ML**2/2/EI                          # energy that stays in each mm of the strip. The pull has to supply exactly that
    return dict(ok=bool(q.cost < 1e-5), work=work, u=q.x, depth=depth, tight=1/kM, radius=1/k if k > 1e-5 else 1e5, push=FM, side=max(FL, FR), pull=pull, thL=thL, thR=thR, PL=PL, PR=PR, M=ML)
def depth_for(radius, sy, lo=7.5, hi=12.5):
    "how far the screw has to go for this radius"
    last = {}
    def f(d): r = roll(d, sy, last.get('u')); last['u'] = r['u'] if r['ok'] else None; assert r['ok'], (d, sy); return 1/r['radius']-1/radius
    return brentq(f, lo, hi, xtol=.005)
if __name__ == '__main__':
    out = {}
    for sy in (1000, 1250, 1500):
        d = depth_for(BEND_R, sy); r, s = roll(d, sy), roll(d+PITCH/MARKS, sy); first = roll(6*PITCH, sy)
        out[sy] = dict(turns=round(d/PITCH, 1), mm=round(d, 2), screw_N=round(r['push']), pull_N=round(r['pull']), energy_N=round(r['work']), tightest=round(r['tight'], 1), radius_after_6_turns=round(first['radius']), one_mark_mm=round(r['radius']-s['radius'], 1)); print(sy, 'MPa', out[sy])
    (pathlib.Path(__file__).parent/'out/roll.json').write_text(json.dumps(out, indent=1))
