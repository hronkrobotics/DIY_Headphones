"""How much do the results depend on the size of the elements? Every test once more with elements 1.42 times as long, so with almost three times the volume.   .venv-fea/Scripts/python fea/mesh.py [name ...]
Without names: only compares what is there and writes fea/results/mesh.json. 
MILD: tests that find no balance with elements that long, they get a smaller step. FINE: tests that changed by more than 15 %, once more with shorter elements in the bodies that matter, run by the name 'fine'."""
import json, os, pathlib, subprocess, sys, time
ROOT = pathlib.Path(__file__).resolve().parent.parent; F, MILD = 1.42, dict(arm_out=1.2, arm_front=1.2); OLD = ROOT/'fea/results'; FINE = dict(hinge_stop='1,.6,.6,.7', arm_pull='.75')                                        # shell, inner half, outer half, arm
RUNS = dict(band_worn='band.py stretch', band_open='band.py large', band_pocket='band.py pocket', band_lock='band.py lock', band_twist='band.py twist', hinge_clamp='arm.py clamp', arm_out='arm.py sideways', arm_front='arm.py sideways', arm_pull='arm.py pull', hinge_stop='arm.py stop',
            cup_thumb='cup.py thumb', cup_button='cup.py button', cup_usb='cup.py usb', cup_bag='cup.py bag', cup_cushion='cup.py cushion', cup_screw='cup.py screw', drop_face='drop.py face', drop_front='drop.py front', drop_top='drop.py top', drop_bottom='drop.py bottom')
sys.path.insert(0, str(ROOT/'fea')); from page import part
def most(d, n): return max([d['peak']]+[q['use'] for k, q in d['parts'].items() if part(k) and not n.startswith('drop_')])          # the same number as on the strength page
read = lambda f: json.loads(f.read_text(encoding='utf8')); step = lambda n: MILD.get(n, F); new = lambda n: ROOT/f'cad/out/fea/mesh_{step(n):g}/{n}.json'
if __name__ == '__main__':
    names = [n for n in RUNS if any(n.startswith(a) for a in sys.argv[1:])]
    for run, f in dict.fromkeys([(RUNS[n], f'{step(n):g}') for n in names]+[(RUNS[n], f) for n, f in FINE.items() if 'fine' in sys.argv]):
        t = time.time(); p = subprocess.run([sys.executable, '-X', 'utf8', '-W', 'ignore', *f'fea/{run}'.split()], cwd=ROOT, env={**os.environ, 'MESH': f}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf8')
        print(f'{run} with {f}: {"done" if p.returncode == 0 else "FAILED "+p.stdout[-600:]}, {time.time()-t:.0f} s', flush=True)
    out = {}
    for n in RUNS:
        if not new(n).exists(): print(f'{n}: not calculated yet'); continue
        a, b = read(OLD/f'{n}.json'), read(new(n))
        if a['model'] != b['model']: print(f'{n}: calculated with other parts, run it again'); continue
        u, v = most(a, n), most(b, n); out[n] = dict(factor=step(n), usual=round(u, 3), larger=round(v, 3), change=round(v/u-1, 3)); model = a['model']; print(f"{n:12s} {100*u:5.0f} %  with larger elements {100*v:5.0f} %  {100*out[n]['change']:+5.0f} %")
    for n, f in FINE.items():
        if (q := ROOT/f"cad/out/fea/mesh_{'_'.join(f'{float(x):g}' for x in f.split(','))}/{n}.json").exists() and read(q)['model'] == model and n in out: out[n]['finer'] = most(read(q), n); print(f"{n} with shorter elements ({f}): {100*out[n]['finer']:.0f} %")
    (OLD/'mesh.json').write_text(json.dumps(dict(model=model, factor=F, tests=out), indent=1), encoding='utf8')
