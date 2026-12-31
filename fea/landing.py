"""The whole headset falls 1.2 m and lands.   .venv/Scripts/python -X utf8 fea/landing.py [name ...] [fine] [y=1500] [high]      names: top tilt side upright. y: another strength of the steel, only prints. high: from which height the hinges give way
A chain of beams in the plane of the headband (x to the right ear, z up) with the two cups as rigid bodies on friction hinges. The steel strips bend for good
where the bending gets too large; everything printed only springs. Units: N, mm, s, tonne. Explicit time steps; all falls run side by side.
Not in the model: anything out of that plane (twist, front to back), the play of the arm in the shoulder, a cup touching the band. The mesh counts as weight only. The cups are rigid here: what the floor does to their shells is in drop.py."""
import sys, json, math, pathlib, time
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT/'cad'))
from params import *; import fit, band
sys.path.append(str(ROOT/'render')); from shoot import model, put
T0 = time.time(); H = fit.wear(*HEADS['average'])                        # arms as far out as on an average head
RHO_CF, E, STRONG = 1.29e-9, 5300., 125.0                                 # PET-CF along its layers: density, stiffness, strength in one knock
def stopper(rows):
    "the end of the hinge's way, from fea/arm.py knock: angle past it, N mm, N mm rad, and how much of its strength the hinge uses there in one knock. It does not get harder after the largest bending it can take"
    a, M, u = np.r_[0, [r[0] for r in rows]], np.r_[0, [1000*r[1] for r in rows]], np.r_[0, [max([v for k, v in r[2].items() if not k.startswith('pad')]+[0]) for r in rows]]; M = np.maximum.accumulate(M); a, M, u = np.r_[a, 9.], np.r_[M, M[-1]], np.r_[u, u[-1]+(9-a[-1])*(u[-1]-u[-2])/(a[-1]-a[-2])]
    return a, M, np.r_[0, np.cumsum((M[1:]+M[:-1])/2*np.diff(a))], u
KNOCK = json.loads((ROOT/'fea/results/hinge_knock.json').read_text()); HEAD, AWAY = stopper(KNOCK['towards the head']), stopper(KNOCK['away from the head'])
def held(past, i): return np.interp(past, HEAD[0], HEAD[i])+(-1 if i == 1 else 1)*np.interp(-past, AWAY[0], AWAY[i])          # 1: N mm, 2: energy, 3: strength used
RHO_FE, YIELD = 7.9e-9, float(next((a[2:] for a in sys.argv if a.startswith('y=')), 1000))                                            # steel; the softest strip that is still sold as spring steel starts to bend for good at this stress
W_EL, NOTCHED = 2*STEEL[0]*STEEL[1]**2/6, 2*(STEEL[0]-2*NOTCH[0]/2)*STEEL[1]**2/6          # both strips, and where the notches are
M_EL, M_PL = YIELD*W_EL, 1.5*YIELD*W_EL                                   # bending at which the surface starts to give, and at which the whole strip does
MASS = {n: v*1e-6 for n, v in json.loads((ROOT/'cad/out/report.json').read_text()).items() if n in ('right', 'left', 'band')}
MASS_CUP = np.array([MASS['right'], MASS['left']]); IN_CUP = MASS_CUP*(64**2+104**2)/12
STEP = 2.6 if 'fine' in sys.argv else 4.                                  # length of an element

# ---------------------------------------------------------------------------------------------- the shape at rest
def arm_section(D=ARM_D-2*SLIM, F=ARM_F-2*SLIM, ID=ARM_ID):
    "round with two flat sides and a hole: area, I, section modulus"
    g = np.linspace(-D/2, D/2, 801); X, Y = np.meshgrid(g, g); sec = (X*X+Y*Y <= (D/2)**2) & (np.abs(Y) <= F/2) & (X*X+Y*Y >= (ID/2)**2); da = (g[1]-g[0])**2
    I = (X**2*sec).sum()*da; return sec.sum()*da, I, I/(D/2)
