"""Starts the studio and lays the pictures on their background.  python render/shoot.py jobs.json"""
import json, subprocess, sys, pathlib, tempfile, numpy as np
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parent.parent; PY = ROOT/'.venv-blender/Scripts/python.exe'
def rgb(c): return np.array([int(c[i:i+2], 16) for i in (1, 3, 5)], float)
def develop(im, j, shadow=None):
    "the object over its shadow over the background: none, one colour, or two for a soft fall-off (with a little noise, so that no bands show)"
    q = np.asarray(im.convert('RGBA'), float)/255; c, a = q[..., :3], q[..., 3:]; s = np.asarray(shadow.convert('RGBA'), float)[..., 3:]/255*j.get('shade', .5) if shadow else np.zeros_like(a); bg = j.get('bg')
    if not bg:                                                                       # no background: the shadow fades out before the edge of the picture
        h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(x, w-1-x)/(.2*w), np.minimum(y, h-1-y)/(.13*h)).clip(0, 1); s = s*(e*e*(3-2*e))[..., None]; A = a+s*(1-a); return Image.fromarray((np.concatenate([c*a/np.maximum(A, 1e-6), A], 2)*255).round().astype('u1'))
    top, low = map(rgb, bg if isinstance(bg, list) else [bg, bg]); t = np.linspace(0, 1, im.height)[:, None, None]; b = top*(1-t)+low*t; o = 255*c*a+(1-a)*(1-s)*b+np.random.default_rng(1).uniform(-.5, .5, (*a.shape[:2], 1))
    return Image.fromarray(o.round().clip(0, 255).astype('u1'))
def shoot(jobs):
    "renders the jobs and returns the places of their marks, {picture: {mark: [x, y]}} as parts of the width and height"
    f = pathlib.Path(tempfile.mkdtemp())/'jobs.json'; f.write_text(json.dumps(jobs)); r = subprocess.run([str(PY), str(ROOT/'render/studio.py'), str(f)], capture_output=True, text=True, encoding='utf8', errors='replace', cwd=ROOT)
    if r.stdout.count('PHOTO') != len(jobs): print(r.stdout[-1500:], r.stderr[-2500:]); sys.exit(1)
    for j in jobs:
        for p in ([j['path'] % i for i in range(len(j.get('frames') or j['order']))] if '%' in j['path'] else [j['path']]): im = Image.open(ROOT/p); im.load(); f = ROOT/(p[:-4]+'_shadow.png'); sh = Image.open(f) if f.exists() else None; develop(im, j, sh).save(ROOT/p); sh and (sh.close(), f.unlink())
    m = {}
    for l in r.stdout.splitlines():
        if l.startswith('MARK '): p, k, x, y = json.loads(l[5:]); m.setdefault(p, {})[k] = [x, y]
    return m
if __name__ == '__main__': print(shoot(json.load(open(sys.argv[1], encoding='utf8'))))
