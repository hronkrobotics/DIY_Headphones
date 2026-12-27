"""Does it fit a head, and how hard does it press?   python cad/fit.py
The two printed rails are bent open step by step until the cushions touch the head, then the arms are pulled out until the mesh touches the top of the head."""
import json, pathlib, math, numpy as np
from scipy.optimize import fsolve
from params import *; import band
E = E_CF*GIVE; I = 2*(RAIL[0]*RAIL[1]**3-GROOVE[0]*GROOVE[1]**3)/12             # both rails together, without their grooves
FOAM = CU_T+CU_BOSS-CU_WORN                                               # cushion face to cup plane when worn
ABOVE = SAG+MESH_T/2                                                      # rails above the head: the mesh hangs this low
def stiff(s): return np.array([2*(RAIL[0]*(RAIL[1]+band.flare(q))**3-GROOVE[0]*GROOVE[1]**3)/12 for q in s])          # along the band: the rails are thicker at the shoulders
S0 = END                                                                  # the rails bend from here to the middle, the shoulders are stiff
s = np.linspace(0, band.LEN/2, 600); T = np.array([band.tangent(max(.1, q)) for q in s]); free = np.arctan2(-T[:, 0], T[:, 2])          # direction of the band, 0 = straight up
reach0 = (B+SHOW-PIN_Y)/band.CL                                           # hinge pin to the shoulder, average head
def shape(F, more):
    "right half of the band, bent open by force F at ear height; more = extra stem length"
    a = free.copy(); J = stiff(s)
    for _ in range(40):
        x = np.zeros_like(s); z = np.zeros_like(s); ds = np.diff(s); m = (a[1:]+a[:-1])/2; x[:-1] = np.cumsum((np.sin(m)*ds)[::-1])[::-1]; z = np.r_[0, np.cumsum(np.cos(m)*ds)]
        pin = np.array([x[0]+math.sin(a[0])*(reach0+more), z[0]-math.cos(a[0])*(reach0+more)]); arm = z-(pin[1]-PIN_Y); k = np.where(s > S0, F*arm/(E*J), 0)           # bending of the rails
        bend = np.r_[0, np.cumsum((k[1:]+k[:-1])/2*ds)]; new = free+(bend[-1]-bend); done = np.abs(new-a).max() < 1e-6; a = new
        if done: break
    return x, z, a, pin, arm
def wear(width, top):
    need = width/2+FOAM+PIN_Z; f = lambda q: ((lambda r: (r[3][0]-need, r[1][-1]-(r[3][1]-PIN_Y)-top-ABOVE))(shape(q[0], q[1])))
    F, more = fsolve(f, (4.5, 0)); x, z, a, pin, arm = shape(F, more); return dict(force_N=round(float(F), 1), arm_mm=round(float(SHOW+more), 1), stress_MPa=round(float(F*arm[-1]*RAIL[1]/2/I), 1), strain=round(float(F*arm[-1]*RAIL[1]/2/I/E*100), 2), arm_angle=round(math.degrees(a[0]), 1), hinge_Nmm=round(float(F*PIN_Y)))
def rails():
    "the three rails you can choose from: thickness and pressure on an average head"
    global I, RAIL; keep = I, RAIL; out = {}
    for k, h in RAILS.items(): I = 2*(RAIL[0]*h**3-GROOVE[0]*GROOVE[1]**3)/12; RAIL = (RAIL[0], h); out[k] = dict(mm=h, **wear(*HEADS['average']))
    I, RAIL = keep; return out
r = {n: wear(*h) for n, h in HEADS.items()}
if __name__ == '__main__':
    for k, v in r.items(): print(k, v)
    q = rails(); [print('  rail', k, v) for k, v in q.items()]; w = HEADS['average'][0]+34; m = r['average']['arm_mm']-SHOW; f = lambda x: shape(x[0], m)[3][0]-w/2-FOAM-PIN_Z; F = float(fsolve(f, (6,))[0]); print('  opened 17 mm wider on each side to put them on:', round(F, 1), 'N,', round(F*shape(F, m)[4][-1]*RAIL[1]/2/I, 1), 'MPa')
    (pathlib.Path(__file__).parent/'out/fit.json').write_text(json.dumps({**r, 'rails': q}, indent=1))
    print('the straight hole for the arm leaves the middle line by', [(q, round(float(np.linalg.norm(np.cross(band.at(q)-band.at(0), band.STEM_DIR))), 2)) for q in (38, 42, 46, 50)])