A_ARM, I_ARM, Z_ARM = arm_section(); R0 = fit.Curve(H.e)                    # the free band with the arms this far out
def line():
    "half of the chain, from the ball of the hinge to the middle: points, and what each element is made of (0 arm, 1 shoulder, 2 steel)"
    arc = lambda a, r: R0.centre+r*np.array([math.sin(a), math.cos(a)]); low = R0.a1+(END+FREE-FREE)/ARC_R                      # angle of the lower end of the shoulder
    P, K = [], []
    def add(pts, kind):
        for p in pts:
            if P: K.append(kind)
            P.append(np.array(p, float))
    n = lambda length: max(1, round(length/STEP)); a3 = R0.a3
    add([R0.pin], 0); neck = arc(a3, fit.RHO); add([R0.pin+(neck-R0.pin)*i/n(NECK) for i in range(1, n(NECK)+1)], 0)
    q = n((a3-low)*fit.RHO); add([arc(a3+(low-a3)*i/q, fit.RHO) for i in range(1, q+1)], 0)
    q = n(END); add([arc(low+(R0.a1-low)*i/q, fit.RHO+(ARC_R-fit.RHO)*i/q) for i in range(1, q+1)], 1)
    q = n(FREE); add([R0.at(FREE*(1-i/q))[0] for i in range(1, q+1)], 2)
    return np.array(P), np.array(K)
HP, HK_ = line(); P0 = np.vstack([HP, HP[-2::-1]*[-1, 1]]); KIND = np.r_[HK_, HK_[::-1]]; N = len(KIND)
d = np.diff(P0, axis=0); L0 = np.linalg.norm(d, axis=1); ang0 = np.arctan2(d[:, 1], d[:, 0]); rest = np.angle(np.exp(1j*np.diff(ang0))); Ln = (L0[1:]+L0[:-1])/2
arm, sh, st = KIND == 0, KIND == 1, KIND == 2
EI = np.select([arm, sh], [E*I_ARM, 3e6], fit.EI); EA = np.select([arm, sh], [E*A_ARM, E*200.], STEEL_E*2*STEEL[0]*STEEL[1]*.05)      # softer along the line only: allows a longer time step and changes little
SHOULDER = 11e-6; free = L0[st].sum(); steel = 2*STEEL[0]*STEEL[1]*RHO_FE
LIN = np.select([arm, sh], [RHO_CF*A_ARM, SHOULDER/END+steel*GRIP/END], max(steel, (MASS['band']-2*SHOULDER-2*RHO_CF*A_ARM*60)/free))                  # weight per mm; the mesh and the wires lie on the steel
EI_N = 2/(1/EI[1:]+1/EI[:-1]); JOINT = np.where(st[1:] & st[:-1], 0, np.where(arm[1:] & arm[:-1], 1, np.where(sh[1:] & sh[:-1], 2, np.where(st[1:] | st[:-1], 3, 4))))        # inside steel, arm or shoulder; steel meets shoulder; arm meets shoulder
SPRINGY = (JOINT == 0) | (JOINT == 3)                                       # here the steel bends

