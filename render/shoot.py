"""Starts the studio and lays the pictures on their background.  python render/shoot.py jobs.json"""
import hashlib, io, json, subprocess, sys, pathlib, tempfile, time, numpy as np
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parent.parent; PY = ROOT/'.venv-blender/Scripts/python.exe'
def rgb(c): return np.array([int(c[i:i+2], 16) for i in (1, 3, 5)], float)
RAW = ROOT/'cad/out/raw'                                                     # pictures and films that others are made from. Nobody sees them, so they stay out of docs/
def keep(im, f, **k):
    "saves a picture. Windows refuses for a moment while another program looks at the old one, so it tries again"
    b = io.BytesIO(); im.save(b, pathlib.Path(f).suffix[1:].replace('jpg', 'jpeg'), **k); put(f, b.getvalue()); stamp(f)
def put(f, data):
    for n in range(20):
        try: return pathlib.Path(f).write_bytes(data)
        except OSError: time.sleep(.5)
    raise OSError(f'cannot write {f}')
def model():
    "a short name for the state of the model. It changes as soon as a part gets another weight or size"
    return hashlib.sha1(json.dumps(json.loads((ROOT/'cad/out/report.json').read_text(encoding='utf8')), sort_keys=True).encode()).hexdigest()[:8]
def stamp(f, like=None):
    "notes which state of the model a picture or film of the website shows (render/made.json). site/check.py refuses old ones. like: the picture that this one was drawn from"
    f = pathlib.Path(f).resolve(); book = ROOT/'render/made.json'
    if ROOT/'docs' in f.parents or f.parent == RAW: old = json.loads(book.read_text()) if book.exists() else {}; old[f.name] = old.get(like, '?') if like else model(); put(book, json.dumps(old, indent=1, sort_keys=True).encode())
def ffmpeg(): return subprocess.run([str(PY), '-c', 'import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())'], capture_output=True, text=True).stdout.strip()
def clip(name, x, y, w, still=0):
    "a small copy of a film for the strip on top of the front page: this part of it, 3:2, w wide, and a still picture. A film of a test is white around the part and gets the grey of the others"
    t = pathlib.Path(tempfile.mkdtemp()); d = ROOT/'docs'; cut = f'crop={w}:{round(w/3)*2}:{x}:{y},scale=600:400:flags=lanczos'+(',lutrgb=r=val*.925:g=val*.93:b=val*.945' if name.startswith('test_') else ''); src = next(q for q in (RAW/f'{name}.mp4', d/f'video/{name}.mp4') if q.exists()); run = lambda *a: subprocess.run([ffmpeg(), '-y', '-loglevel', 'error', '-i', str(src), '-vf', cut, *a], check=True)
    run('-an', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '25', '-preset', 'slow', '-movflags', '+faststart', str(t/'c.mp4')); run('-ss', str(still), '-frames:v', '1', str(t/'c.png'))
    put(d/f'video/clip_{name}.mp4', (t/'c.mp4').read_bytes()); stamp(d/f'video/clip_{name}.mp4', f'{name}.mp4'); keep(Image.open(t/'c.png').convert('RGB'), d/f'img/clip_{name}.webp', quality=84, method=6); stamp(d/f'img/clip_{name}.webp', f'{name}.mp4')
def movie(frames, f, fps=24):
    "pictures to a film that every browser plays"
    exe = ffmpeg(); t = pathlib.Path(tempfile.mkdtemp())/'film.mp4'; p = None
    for im in frames:
        im = (im if isinstance(im, Image.Image) else Image.open(im)).convert('RGB'); im = im.crop((0, 0, im.width//2*2, im.height//2*2))
        if p is None: p = subprocess.Popen([exe, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{im.width}x{im.height}', '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '21', '-preset', 'slow', '-movflags', '+faststart', str(t)], stdin=subprocess.PIPE)
        p.stdin.write(im.tobytes())
    p.stdin.close(); assert p.wait() == 0; put(f, t.read_bytes()); t.unlink(); stamp(f)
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
