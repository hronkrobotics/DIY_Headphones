"""Turns a measurement into EQ settings.
  python acoustics/fit_eq.py my_measurement.txt      REW text export or CSV: frequency, dB
  python acoustics/fit_eq.py --test                  checks the fitting on a made-up headphone
Writes <name>_eq.txt for Equalizer APO; the same numbers can be typed into any parametric EQ app."""
import sys, re, pathlib, numpy as np
from scipy.optimize import least_squares
FS = 48000; G = np.logspace(np.log10(20), np.log10(16000), 240)
# Starting target in the style of the Harman over-ear curve, drawn by hand. Only valid for an ear simulator with an outer ear, not a flat plate.
T = np.array([[20, 6], [60, 5.5], [100, 3.5], [150, 1.5], [200, .3], [500, -.5], [1000, 0], [1500, 2], [2000, 5], [3000, 9], [4000, 8], [5000, 6], [6000, 4.5], [8000, 1.5], [10000, -1], [16000, -6]])
def interp(x, y): return np.interp(np.log(G), np.log(x), y)
def biquad(kind, f0, g, q, f=G):
    A = 10**(g/40); w0 = 2*np.pi*f0/FS; c, a = np.cos(w0), np.sin(w0)/(2*q); s = 2*np.sqrt(A)*a
    if kind == 'PK': b, d = (1+a*A, -2*c, 1-a*A), (1+a/A, -2*c, 1-a/A)
    else:
        k = 1 if kind == 'LSC' else -1
        b = (A*((A+1)-k*(A-1)*c+s), k*2*A*((A-1)-k*(A+1)*c), A*((A+1)-k*(A-1)*c-s)); d = ((A+1)+k*(A-1)*c+s, -k*2*((A-1)+k*(A+1)*c), (A+1)+k*(A-1)*c-s)
    z = np.exp(-2j*np.pi*f/FS); return 20*np.log10(abs((b[0]+b[1]*z+b[2]*z*z)/(d[0]+d[1]*z+d[2]*z*z)))
KINDS = ['LSC']+['PK']*7+['HSC']
def total(p): return sum(biquad(k, 10**p[3*i], p[3*i+1], p[3*i+2]) for i, k in enumerate(KINDS))
def smooth(y): k = np.hanning(9); k /= k.sum(); return np.convolve(np.pad(y, 4, 'edge'), k, 'valid')
def fit(freq, db):
    m = smooth(interp(freq, db)); need = interp(*T.T)-m; mid = (G > 300) & (G < 1500); need = np.clip(need-need[mid].mean(), -12, 8)   # never boost more than 8 dB
    x0, lo, hi = [], [], []
    for k, f0 in zip(KINDS, [90, 60, 180, 500, 1400, 3000, 5000, 8000, 9000]):
        x0 += [np.log10(f0), .1, .7]; lo += [np.log10(max(20, f0/2.5)), -12, .4 if k == 'PK' else .5]; hi += [np.log10(min(14000, f0*2.5)), 8, 4 if k == 'PK' else .9]
    w = np.where(G > 8000, .4, 1.)                                      # above 8 kHz a measurement changes with every reseat
    r = least_squares(lambda p: (total(p)-need)*w, x0, bounds=(lo, hi), max_nfev=150); e = (total(r.x)-need)[G < 8000]
    return r.x, need, float(np.sqrt((e**2).mean()))
def text(p):
    pre = -max(0, total(p).max())-.5; o = [f'Preamp: {pre:.1f} dB']
    return '\n'.join(o+[f'Filter {i+1}: ON {k} Fc {10**p[3*i]:.0f} Hz Gain {p[3*i+1]:.1f} dB Q {p[3*i+2]:.2f}' for i, k in enumerate(KINDS)])
def load(path):
    rows = [[float(v) for v in re.split(r'[\s,;]+', l.strip())[:2]] for l in open(path) if re.match(r'\s*\d', l)]; return np.array(rows).T
if __name__ == '__main__':
    if '--test' in sys.argv:
        rng = np.random.default_rng(1); y = interp(*T.T)-biquad('PK', 180, 6, .8)*-1-biquad('PK', 3200, 7, 1.5)+biquad('PK', 6500, 6, 3)-biquad('LSC', 60, 6, .7)+rng.normal(0, .4, G.size)
        p, need, e = fit(G, y); before = float(np.sqrt((need[G < 8000]**2).mean())); print(text(p)); print(f'error before {before:.1f} dB, after {e:.2f} dB'); assert e < 1.0 < before
    else:
        src = pathlib.Path(sys.argv[1]); p, need, e = fit(*load(src)); out = src.with_name(src.stem+'_eq.txt'); out.write_text(text(p)); print(text(p)); print(f'left over error {e:.1f} dB, saved {out}')