# ---------------------------------------------------------------------------------------------- outlines of a cup, seen from the front: u outwards from its middle, w up
def outline(u0, u1, hw, r, step):
    pts = []
    for (cx, cz, a0) in ((u1-r, hw-r, 0), (u0+r, hw-r, 90), (u0+r, -hw+r, 180), (u1-r, -hw+r, 270)):
        for a in (0, 30, 60, 90): pts.append((cx+r*math.cos(math.radians(a0+a)), cz+r*math.sin(math.radians(a0+a))))
    out = []
    for p, q in zip(pts, pts[1:]+pts[:1]): p, q = np.array(p), np.array(q); m = max(1, int(np.linalg.norm(q-p)//step)); out += [p+(q-p)*i/m for i in range(m)]
    return np.array(out)
shell, foam = outline(-10, 32, 52, 10, 9.0), outline(-32, -12, 50, 8, 9.0)    # printed shell, the outer 42 mm; cushion, 2 mm inside the shell all round
CUPL = np.vstack([shell, foam]); SOFT = np.r_[np.zeros(len(shell)), np.ones(len(foam))].astype(bool)
PINL = np.array([PIN_Z+CU_T+CU_BOSS-32, PIN_Y])                                # ball, seen from the middle of the cup (64 deep with its cushion)
SIDE = np.array([1.0, -1.0])                                                  # right, left

def static(F):
    "how far this force at the ear opens each side, to compare with fit.py"
    n = N//2; a = ang0[:n].copy(); pos = lambda a: np.vstack([[0, 0], np.cumsum(np.c_[np.cos(a), np.sin(a)]*L0[:n, None], axis=0)])
    for it in range(200):
        p = pos(a); M = F*(p[1:, 1]-p[0, 1]+PIN_Y); turn = M*Ln[:n]/EI_N[:n]; new = np.zeros(n); new[-1] = ang0[n-1]+turn[n-1]/2
        for i in range(n-2, -1, -1): new[i] = new[i+1]-rest[i]+turn[i]
        if np.abs(new-a).max() < 1e-8: break
        a = new
    p, q = pos(a), pos(ang0[:n]); return float((p[0, 0]-p[n, 0])-(q[0, 0]-q[n, 0]))
def run(cases, T=.05, dt=None, snap=0):
    "all falls at once"
    K = len(cases); me = np.tile(LIN*L0, (K, 1)); m = np.zeros((K, N+1)); m[:, :-1] += me/2; m[:, 1:] += me/2; m = np.maximum(m, 3e-7)
    kb, ka = EI_N/Ln, EA/L0; Mf = np.array([c.get('friction', 190.0) for c in cases])[:, None]; rad = np.select([arm, sh], [ARM_D/2, 7.], RAIL[1]/2); rad = np.r_[rad[0], (rad[1:]+rad[:-1])/2, rad[-1]]
    if dt is None: w2 = (4*np.maximum(np.r_[ka, ka[-1]], np.r_[ka[0], ka])+16*np.pad(kb, 1, 'edge')/L0.min()**2)/m; dt = .75*2/math.sqrt(w2.max())
    beta = 3.0e-7                                                             # damping in the material
    pos = np.zeros((K, N+1, 2)); c = np.zeros((K, 2, 2)); phi = np.zeros((K, 2))
    for k, cs in enumerate(cases):                                            # the whole headset is turned and set just above the floor
        a = math.radians(cs['turn']); R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]); pc = np.array([P0[0], P0[-1]])*1.; pc = np.array([HP[0], HP[0]*[-1, 1]])-PINL*np.c_[SIDE, np.ones(2)]
        pos[k] = P0@R.T; c[k] = pc@R.T; phi[k] = a; low = min((pos[k][:, 1]-rad).min(), min(((pc[j]+CUPL*[SIDE[j], 1])@R.T)[:, 1].min() for j in range(2))); pos[k, :, 1] -= low-.3; c[k, :, 1] -= low-.3
    G = 9810.0; V = -np.sqrt(2*G*np.array([cs.get('height', 1200.) for cs in cases]))[:, None]; v = np.zeros_like(pos); v[..., 1] = V; vc = np.zeros((K, 2, 2)); vc[..., 1] = V; om = np.zeros((K, 2))
    HS_ = 2.0e4; TH0 = ARMTOE; thp = np.full((K, 2), TH0); lo_, hi_ = math.radians(HINGE[0]), math.radians(HINGE[1])         # hinge: stiffness while it sticks, stops, angle before the fall
    kp, cp = 2500.0, .03; kfl, cfl = 60.0, .012; kc = np.where(SOFT, 1.5, 250.0); cc = np.where(SOFT, .004, .12)                          # seat of the ball; floor under the band; floor under a cup
    bent = np.zeros((K, N-1)); Wd = np.zeros(K); E0 = None; Ecc = 0; kk = np.arange(K); steps = int(T/dt); every = max(1, int(.0005/dt)); frames, times, hist = [], [], []
    best = {n: np.zeros(K) for n in ('steel', 'steel_at', 'steel_t', 'opens', 'closes', 'arm', 'arm_at', 'arm_t', 'root', 'floor', 'apart', 'close', 'hinge')}; best['past'] = np.zeros((K, 2)); cap = np.where(SPRINGY, M_PL, 1e9)
    for it in range(steps+1):
        e = pos[:, 1:]-pos[:, :-1]; L = np.sqrt(e[..., 0]**2+e[..., 1]**2); t = e/L[..., None]; nx, ny = -t[..., 1], t[..., 0]; ev = v[:, 1:]-v[:, :-1]
        Ld = ev[..., 0]*t[..., 0]+ev[..., 1]*t[..., 1]; wel = (ev[..., 0]*nx+ev[..., 1]*ny)/L; Na = ka*(L-L0); Nd = ka*beta*Ld; Nt = Na+Nd
        dphi = np.arctan2(t[:, :-1, 0]*t[:, 1:, 1]-t[:, :-1, 1]*t[:, 1:, 0], t[:, :-1, 0]*t[:, 1:, 0]+t[:, :-1, 1]*t[:, 1:, 1])-rest
        Me = kb*(dphi-bent); over = np.clip(Me, -cap, cap); give = (Me-over)/kb; Wd += (np.abs(over*give)).sum(-1); bent += give; Me = over                                     # the strip gives way at its full plastic bending
        Md = kb*beta*(wel[:, 1:]-wel[:, :-1]); M = Me+Md; Te = np.zeros((K, N)); Te[:, :-1] += M; Te[:, 1:] -= M
        a_el = np.stack([np.arctan2(t[:, 0, 1], t[:, 0, 0])-math.pi/2, np.arctan2(-t[:, -1, 1], -t[:, -1, 0])-math.pi/2], 1); th = np.angle(np.exp(1j*(a_el-phi)))*SIDE      # hinges
        tr = HS_*(th-thp); Mh = np.clip(tr, -Mf, Mf); newp = np.where(np.abs(tr) > Mf, th-Mh/HS_, thp); slip = newp-thp; thp = newp; past = np.maximum(th-hi_, 0)+np.minimum(th-lo_, 0)
        om_el = np.stack([wel[:, 0], wel[:, -1]], 1); Md_h = np.where(past != 0, 0.3, 0.02)*(om_el-om)*SIDE; Th = (Mh+held(past, 1)+Md_h)*SIDE; Te[:, 0] -= Th[:, 0]; Te[:, -1] -= Th[:, 1]
        fx = Nt*t[..., 0]; fy = Nt*t[..., 1]; qx = Te/L*nx; qy = Te/L*ny; F = np.zeros_like(pos); F[..., 1] = -G*m
        F[:, :-1, 0] += fx-qx; F[:, :-1, 1] += fy-qy; F[:, 1:, 0] += -fx+qx; F[:, 1:, 1] += -fy+qy
        cs_, sn_ = np.cos(phi)[..., None], np.sin(phi)[..., None]; lx = CUPL[:, 0]*SIDE[None, :, None]; lz = CUPL[:, 1]; rx = cs_*lx-sn_*lz; rz = sn_*lx+cs_*lz                          # cups
        Fc = np.zeros((K, 2, 2)); Fc[..., 1] = -G*MASS_CUP; Tc = Th.copy(); px = cs_[..., 0]*(PINL[0]*SIDE)-sn_[..., 0]*PINL[1]; pz = sn_[..., 0]*(PINL[0]*SIDE)+cs_[..., 0]*PINL[1]
        ends, vend = pos[:, [0, -1]], v[:, [0, -1]]; gapx = c[..., 0]+px-ends[..., 0]; gapz = c[..., 1]+pz-ends[..., 1]; Fx = kp*gapx+cp*(vc[..., 0]-om*pz-vend[..., 0]); Fz = kp*gapz+cp*(vc[..., 1]+om*px-vend[..., 1])
        F[:, 0, 0] += Fx[:, 0]; F[:, 0, 1] += Fz[:, 0]; F[:, -1, 0] += Fx[:, 1]; F[:, -1, 1] += Fz[:, 1]; Fc[..., 0] -= Fx; Fc[..., 1] -= Fz; Tc -= px*Fz-pz*Fx
        pen = -(c[..., 1:2]+rz)                                                                                                                                                  # floor under the cups
        if pen.max() > 0:
            on = pen > 0; p_ = np.where(on, pen, 0); vx = vc[..., 0:1]-om[..., None]*rz; vz = vc[..., 1:2]+om[..., None]*rx; el = kc*p_+40.0*np.where(SOFT, np.maximum(p_-12, 0), 0)
            fz = np.where(on, np.maximum(el-cc*vz, 0), 0); ff = -.35*fz*np.tanh(vx/50); Fc[..., 0] += ff.sum(-1); Fc[..., 1] += fz.sum(-1); Tc += (rx*fz-rz*ff).sum(-1); Wd += dt*(np.where(on, -(fz-el)*vz, 0).sum((-1, -2))-(ff*vx).sum((-1, -2)))
        pen = rad-pos[..., 1]                                                                                                                                                    # floor under the band
        if pen.max() > 0:
            on = pen > 0; p_ = np.where(on, pen, 0); fz = np.where(on, np.maximum(kfl*p_-cfl*v[..., 1], 0), 0); ff = -.35*fz*np.tanh(v[..., 0]/50); F[..., 0] += ff; F[..., 1] += fz
            Wd += dt*(-((fz-kfl*p_)*v[..., 1]*on).sum(-1)-(ff*v[..., 0]).sum(-1)); best['floor'] = np.maximum(best['floor'], fz.sum(-1))
        Ecc = 0                                                                                                                                                                  # cup against cup: points of one inside the other
        if (np.abs(c[:, 0]-c[:, 1]).max(-1) < 170).any():
            for j in (0, 1):
                o = 1-j; wx = c[:, o, 0:1]+rx[:, o]; wz = c[:, o, 1:2]+rz[:, o]; dx, dz = wx-c[:, j, 0:1], wz-c[:, j, 1:2]; cj, sj = cs_[:, j], sn_[:, j]; uu = (cj*dx+sj*dz)*SIDE[j]; ww = -sj*dx+cj*dz
                on = (np.minimum(uu+32, 52-np.abs(ww)) > 0) & (uu < 0)
                if on.any():
                    dep = np.where(on, uu+32, 0); f = 1.5*dep+25.0*np.maximum(dep-20, 0); Ecc = Ecc+(.75*dep**2+12.5*np.maximum(dep-20, 0)**2).sum(-1); gx, gz = -f*cj*SIDE[j], -f*sj*SIDE[j]
                    Fc[:, o, 0] += gx.sum(-1); Fc[:, o, 1] += gz.sum(-1); Tc[:, o] += (rx[:, o]*gz-rz[:, o]*gx).sum(-1); Fc[:, j, 0] -= gx.sum(-1); Fc[:, j, 1] -= gz.sum(-1); Tc[:, j] -= (dx*gz-dz*gx).sum(-1)
        Wd += dt*((Nd*Ld).sum(-1)+(Md*(wel[:, 1:]-wel[:, :-1])).sum(-1)+(Md_h*SIDE*(om_el-om)).sum(-1)+cp*((vc[..., 0]-om*pz-vend[..., 0])**2+(vc[..., 1]+om*px-vend[..., 1])**2).sum(-1))+(Mh*slip).sum(-1)
        if it % 8 == 0:
            q = np.abs(Me); s = np.where(SPRINGY, q, 0); i = s.argmax(1); w = s[kk, i]; up = w > best['steel']; best['steel'][up] = w[up]; best['steel_at'][up] = i[up]; best['steel_t'][up] = it*dt; best['closes'] = np.maximum(best['closes'], np.where(JOINT == 3, Me, 0).max(1)); best['opens'] = np.maximum(best['opens'], np.where(JOINT == 3, -Me, 0).max(1)); best['hinge'] = np.maximum(best['hinge'], held(past, 3).max(1)); best['past'] = np.stack([np.minimum(best['past'][:, 0], past.min(1)), np.maximum(best['past'][:, 1], past.max(1))], 1)
            s = np.where((JOINT == 1) | (JOINT == 4), np.abs(M)/Z_ARM+np.abs(Na[:, :-1]+Na[:, 1:])/2/A_ARM, 0); i = s.argmax(1); w = s[kk, i]; up = w > best['arm']; best['arm'][up] = w[up]; best['arm_at'][up] = i[up]; best['arm_t'][up] = it*dt; best['root'] = np.maximum(best['root'], np.where(JOINT == 4, np.abs(M), 0).max(1))
            sep = np.linalg.norm(pos[:, 0]-pos[:, -1], axis=1)-np.linalg.norm(P0[0]-P0[-1]); best['apart'] = np.maximum(best['apart'], sep); best['close'] = np.minimum(best['close'], sep)
        if it % every == 0:
            pc_ = np.maximum(-(c[..., 1:2]+rz), 0); tot = .5*(m[..., None]*v*v).sum((-1, -2))+.5*(MASS_CUP[:, None]*vc*vc).sum((-1, -2))+.5*(IN_CUP*om*om).sum(-1)+G*((m*pos[..., 1]).sum(-1)+(MASS_CUP*c[..., 1]).sum(-1))+(.5*ka*(L-L0)**2).sum(-1)+(.5*kb*(dphi-bent)**2).sum(-1)+(.5*HS_*(th-thp)**2+held(past, 2)+.5*kp*(gapx**2+gapz**2)).sum(-1)+.5*kfl*(np.maximum(rad-pos[..., 1], 0)**2).sum(-1)+(.5*kc*pc_**2+np.where(SOFT, 20.0*np.maximum(pc_-12, 0)**2, 0)).sum((-1, -2))+Ecc
            E0 = tot.copy() if E0 is None else E0; hist.append((it*dt, tot, Wd.copy()))
            if snap: frames.append((pos[:snap].copy(), c[:snap].copy(), phi[:snap].copy(), np.abs(M[:snap]).copy(), held(past, 3)[:snap].copy())); times.append(it*dt)
        v += dt*F/m[..., None]; vc += dt*Fc/MASS_CUP[:, None]; om += dt*Tc/IN_CUP; pos += dt*v; c += dt*vc; phi += dt*om
    return dict(best, bent=bent, hist=hist, E0=E0, frames=frames, times=np.array(times), dt=dt)
