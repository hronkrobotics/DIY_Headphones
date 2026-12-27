"""The whole headset falls 1.2 m and lands.   .venv/Scripts/python -X utf8 fea/landing.py
A chain of beams in the plane of the headband (x to the right ear, z up) with the two cups as rigid bodies on friction hinges.
Units: N, mm, s, tonne. Explicit time steps; all cases of one batch run side by side.
Not modelled: anything out of that plane (twist, front-back bending), the arm sliding in the shoulder, the band touching a cup."""
import sys, json, math, pathlib, time
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT/'cad'))
from params import *; import band
T0 = time.time()

RHO, E = 1.29e-9, E_CF
MORE = 14.1                                          # arm pulled out for an average head (cad/fit.py)
REACH = (B+SHOW-PIN_Y)/band.CL+MORE                  # hinge ball to the shoulder
LEN = band.LEN
FLARE = band.FLARE
BEND, BREAK, ARM_BREAK = 1.4, 4.5, 125.0
MASS_CUP = np.array([228e-6, 235e-6]); IN_CUP = MASS_CUP*(64**2+104**2)/12
N = 92                                               # elements

# arm section: round with two flat sides and a hole -> area, I, section modulus
def arm_section(D=ARM_D, F=ARM_F, ID=ARM_ID):
    g = np.linspace(-D/2, D/2, 801); X, Y = np.meshgrid(g, g); sec = (X*X+Y*Y <= (D/2)**2) & (np.abs(Y) <= F/2) & (X*X+Y*Y >= (ID/2)**2); da = (g[1]-g[0])**2
    I = (X**2*sec).sum()*da; return sec.sum()*da, I, I/(D/2)
A_ARM, I_ARM, Z_ARM = arm_section()
I_rail = lambda h: 2*(RAIL[0]*h**3-GROOVE[0]*GROOVE[1]**3)/12
A_rail = lambda h: 2*(RAIL[0]*h-GROOVE[0]*GROOVE[1])

# rest shape: hinge ball - arm - shoulder - rails - shoulder - arm - hinge ball
u = np.linspace(-REACH, LEN+REACH, N+1)
def point(s): return band.at(s) if s <= LEN/2 else band.at(LEN-s)*[-1, 1, 1]
P0 = np.array([point(s)[[0, 2]] for s in u])
d = np.diff(P0, axis=0); L0 = np.linalg.norm(d, axis=1); um = (u[1:]+u[:-1])/2; sm = np.minimum(um, LEN-um)   # sm: distance from the nearer shoulder end
sn = np.minimum(u, LEN-u)
ang0 = np.arctan2(d[:, 1], d[:, 0]); rest = np.angle(np.exp(1j*np.diff(ang0)))
arm, sh, rl = sm < 0, (sm >= 0) & (sm < END), sm >= END
def flare_(s, fl): return fl*(1-np.clip((s-END)/11, 0, 1))**2

def props(h=RAIL[1], fl=FLARE, k=1.0, sec=(A_ARM, I_ARM)):
    "stiffness, mass per element and drawing thickness for one kind of headband"
    hh = h+flare_(sm, fl)
    EI = np.where(rl, E*I_rail(hh), np.where(sh, 10*E*I_rail(RAIL[1]), E*sec[1]))*k
    EA = np.where(rl, E*A_rail(hh), np.where(sh, E*200.0, E*sec[0]))*.35          # softer along the line only, allows a longer time step
    lin = np.where(rl, RHO*A_rail(hh)+5e-6/(LEN-2*END), np.where(sh, 12e-6/END, RHO*sec[0]))
    return EI, EA, lin*L0

def node_EI(EI): return 2/(1/EI[..., 1:]+1/EI[..., :-1])

def static(F, k_, h=RAIL[1], fl=FLARE):
    "half of the band opened by F at ear height on each cup: how far one ball moves out"
    EI = node_EI(props(h, fl, k_)[0]); n = N//2; a = ang0[:n].copy()
    pos = lambda a: np.vstack([[0, 0], np.cumsum(np.c_[np.cos(a), np.sin(a)]*L0[:n, None], axis=0)])
    for it in range(60):
        p = pos(a); k = F*(p[1:n, 1]-p[0, 1]+PIN_Y)/EI[:n-1]                           # moment of the outward force
        new = np.zeros(n); new[-1] = ang0[n-1]+F*(p[n, 1]-p[0, 1]+PIN_Y)/EI[n-1]*L0[n-1]/2
        for i in range(n-2, -1, -1): new[i] = new[i+1]-(rest[i]-k[i]*(L0[i]+L0[i+1])/2)
        if np.abs(new-a).max() < 1e-7: break
        a = new
    p, p0 = pos(a), pos(ang0[:n])
    return (p[0, 0]-p[n, 0])-(p0[0, 0]-p0[n, 0])

