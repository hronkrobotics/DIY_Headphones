"""Does the toolbox give the right answers? Five cases with known results:   python fea/bench.py"""
import subprocess, sys, pathlib, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent)); ISO = dict(E=5300., Ez=5300., nu=0., S=74., Sz=35., rho=1.29e-9); CF = dict(E=5300., Ez=2200., nu=.38, S=74., Sz=35., rho=1.29e-9)
end = lambda x: lambda c, n, w: (abs(c[:, 0]-x) < .1) & (abs(n[:, 0]) > .9)
def bend():
    from solid import Model, box
    m = Model([[box((0, 0, 0), (60, 9, 3))]], dict(wall=end(0), tip=end(60)), edge=1.5, mats={0: ISO}); r = m.press({'wall': 'xyz'}, {'tip': (0, 0, -5)}); d = abs(r.u[np.abs(m.V[:, 0]-60) < .1, 2].mean()); k = (np.abs(m.V[m.T].mean(1)[:, 0]-20) < 3); k = np.abs(m.V[m.nv, 0]-20) < 1; s = r.st[k, 0].max(); return ('bar bent by 5 N', 'tip moves mm', d, 5*60**3/3/5300/(9*27/12)), ('', 'stress near x = 20 MPa', s, 5*(60-m.V[m.nv][k][r.st[k, 0].argmax()][0])/(9*9/6))
def layers():
    from solid import Model, box
    m = Model([[box((0, 0, 0), (40, 8, 8), (1, 0, 0))]], dict(wall=end(0), tip=end(40)), edge=2, mats={0: CF}); r = m.press({'wall': 'x'}, {'tip': (640, 0, 0)}, springs={'wall': (0, 1, 1)}); d = r.u[np.abs(m.V[:, 0]-40) < .1, 0].mean(); return ('pulled across its layers, 10 MPa', 'gets longer mm', d, 40*10/2200), ('', 'strength used', r.peak, 10/35)
def large():
    from solid import Model, box
    I = 9*2.8**3/12; P = 2*5300*I/100**2; m = Model([[box((0, 0, 0), (100, 9, 2.8))]], dict(wall=end(0), tip=end(100)), edge=2, mats={0: ISO}); r = m.press({'wall': 'xyz'}, {'tip': (0, 0, -P)}, large=True, steps=5); k = np.abs(m.V[:, 0]-100) < .1; return ('strongly bent spring', 'tip sinks mm', -r.u[k, 2].mean(), 49.35), ('', 'tip comes closer mm', -r.u[k, 0].mean(), 16.06)
def contact():
    from solid import Model, box
    m = Model([[box((0, 0, 0), (12, 12, 6))], [box((2, 2, 6.1), (10, 10, 12))]], dict(floor=lambda c, n, w: n[:, 2]*(c[:, 2] < .1) < -.9, top=lambda c, n, w: n[:, 2]*(c[:, 2] > 11.9) > .9, below=lambda c, n, w: (n[:, 2] > .9) & (c[:, 2] < 6.5), above=lambda c, n, w: (n[:, 2] < -.9) & (c[:, 2] > 5)), edge=2, mats={0: ISO, 1: ISO})
    r = m.press({'floor': 'xyz'}, {'top': (0, 0, -640)}, contact=[('above', 'below')], springs={'top': (1, 1, 0)}); k = m.no == 1; s = -(r.st[k, 1]*m.nw[k]).sum()/m.nw[k].sum(); return ('block set down on another, 640 N', 'pressure MPa', s, 10.), ('', 'closes the 0.1 mm gap: moves mm', -r.u[m.V[:, 2] > 11.9, 2].mean(), .1+10*5.9/5300+.008)
def joint():
    "a spring 2.8 mm thick, wedged 15 mm deep into a loose stiff block (0.1 mm air), the block is pushed sideways 100 mm below"
    from solid import Model, box, shift
    import trimesh; I = 9*2.8**3/12; s = trimesh.boolean.difference([trimesh.creation.box(bounds=[(60, -4, -100), (80, 13, 6)]), trimesh.creation.box(bounds=[(59, -.1, -.1), (75, 9.1, 2.9)])], engine='manifold'); block = np.array(s.vertices), np.array(s.faces), np.array([0, 1., 0]), 'block'
    inside = lambda c: (c[:, 0] > 60.2) & (c[:, 0] < 74.8) & (c[:, 1] > -.5) & (c[:, 1] < 9.5) & (c[:, 2] > -.5) & (c[:, 2] < 3.5); m = Model([[box((0, 0, 0), (75-.2, 9, 2.8), name='spring')], [block]], dict(wall=lambda c, n, w: (c[:, 0] < .1) & (n[:, 0] < -.9), tenon=lambda c, n, w: (w == 'spring') & inside(c) & (abs(n[:, 0]) < .5), pocket=lambda c, n, w: (w == 'block') & inside(c) & (abs(n[:, 0]) < .5), foot=lambda c, n, w: (w == 'block') & (c[:, 2] < -99.9)), edge=(2.5, 5), eps=.02, mats=dict(spring=ISO, block=dict(ISO, E=2e5, Ez=2e5)))
    r = m.press({'wall': 'xyz'}, {'foot': (1, 0, 0)}, contact=[('tenon', 'pocket', 500.)]); k = m.V[:, 2] < -99.9; return ('spring wedged in a stiff block', 'foot moves mm', r.u[k, 0].mean(), 101.4**2*61/5300/I), ('', 'force at the wall N', -r.force['wall'][0], 1.)
def drop():
    from solid import Model, box
    m = Model([[box((0, 0, 0), (60, 10, 10))]], {}, edge=2.5, mats={0: ISO}); r = m.drop((-1, 0, 0), 1200, dt=1e-6, tmax=1.2e-4, damp=0, zone=.5, floor=1e9); f = np.array(r.history); k = (f[:, 0] > .015) & (f[:, 0] < .05); on = f[f[:, 1] > 200, 0]; return ('bar falls 1.2 m on its end', 'force N', f[k, 1].mean(), 4852*(5300*1.29e-9)**.5*100), ('', 'touches the floor for ms', on.max()-on.min(), .1184/2)
if __name__ == '__main__':
    if len(sys.argv) > 1:
        for t, w, a, b in globals()[sys.argv[1]](): print(f'{t:36s}{w:34s}{a:9.5g}  known {b:9.5g}  {100*(a/b-1):+5.1f} %')
    else:
        q = [subprocess.Popen([sys.executable, __file__, n], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for n in ('bend', 'layers', 'large', 'contact', 'joint', 'drop')]
        L = [l for p in q for l in p.communicate()[0].strip().splitlines()[-6:]]; print('\n'.join(L)); R = [l for l in L if '  known ' in l]; assert len({l[:36] for l in R if l[:36].strip()}) == 6, 'one of the cases did not finish'
        import json; rows = [dict(case=l[:36].strip(), what=l[36:70].strip(), ours=float(l[70:79]), known=float(l.split('known')[1].split()[0])) for l in R]
        (pathlib.Path(__file__).parent/'results/bench.json').write_text(json.dumps(rows, indent=1), encoding='utf8')