ARMTOE = math.atan2(d[0, 1], d[0, 0])-math.pi/2                                # how far the arm leans in while nobody wears it
LAND = dict(top=180, tilt=150, side=-90, upright=0)
TITLE = dict(top='Landing on top of the headband', tilt='Landing on the headband at a slant', side='Landing flat on one ear cup', upright='Landing on the bottom of both cups')
wide = lambda bend: abs(opened_by(bend))
def opened_by(bent):
    "how much further apart or closer the cups stay after the steel was bent for good here and there"
    a = ang0+np.r_[0, np.cumsum(bent)]; mid = N//2; a += ang0[mid]-a[mid]; p = np.vstack([[0, 0], np.cumsum(np.c_[np.cos(a), np.sin(a)]*L0[:, None], axis=0)]); return float((p[0, 0]-p[-1, 0])-(P0[0, 0]-P0[-1, 0]))
def words(n, k, R):
    a, s, b = R['arm'][k]/STRONG, R['steel'][k]/M_EL, opened_by(R['bent'][k])
    if a >= 1: return 'The printed arm is likely to snap from this one fall.'
    if R['hinge'][k] >= 1: return 'The cups reach the end of their hinges so hard that a hinge half is likely to crack.'+(' The steel stays as it is.' if s < 1 else ' The steel may stay bent.')
    return 'The headband and the hinges hold, and nothing stays bent.' if s < 1 else 'The headband and the hinges hold. The steel may keep a slight bend, less than you can see.' if abs(b) < 3 else f'The headband and the hinges hold, but the steel may stay bent: the cups end up about {abs(b):.0f} mm {"further apart" if b > 0 else "closer together"}. Roll the strips again to fix it.'
