"""Draws the fabric textures (10 mm x 10 mm tiles): knit for cushion and headband, open mesh for the basket floor."""
import numpy as np, pathlib
from PIL import Image
OUT = pathlib.Path(__file__).resolve().parent.parent/'cad/out/tex'; OUT.mkdir(parents=True, exist_ok=True); PX = 1024
def save(n, a): Image.fromarray((np.clip(a, 0, 1)*255).astype('u1')).save(OUT/n)
def normal(h, k):
    gx, gy = (np.roll(h, -1, 1)-np.roll(h, 1, 1))*k, (np.roll(h, -1, 0)-np.roll(h, 1, 0))*k; n = np.dstack([-gx, gy, np.ones_like(h)]); return n/np.linalg.norm(n, axis=2, keepdims=True)*.5+.5
def sports(cols=8, rows=10):
    "knitted sports mesh: small holes in staggered rows, threads around them"
    y, x = np.mgrid[0:PX, 0:PX]/PX*10; w, r = 10/cols, 10/rows; d = np.full((PX, PX), 9.); rng = np.random.default_rng(2)
    for j in range(rows):
        for i in range(cols):
            cx, cy = (i+.5*(j % 2)+.25)*w, (j+.5)*r; dx, dy = (x-cx+5) % 10-5, (y-cy+5) % 10-5; q = np.sqrt((dx/(.27*w))**2+(dy/(.30*r))**2)*rng.uniform(.95, 1.06); d = np.minimum(d, q)
    f = np.fft.fftfreq(PX)*PX; k = np.hypot(*np.meshgrid(f, f)); n = np.real(np.fft.ifft2(np.fft.fft2(rng.normal(size=(PX, PX)))*np.exp(-((k-150)/70)**2))); n /= n.std()*3          # fibres
    ply = .5+.5*np.cos(2*np.pi*(x/w*3+.45*np.sin(2*np.pi*y/r))); h = 1/(1+np.exp(-(d-1.0)/.12)); body = np.clip((d-1)/1.1, 0, 1); h = h*(.62+.30*np.sin(np.pi/2*body)+.05*ply+.05*n); c = np.clip(h*1.02+.05*n-.06, 0, 1)*(d > .8); return h, c
if __name__ == '__main__':
    h, c = sports(); save('knit_h.png', h); save('knit_c.png', c); save('knit_n.png', normal(h, 9))
    # open mesh of the basket: diamond holes
    y, x = np.mgrid[0:PX, 0:PX]/PX*10; p = 10/8; u, v = (x/p+y/(p*1.0)), (x/p-y/(p*1.0)); f = lambda t: np.abs((t+.5) % 1-.5)
    d = np.minimum(f(u), f(v)); a = np.clip((.20-d)/.03, 0, 1); hm = np.sqrt(np.clip(1-(d/.2)**2, 0, 1)); save('mesh_a.png', a); save('mesh_h.png', hm); save('mesh_n.png', normal(hm, 7)); print('textures done')