PRESS, OPEN = 4.6, 22.5                               # N, mm: worn on an average head, from the detailed model in fea/band.py
# the whole chain is scaled so that this force opens each side by this much; shoulders are 10 x the rails
lo, hi = .3, 3.0
for _ in range(30):
    KB = math.sqrt(lo*hi); lo, hi = (KB, hi) if static(PRESS, KB) > OPEN else (lo, KB)
opening = static(PRESS, KB)

# cup outline, seen from the front: u outwards from the middle of the cup, w up
def outline(u0, u1, hw, r, step):
    pts = []
    for (cx, cz, a0) in ((u1-r, hw-r, 0), (u0+r, hw-r, 90), (u0+r, -hw+r, 180), (u1-r, -hw+r, 270)):
        for a in (0, 30, 60, 90): pts.append((cx+r*math.cos(math.radians(a0+a)), cz+r*math.sin(math.radians(a0+a))))
    out = []
    for p, q in zip(pts, pts[1:]+pts[:1]):
        p, q = np.array(p), np.array(q); m = max(1, int(np.linalg.norm(q-p)//step))
        out += [p+(q-p)*i/m for i in range(m)]
    return np.array(out)
shell = outline(-10, 32, 52, 10, 9.0)                # printed shell, the outer 42 mm
foam = outline(-32, -12, 50, 8, 9.0)                 # cushion, 2 mm inside the shell all round
CUPL = np.vstack([shell, foam]); SOFT = np.r_[np.zeros(len(shell)), np.ones(len(foam))].astype(bool)
NC = len(CUPL)
PINL = np.array([PIN_Z-32+(band.XB-CU_T-CU_BOSS-GAP/2), PIN_Y])   # ball, seen from the middle of the cup
PINL = np.array([band.PIN[0]-(GAP/2+32), PIN_Y])                  # cushion face at GAP/2, cup 64 deep
SIDE = np.array([1.0, -1.0])                         # right, left
ARMTOE = math.atan2(d[0, 1], d[0, 0])-math.pi/2      # lean of the arm as drawn, CCW

def run(cases, T=.048, dt=None, check=False, snap=0):
    K = len(cases)
    pr = [props(c.get('h', RAIL[1]), c.get('fl', FLARE), KB, arm_section(*c.get('arm', (ARM_D, ARM_F, ARM_ID)))[:2]) for c in cases]
    EI = np.array([p[0] for p in pr]); EA = np.array([p[1] for p in pr]); me = np.array([p[2] for p in pr])
    m = np.zeros((K, N+1)); m[:, :-1] += me/2; m[:, 1:] += me/2; m = np.maximum(m, 5e-6 if check else 3e-7)
    AZ = np.array([arm_section(*c.get('arm', (ARM_D, ARM_F, ARM_ID))) for c in cases])
    Ln = (L0[1:]+L0[:-1])/2; kb = node_EI(EI)/Ln; ka = EA/L0
    Mf = np.array([c.get('friction', 190.0) for c in cases])[:, None]
    half = np.where(rl, (RAIL[1]+flare_(sm, FLARE))/2, np.where(sh, 7.0, 4.0))
    rad = np.r_[half[0], (half[1:]+half[:-1])/2, half[-1]]
    if dt is None:
        w2 = (4*np.maximum(np.r_['1', ka, ka[:, -1:]], np.r_['1', ka[:, :1], ka])+16*np.pad(kb, ((0, 0), (1, 1)), 'edge')/L0.min()**2)/m
        dt = .75*2/math.sqrt(w2.max())
    beta = 3.0e-7                                    # material damping (rate term)
    # pose: turn the whole headset, set it just above the floor
    pos = np.zeros((K, N+1, 2)); c = np.zeros((K, 2, 2)); phi = np.zeros((K, 2))
    for k, cs in enumerate(cases):
        a = math.radians(cs['turn']); R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
        pc = np.array([P0[0], P0[-1]])-PINL*np.c_[SIDE, np.ones(2)]
        cupw = [pc[j]+CUPL*[SIDE[j], 1] for j in range(2)]
        pos[k] = P0@R.T; c[k] = pc@R.T; phi[k] = a
        low = min((pos[k][:, 1]-rad).min(), min((q@R.T)[:, 1].min() for q in cupw))
        pos[k, :, 1] -= low-.3; c[k, :, 1] -= low-.3
    V = 0.0 if check else -4850.0
    v = np.zeros_like(pos); v[..., 1] = V; vc = np.zeros((K, 2, 2)); vc[..., 1] = V; om = np.zeros((K, 2))
    G = 0.0 if check else 9810.0
    HK, HS, TH0 = 2.0e4, 1.5e5, math.radians(LEAN)   # hinge: stick stiffness, stops, angle before the fall
    thp = np.full((K, 2), TH0)
    Ecc = 0
    kp, cp = 2500.0, .03                              # ball seat
    lo_, hi_ = math.radians(HINGE[0]), math.radians(HINGE[1])
    kfl = np.where(np.arange(N+1) >= 0, 60.0, 0)      # floor under a band node, N/mm
    cfl = .012
    kc = np.where(SOFT, 1.5, 250.0); cc = np.where(SOFT, .004, .12)
    Wd = np.zeros(K); E0 = None
    best = dict(eps=np.zeros(K), es=np.zeros(K), et=np.zeros(K), sig=np.zeros(K), mo=np.zeros(K), st=np.zeros(K), below=np.zeros(K), mouth=np.zeros(K), apart=np.zeros(K), close=np.zeros(K), Ffl=np.zeros(K))
    nodes_r = np.where((sn[1:-1] >= END))[0]                          # interior node index (node i+1)
    nodes_a = np.where((sn[1:-1] >= -4) & (sn[1:-1] <= 4))[0]
    hn = ((RAIL[1]+flare_(sn[1:-1], 1.0)*np.array([c_.get('fl', FLARE) for c_ in cases])[:, None])+0)
    hn = np.array([c_.get('h', RAIL[1])+flare_(sn[1:-1], c_.get('fl', FLARE)) for c_ in cases])
    EIr = E*I_rail(hn)
    d0 = np.linalg.norm(P0[0]-P0[-1])
    frames, ftimes = [], []
    Fpin = np.zeros((K, 2)); kk = np.arange(K)
    steps = int(T/dt); every = max(1, int(.0005/dt)); E_hist = []
    for it in range(steps+1):
        e = pos[:, 1:]-pos[:, :-1]; L = np.sqrt(e[..., 0]**2+e[..., 1]**2); t = e/L[..., None]; nx, ny = -t[..., 1], t[..., 0]
        ev = v[:, 1:]-v[:, :-1]
        Ld = ev[..., 0]*t[..., 0]+ev[..., 1]*t[..., 1]; wel = (ev[..., 0]*nx+ev[..., 1]*ny)/L
        Na = ka*(L-L0); Nd = ka*beta*Ld; Nt = Na+Nd
        dphi = nx[:, :-1]*0                                           # turn between neighbouring elements
        cr = t[:, :-1, 0]*t[:, 1:, 1]-t[:, :-1, 1]*t[:, 1:, 0]; dt_ = t[:, :-1, 0]*t[:, 1:, 0]+t[:, :-1, 1]*t[:, 1:, 1]
        dphi = np.arctan2(cr, dt_)-rest
        Me = kb*dphi; Md = kb*beta*(wel[:, 1:]-wel[:, :-1]); M = Me+Md
        Te = np.zeros((K, N)); Te[:, :-1] += M; Te[:, 1:] -= M         # torque on each element
        # hinges
        a_el = np.stack([np.arctan2(t[:, 0, 1], t[:, 0, 0])-math.pi/2, np.arctan2(-t[:, -1, 1], -t[:, -1, 0])-math.pi/2], 1)
        th = np.angle(np.exp(1j*(a_el-phi)))*SIDE
        tr = HK*(th-thp); Mh = np.clip(tr, -Mf, Mf); newp = np.where(np.abs(tr) > Mf, th-Mh/HK, thp)
        slip = newp-thp; thp = newp
        over = np.maximum(th-hi_, 0)+np.minimum(th-lo_, 0)
        om_el = np.stack([wel[:, 0], wel[:, -1]], 1)
        Md_h = np.where(over != 0, 0.3, 0.02)*(om_el-om)*SIDE
        Th = (Mh+HS*over+Md_h)*SIDE                                    # turns the cup CCW, the arm CW
        Te[:, 0] -= Th[:, 0]; Te[:, -1] -= Th[:, 1]
        # node forces from the elements
        fx = Nt*t[..., 0]; fy = Nt*t[..., 1]; qx = Te/L*nx; qy = Te/L*ny
        F = np.zeros_like(pos); F[..., 1] = -G*m
        F[:, :-1, 0] += fx-qx; F[:, :-1, 1] += fy-qy; F[:, 1:, 0] += -fx+qx; F[:, 1:, 1] += -fy+qy
        # cups
        cs_, sn_ = np.cos(phi)[..., None], np.sin(phi)[..., None]
        lx = CUPL[:, 0]*SIDE[None, :, None]; lz = CUPL[:, 1]
        rx = cs_*lx-sn_*lz; rz = sn_*lx+cs_*lz
        Fc = np.zeros((K, 2, 2)); Fc[..., 1] = -G*MASS_CUP; Tc = Th.copy()
        px = cs_[..., 0]*(PINL[0]*SIDE)-sn_[..., 0]*PINL[1]; pz = sn_[..., 0]*(PINL[0]*SIDE)+cs_[..., 0]*PINL[1]
        ends = pos[:, [0, -1]]; vend = v[:, [0, -1]]
        gapx = c[..., 0]+px-ends[..., 0]; gapz = c[..., 1]+pz-ends[..., 1]
        Fx = kp*gapx+cp*(vc[..., 0]-om*pz-vend[..., 0]); Fz = kp*gapz+cp*(vc[..., 1]+om*px-vend[..., 1])
        F[:, 0, 0] += Fx[:, 0]; F[:, 0, 1] += Fz[:, 0]; F[:, -1, 0] += Fx[:, 1]; F[:, -1, 1] += Fz[:, 1]
        Fc[..., 0] -= Fx; Fc[..., 1] -= Fz; Tc -= px*Fz-pz*Fx
        if check:
            Fc[:, 0, 0] += PRESS; Fc[:, 1, 0] -= PRESS; F -= 60*m[..., None]*v; Fc -= 60*MASS_CUP[:, None]*vc; Tc -= 60*IN_CUP*om
        else:
            # floor under the cups
            pen = -(c[..., 1:2]+rz)
            if pen.max() > 0:
                on = pen > 0; p_ = np.where(on, pen, 0)
                vx = vc[..., 0:1]-om[..., None]*rz; vz = vc[..., 1:2]+om[..., None]*rx
                fz = np.where(on, np.maximum(kc*p_+40.0*np.where(SOFT, np.maximum(p_-12, 0), 0)-cc*vz, 0), 0)
                ff = -.35*fz*np.tanh(vx/50)
                Fc[..., 0] += ff.sum(-1); Fc[..., 1] += fz.sum(-1); Tc += (rx*fz-rz*ff).sum(-1)
                Wd += dt*(np.where(on, -(fz-kc*p_-40.0*np.where(SOFT, np.maximum(p_-12, 0), 0))*(-vz)*-1, 0).sum((-1, -2))-(ff*vx).sum((-1, -2)))
            # floor under the band
            pen = rad-pos[..., 1]
            if pen.max() > 0:
                on = pen > 0; p_ = np.where(on, pen, 0)
                fz = np.where(on, np.maximum(kfl*p_-cfl*v[..., 1], 0), 0); ff = -.35*fz*np.tanh(v[..., 0]/50)
                F[..., 0] += ff; F[..., 1] += fz
                Wd += dt*(-((fz-kfl*p_)*v[..., 1]*on).sum(-1)-(ff*v[..., 0]).sum(-1))
                best['Ffl'] = np.maximum(best['Ffl'], fz.sum(-1))
            # cup against cup: points of one inside the other
            Ecc = 0
            Ecc = 0
            if (np.abs(c[:, 0]-c[:, 1]).max(-1) < 170).any():
                for j in (0, 1):
                    o = 1-j
                    wx = c[:, o, 0:1]+rx[:, o]; wz = c[:, o, 1:2]+rz[:, o]
                    dx, dz = wx-c[:, j, 0:1], wz-c[:, j, 1:2]
                    cj, sj = cs_[:, j], sn_[:, j]
                    uu = (cj*dx+sj*dz)*SIDE[j]; ww = -sj*dx+cj*dz
                    pen = np.minimum(uu+32, 52-np.abs(ww))
                    on = (pen > 0) & (uu < 0)
                    if on.any():
                        dep = np.where(on, uu+32, 0)                      # past the inner face of cup j
                        f = 1.5*dep+25.0*np.maximum(dep-20, 0)
                        Ecc = Ecc+(.75*dep**2+12.5*np.maximum(dep-20, 0)**2).sum(-1)
                        Ecc = Ecc+(.75*dep**2+12.5*np.maximum(dep-20, 0)**2).sum(-1)
                        ax, az = -cj*SIDE[j], -sj*SIDE[j]                 # out of the inner face
                        gx, gz = f*ax, f*az
                        Fc[:, o, 0] += gx.sum(-1); Fc[:, o, 1] += gz.sum(-1); Tc[:, o] += (rx[:, o]*gz-rz[:, o]*gx).sum(-1)
                        Fc[:, j, 0] -= gx.sum(-1); Fc[:, j, 1] -= gz.sum(-1); Tc[:, j] -= (dx*gz-dz*gx).sum(-1)
        # dissipation in the structure
        Wd += dt*((Nd*Ld).sum(-1)+(Md*(wel[:, 1:]-wel[:, :-1])).sum(-1)+(Md_h*SIDE*(om_el-om)).sum(-1)+cp*((vc[..., 0]-om*pz-vend[..., 0])**2+(vc[..., 1]+om*px-vend[..., 1])**2).sum(-1))+(Mh*slip).sum(-1)
        # record
        if it % 8 == 0 and not check:
            eps = (np.abs(dphi)/Ln*hn/2+np.abs((Na/(ka*L0))[:, 1:]+(Na/(ka*L0))[:, :-1])/2)*100
            er = eps[:, nodes_r]; i = er.argmax(1); val = er[kk, i]; up = val > best['eps']
            best['eps'][up] = val[up]; best['es'][up] = sn[1:-1][nodes_r][i][up]; best['et'][up] = it*dt
            best.setdefault('esx', np.zeros(K)); best['esx'][up] = u[1:-1][nodes_r][i][up]
            Ncomp = np.abs(Na[:, :-1]+Na[:, 1:])/2
            sig = np.abs(M)/AZ[:, 2:3]+Ncomp/AZ[:, 0:1]
            sa = sig[:, nodes_a]; i = sa.argmax(1); val = sa[kk, i]; up = val > best['sig']
            best['sig'][up] = val[up]; best['st'][up] = it*dt; best['mo'][up] = np.abs(M[kk, nodes_a[i]])[up]
            best.setdefault('ssx', np.zeros(K)); best['ssx'][up] = u[1:-1][nodes_a][i][up]
            for key, mask in (('below', (sn[1:-1] >= -5) & (sn[1:-1] < 0)), ('mouth', (sn[1:-1] >= 0) & (sn[1:-1] <= 5))):
                best[key] = np.maximum(best[key], sig[:, mask].max(1))
            sep = np.linalg.norm(pos[:, 0]-pos[:, -1], axis=1)-d0
            best['apart'] = np.maximum(best['apart'], sep); best['close'] = np.minimum(best['close'], sep)
        if it % every == 0:
            el = (.5*ka*(L-L0)**2).sum(-1)+(.5*kb*dphi**2).sum(-1)+(.5*HK*(th-thp)**2+.5*HS*over**2+.5*kp*(gapx**2+gapz**2)).sum(-1)
            ke = .5*(m[..., None]*v*v).sum((-1, -2))+.5*(MASS_CUP[:, None]*vc*vc).sum((-1, -2))+.5*(IN_CUP*om*om).sum(-1)
            pg = G*((m*pos[..., 1]).sum(-1)+(MASS_CUP*c[..., 1]).sum(-1))
            fl_b = .5*(kfl*np.maximum(rad-pos[..., 1], 0)**2).sum(-1)
            pc_ = np.maximum(-(c[..., 1:2]+rz), 0); fl_c = (.5*kc*pc_**2+np.where(SOFT, 20.0*np.maximum(pc_-12, 0)**2, 0)).sum((-1, -2))
            tot = ke+el+pg+fl_b+fl_c+(Ecc if not check else 0)
            if E0 is None: E0 = tot.copy(); KE0 = ke.copy()
            E_hist.append((it*dt, tot, Wd.copy()))
            if snap and len(frames) < 4000: frames.append((pos[:snap].copy(), c[:snap].copy(), phi[:snap].copy())); ftimes.append(it*dt)
        # step
        v += dt*F/m[..., None]; vc += dt*Fc/MASS_CUP[:, None]; om += dt*Tc/IN_CUP
        pos += dt*v; c += dt*vc; phi += dt*om
    if check: return (pos[:, 0, 0]-pos[:, -1, 0]-(P0[0, 0]-P0[-1, 0]))/2
    best['E_hist'] = E_hist; best['E0'] = E0; best['frames'] = frames; best['ftimes'] = ftimes; best['dt'] = dt
    return best

# ---------------------------------------------------------------------------------------------- checks
chk = run([dict(turn=0)], T=.35, check=True)
print(f'arm I {I_ARM:.0f} mm4 Z {Z_ARM:.1f}; stiffness factor {KB:.2f}; {PRESS} N opens each side by {opening:.1f} mm; time-step chain {chk[0]:.1f} mm')

LAND = {'top': dict(turn=180), 'side': dict(turn=-90), 'upright': dict(turn=0), 'tilt': dict(turn=150)}
names = list(LAND)
R = run([LAND[n] for n in names], snap=4)
def show(n, r, k):
    tot = np.array([h[1][k] for h in r['E_hist']]); wd = np.array([h[2][k] for h in r['E_hist']]); err = np.abs(tot+wd-r['E0'][k]).max()/r['E0'][k]*100
    part = lambda s, x: f"{'right' if x < LEN/2 else 'left'} s={s:.0f}"
    print(f"{n:8s} strain {r['eps'][k]:.2f}% ({part(r['es'][k], r['esx'][k])}, {r['et'][k]*1e3:.1f} ms) arm {r['sig'][k]:.0f} MPa (below {r['below'][k]:.0f}, mouth {r['mouth'][k]:.0f}, M {r['mo'][k]:.0f} Nmm, {r['st'][k]*1e3:.1f} ms) apart +{r['apart'][k]:.0f} / {r['close'][k]:.0f} mm, floor on band {r['Ffl'][k]:.0f} N, energy err {err:.1f}%")
for k, n in enumerate(names): show(n, R, k)
use = lambda r, k: max(r['eps'][k]/BREAK, r['sig'][k]/ARM_BREAK)
print('dt', f"{R['dt']:.2e}", 'time', round(time.time()-T0))
(ROOT/'cad/out').mkdir(exist_ok=True)

# ---------------------------------------------------------------------------------------------- what helps
CHANGES = {'rail 2.7': dict(h=2.7), 'rail 3.3': dict(h=3.3), 'flare 3.0': dict(fl=3.0), 'hinge 100': dict(friction=100.0), 'hinge 0': dict(friction=1.0), 'hinge 300': dict(friction=300.0),
           'arm 8 x 7, the first design': dict(arm=(8.0, 7.0, 4.4)), 'arm 9 x 8': dict(arm=(9.0, 8.0, 4.4))}
if '--changes' in sys.argv:                          # what was tried: about two more minutes
    worst = [n for k, n in enumerate(names) if use(R, k) > 1] or [max(names, key=lambda n: use(R, names.index(n)))]
    todo = [(n, c) for n in worst for c in CHANGES if c.startswith('arm') or '--all' in sys.argv]
    Q = run([{**LAND[n], **CHANGES[c]} for n, c in todo])
    for k, (n, c) in enumerate(todo): print(f"  {n:8s} {c:13s} strain {Q['eps'][k]:.2f}% arm {Q['sig'][k]:.0f} MPa")

# ---------------------------------------------------------------------------------------------- results and pictures
def verdict(r, k):
    return 'breaks' if use(r, k) >= 1 else 'may stay bent' if r['eps'][k] > BEND else 'survives'
TITLE = {'top': 'Landing on top of the headband', 'tilt': 'Landing on the headband at a slant', 'side': 'Landing flat on one ear cup', 'upright': 'Landing on the bottom of both cups'}
def words(n):
    k = names.index(n); e, s = R['eps'][k], R['sig'][k]
    if s >= ARM_BREAK: return 'The thin arm above the ear cup is likely to snap from this one fall.' + (' The headband strips may also stay a little bent.' if e > BEND else '')
    if e >= BREAK: return 'The thin strips of the headband are likely to snap from this one fall.'
    if e > BEND: return 'Nothing should snap, but the headband strips may stay a little bent.'
    return 'It should survive this fall: the headband and arms spring back.'
out = ROOT/'fea/results'; out.mkdir(exist_ok=True)
for n in TITLE:
    k = names.index(n); text = words(n)
    (out/f'landing_{n}.json').write_text(json.dumps({'title': TITLE[n], 'text': text, 'peak': round(float(use(R, k)), 2), 'parts': {}}, indent=1))

fig_dir = ROOT/'cad/out/fea'; fig_dir.mkdir(parents=True, exist_ok=True)
C_A, C_B = np.array(matplotlib.colors.to_rgb('#d8d8d8')), np.array(matplotlib.colors.to_rgb('#cf4a14'))
def ring_(c, phi, j, pts):
    cs, sn_ = math.cos(phi), math.sin(phi); l = pts*[SIDE[j], 1]
    q = c+l@np.array([[cs, sn_], [-sn_, cs]]); return np.vstack([q, q[:1]])
from matplotlib.collections import LineCollection; from matplotlib.colors import LinearSegmentedColormap
tm = np.array(R['ftimes']); LOAD = LinearSegmentedColormap.from_list('load', ['#e9eaec', '#f3c3a1', '#ea8a4e', '#cf4a14', '#6b1a04'])
def used(q):
    "share of the strength used along the band when it has this shape: bending compared with the shape at rest"
    e = np.diff(q, axis=0); a = np.arctan2(e[:, 1], e[:, 0]); b = np.abs(np.angle(np.exp(1j*(np.diff(a)-rest))))/((L0[1:]+L0[:-1])/2); f = np.where(sn[1:-1] < 0, b*ARM_D/2*E*KB/ARM_BREAK, np.where(sn[1:-1] < END, 0, b*(RAIL[1]+flare_(sn[1:-1], FLARE))/2/(BREAK/100))); f = np.r_[0, f, 0]; return (f[1:]+f[:-1])/2
for k, n in enumerate(names):
    fig = plt.figure(figsize=(15, 11), dpi=100); ax = fig.add_axes([0, 0, 1, 1]); ax.axis('off'); ax.set_aspect('equal', adjustable='datalim')
    for t, now in ((0, False), (R['st'][k] if n in ('side', 'upright') or R['sig'][k]/ARM_BREAK > R['eps'][k]/BREAK else R['et'][k], True)):        # when it touches the floor, thin; when it is bent the most, in colour
        pos, c, phi = R['frames'][int(np.argmin(np.abs(tm-t)))]; q = pos[k]
        for j in (0, 1):
            for part, fill in ((outline(-10, 32, 52, 10, 4), '#e4e6e9'), (outline(-32, -12, 50, 8, 4), '#c3c8ce')): w = ring_(c[k, j], phi[k, j], j, part); ax.fill(w[:, 0], w[:, 1], facecolor=fill if now else 'none', edgecolor='#7d838a' if now else '#cfd3d8', lw=3 if now else 2.5, zorder=3 if now else 1)
        seg = np.stack([q[:-1], q[1:]], 1)
        if not now: ax.plot(q[:, 0], q[:, 1], color='#cfd3d8', lw=6, solid_capstyle='round', zorder=1); continue
        ax.plot(q[:, 0], q[:, 1], color='#7d838a', lw=17, solid_capstyle='round', zorder=4); ax.add_collection(LineCollection(seg, colors=LOAD(np.clip(used(q), 0, 1)), linewidths=12, capstyle='round', zorder=5))
    ax.autoscale_view(); (x0, x1), (y0, y1) = ax.get_xlim(), ax.get_ylim(); ax.plot([-1000, 1000], [0, 0], color='#333333', lw=4, zorder=0); ax.set_xlim(x0-25, x1+25); ax.set_ylim(-18, y1+18)
    fig.savefig(fig_dir/f'landing_{n}.png', facecolor='white'); plt.close(fig)
for k, n in enumerate(names): print(n, verdict(R, k), round(float(use(R, k)), 2))
print('total', round(time.time()-T0), 's')