ONLY = 'fine' in sys.argv or YIELD != 1000
if __name__ == '__main__':
    if 'high' in sys.argv:
        Z = [100, 200, 300, 400, 500, 600, 800, 1000, 1200]; out = {}; R = run([dict(turn=LAND[n], height=z) for n in LAND for z in Z])
        for i, n in enumerate(LAND):
            q = {k: R[k][i*len(Z):(i+1)*len(Z)]/w for k, w in (('hinge', 1), ('arm', STRONG), ('steel', M_EL))}; print(n, {k: (100*v).round().astype(int).tolist() for k, v in q.items()}, 'cm at the limit:', {k: round(float(np.interp(1, np.maximum.accumulate(v), Z))/10) if v.max() > 1 else None for k, v in q.items()}); out[n] = {k: round(float(np.interp(1, np.maximum.accumulate(v), Z))/10) if v.max() > 1 else None for k, v in q.items()}
        put(ROOT/'fea/results/landing_height.json', json.dumps({**out, 'model': model()}, indent=1).encode()); print(round(time.time()-T0), 's'); sys.exit()
    F = H.F; print(f'arm I {I_ARM:.0f} mm4 Z {Z_ARM:.1f} mm3; steel starts to bend at {M_EL:.0f} Nmm (both strips), gives way at {M_PL:.0f}; {N} elements, band {1e6*(LIN*L0).sum():.0f} g\ncheck: {F:.2f} N opens each side by {static(F):.1f} mm, fit.py says {H.width-R0.width:.1f} mm', flush=True)
    names = [n for n in sys.argv[1:] if n in LAND] or list(LAND); R = run([dict(turn=LAND[n]) for n in names], snap=len(names)); out = ROOT/'fea/results'; res = {}
    for k, n in enumerate(names):
        tot = np.array([h[1][k] for h in R['hist']]); wd = np.array([h[2][k] for h in R['hist']]); err = 100*np.abs(tot+wd-R['E0'][k]).max()/R['E0'][k]; side = lambda i: f'joint {int(i)} at {np.round(P0[int(i)+1], 0).tolist()}'
        print(f"RESULT {n:8s} arm {R['arm'][k]:.0f} MPa = {100*R['arm'][k]/STRONG:.0f} % ({side(R['arm_at'][k])}, {1e3*R['arm_t'][k]:.1f} ms), root of the arm {R['root'][k]:.0f} Nmm | steel {R['steel'][k]:.0f} Nmm = {100*R['steel'][k]/M_EL:.0f} % of its limit ({side(R['steel_at'][k])}, {1e3*R['steel_t'][k]:.1f} ms), at the shoulder {R['opens'][k]:.0f} opening, {R['closes'][k]:.0f} closing | hinge {100*R['hinge'][k]:.0f} %, past its ends {np.degrees(R['past'][k]).round(1).tolist()} degrees | cups stay {opened_by(R['bent'][k]):+.1f} mm | open {R['apart'][k]:+.0f} {R['close'][k]:+.0f} mm, floor on band {R['floor'][k]:.0f} N, energy error {err:.1f} %")
        res[n] = dict(arm=float(R['arm'][k]/STRONG), steel=float(R['steel'][k]/M_EL), opens=float(R['opens'][k]), closes=float(R['closes'][k]), hinge=float(R['hinge'][k]), past=np.degrees(R['past'][k]).round(1).tolist(), root=float(R['root'][k]), stays=opened_by(R['bent'][k])); print('   ', words(n, k, R))
        if not ONLY: put(out/f'landing_{n}.json', json.dumps({'model': model(), 'title': TITLE[n], 'text': words(n, k, R), 'peak': round(max(res[n]['arm'], res[n]['hinge']), 2), 'parts': {'hinge': {'use': round(res[n]['hinge'], 3)}, 'arm': {'use': round(res[n]['arm'], 3)}, 'steel': {'use': round(res[n]['steel'], 3), 'stays': round(res[n]['stays'], 1)}}}, indent=1).encode())
    print('time step', f"{R['dt']:.2e}", 'after', round(time.time()-T0), 's')
    if ONLY: sys.exit()
    (ROOT/'cad/out/fea/landing.json').write_text(json.dumps(res))
    q = [np.array(f) for f in zip(*R['frames'])]                               # for fea/film.py: chain, cups, how much of its strength each joint and each hinge uses
    for k, n in enumerate(names): np.savez_compressed(ROOT/f'cad/out/fea/landing_{n}.npz', t=R['times'], pos=q[0][:, k], cup=q[1][:, k], turn=q[2][:, k], use=np.select([(JOINT == 1) | (JOINT == 4), SPRINGY], [q[3][:, k]/Z_ARM/STRONG, q[3][:, k]/M_EL], 0), hinge=q[4][:, k], rest=P0, kind=KIND, pin=PINL, out=fit.arm_out(H.e))
