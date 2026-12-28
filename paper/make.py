"""Numbers, tables, charts and pictures of the paper, all taken from the result files of the project.
    .venv/Scripts/python paper/make.py [numbers] [charts] [pictures] [sheets]        without a name: all four
    cd paper && latexmk -pdf -interaction=nonstopmode ROOK_paper.tex
Measured values go into paper/measurements.csv, one line for each reading. The table of the tests fills itself from there."""
import csv, json, math, pathlib, re, statistics, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent; HERE = ROOT/'paper'; FIG = HERE/'fig'; FIG.mkdir(exist_ok=True); sys.path[:0] = [str(ROOT/'cad'), str(ROOT/'acoustics'), str(ROOT/'fea')]
read = lambda f: json.loads((ROOT/f).read_text(encoding='utf8'))
def tex(s): return re.sub(r'([%&#_])', r'\\\1', str(s)).replace('×', r'$\times$').replace('Ω', r'$\Omega$').replace('µ', r'\textmu{}').replace('°', r'\textdegree{}').replace('−', '--').replace('–', '--')
def write(name, text): (HERE/name).write_text('% written by paper/make.py\n'+text, encoding='utf8', newline='\n')

# ------------------------------------------------------------------------------------------------ results
R = {f.stem: json.loads(f.read_text(encoding='utf8')) for f in (ROOT/'fea/results').glob('*.json')}
MESH = R.get('mesh', {}).get('tests', {})
NAMES = dict(shoulder='shoulder', cover='lid', steel='steel strip', arm='arm', socket_in='inner hinge half', socket_out='outer hinge half', shell='shell', face='outer plate', baffle='baffle', usb='charger holder', cradle='battery holder', clamp='clamp ring', pad='hinge pad')
part = lambda n: next((v for k, v in NAMES.items() if n.startswith(k)), None)
def worst(key):
    "share of its strength that the hardest working printed part or steel strip uses, and which one. For falls of a cup: away from joints"
    d = R[key]; fall = key.startswith('drop_'); q = {n: p['away'] if fall else p['use'] for n, p in d['parts'].items() if part(n)}; n = max(q, key=q.get); return max(d['peak'], q[n]), part(n)
LOADS = [
 ('Every day', [
  ('band_worn', 'Worn on an average head', 'cups spread to the average head'), ('band_open', 'Put on a wide head', 'each cup 17 mm further out than the wide head needs'), ('band_pocket', 'Steel in its slot', 'one end loose in its slot, bent as in the line above'),
  ('band_lock', 'Pull at a strip', '30 N outwards and inwards'), ('hinge_clamp', 'Hinge screws tightened', '16 N for each screw'), ('cup_button', 'Buttons pressed hard', '30 N on a button, 40 N on the switch'), ('cup_usb', 'Rough hands on the plug', '40 N pushed in, 20 N sideways and up'),
  ('cup_cushion', 'Cushion pulled off', '60 N on the 14 magnets'), ('cup_screw', 'Baffle screw overtightened', '300 N on its post')]),
 ('Rough use', [
  ('band_twist', 'Band twisted', 'one cup held, the other pushed 31 mm to the front'), ('arm_out', 'Cup pushed sideways', '25 N outwards and inwards, arm fully out'), ('arm_front', 'Cup pushed to the front', '25 N to the front and to the back, arm fully out'),
  ('arm_pull', 'Cup pulled down', '80 N against the stop screw'), ('hinge_stop', 'Cup tilted too far', '9.8 N at the lower edge, to both sides'), ('cup_thumb', 'Thumb on the outer plate', '50 N in the middle'), ('cup_bag', 'Heavy load on a cup', '300 N on the outer plate, cup on its cushion')]),
 ('One cup falls 1.2 m', [
  ('drop_face', 'On its outer plate', 'left cup with its contents, wooden floor'), ('drop_front', 'On its front', 'the same'), ('drop_top', 'On the corner at the hinge', 'the same'), ('drop_bottom', 'On its buttons', 'the same')])]
LAND = [('landing_top', 'On the headband', 'top'), ('landing_tilt', 'On the headband, at a slant', 'tilt'), ('landing_side', 'Flat on one cup', 'side'), ('landing_upright', 'Upright on both cups', 'upright')]
crack = lambda key: 120/R[key]['peak']**2                                      # cm. The model is linear, so the load grows with the speed on the floor, the square root of the height

def numbers():
    V = {}; rep, fit, roll, lev, bass, tol = (read(f) for f in ('cad/out/report.json', 'cad/out/fit.json', 'cad/out/roll.json', 'electrical/levels.json', 'acoustics/model.json', 'cad/out/tolerances.json'))
    V.update({f'cad.{k}': rep[k] for k in ('total', 'right', 'left', 'band', 'air_right', 'air_left', 'well', 'steel_length', 'steel_radius', 'mesh_length', 'width', 'height', 'tool', 'wire_m')}); V.update({f'cad.{k}': f'{v:.0f}' for k, v in rep['plastic'].items()}); V['cad.plastic'] = round(sum(rep['plastic'].values())+rep['tool'], -1).__format__('.0f')
    for h in ('small', 'average', 'large', 'drawn'): V.update({f'fit.{h}.{k}': v for k, v in fit[h].items()})
    V.update({f'fit.bend.{k}': v for k, v in fit['bend'].items()}); V.update({f'roll.{s}.{k}': v for s, q in roll.items() for k, v in q.items()})
    import params as p
    for h, (w, t) in p.HEADS.items(): V[f'head.{h}'] = rf'{w}\,$\times$\,{t}'
    V.update({'head.min_w': p.HEADS['small'][0], 'head.max_w': p.HEADS['large'][0], 'head.min_h': p.HEADS['small'][1], 'head.max_h': p.HEADS['large'][1], 'head.drawn': rf'{p.DRAWN[0]}\,$\times$\,{p.DRAWN[1]}', 'steel.EI': f'{2*p.STEEL_E*p.STEEL[0]*p.STEEL[1]**3/12/1e5:.2f}'})
    V.update({'level.with': lev['chosen_10k_1k']['dB'], 'level.without': lev['no_resistors']['dB'], 'level.quiet': lev['chosen_10k_1k_quieter_driver']['dB'], 'level.volt': lev['chosen_10k_1k']['v'], 'level.wh': lev['wh']}); V.update({f'hours.{k}': v for k, v in lev['hours'].items()})
    for k, n in (('leak', 'Small leak, for example glasses'), ('vent', 'Open vent hole'), ('half', 'Half as much air in the cup'), ('felt', 'Vent hole with felt')): V.update({f'bass.{k}.{q}': f'{v:.1f}'.replace('-', '--') for q, v in bass[n].items()})
    V['fea.force'] = R['band_worn']['text'].split('about ')[1].split(' N')[0]; V['fea.force_diff'] = f"{100*(1-float(V['fea.force'])/fit['average']['force_N']):.0f}"
    for _, rows in LOADS:
        for key, *_ in rows: u, n = worst(key); V[f'use.{key}'], V[f'part.{key}'] = f'{100*u:.0f}', n; key in MESH and V.update({f'larger.{key}': f"{100*MESH[key]['larger']:.0f}", f'change.{key}': f"{100*MESH[key]['change']:+.0f}".replace('-', '--')})
        for key, *_ in rows:
            if key.startswith('drop_'): V[f'height.{key[5:]}'] = f'{crack(key):.0f}'
    H = R['landing_height']; V.update({f'height.{k}.{q}': v for k in ('top', 'tilt', 'side', 'upright') for q, v in H[k].items() if v}); V.update({'limit.lock': f"{30/R['band_lock']['peak']:.0f}", 'limit.pull': f"{80/R['arm_pull']['peak']:.0f}", 'limit.tilt': f"{9.81/R['hinge_stop']['peak']:.1f}", 'use.upright.steel': f"{100*R['landing_upright']['parts']['steel']['use']:.0f}"})
    V.update({'limit.side': re.search(r'about (\d+) N to', R['arm_out']['text']).group(1) if re.search(r'about (\d+) N to', R['arm_out']['text']) else '??', 'limit.front': re.search(r'about (\d+) N to', R['arm_front']['text']).group(1) if re.search(r'about (\d+) N to', R['arm_front']['text']) else '??'})
    if MESH: c = [abs(q['change']) for q in MESH.values()]; V.update({'mesh.factor': R['mesh']['factor'], 'mesh.n': len(c), 'mesh.max': f'{100*max(c):.0f}', 'mesh.median': f'{100*statistics.median(c):.0f}', 'mesh.in15': sum(q <= .15 for q in c), 'mesh.second': f'{100*sorted(c)[-2]:.0f}', **{f'finer.{k}': f"{100*q['finer']:.0f}" for k, q in MESH.items() if 'finer' in q}})
    V.update({'tol.draws': f"{tol['assumptions']['draws']:,}", 'tol.bad': f"{100*max(q.get('share_bad') or 0 for q in tol['tuned'].values()):.1f}", 'tol.rough_seal': f"{100*tol['rough']['e_seal_squeeze']['share_bad']:.0f}", 'tol.rough_screw': f"{100*tol['rough']['g_screw_position']['share_bad']:.0f}", 'tol.n': sum('share_bad' in q for q in tol['tuned'].values())})
    import fit as F; from scipy.optimize import fsolve; from scipy.stats import f as Fd; w, h = p.HEADS['average']; EI, t = F.EI, p.STEEL[1]
    def force(k=1., bend=p.BEND_R, w=w):
        F.EI = EI*k; q = fsolve(lambda q: (lambda c: (c.width-(w/2+F.FOAM+F.PIN_Z), c.top-(h+F.ABOVE)))(F.Curve(q[1], q[0], bend)), (4.5, 75.))[0]; F.EI = EI; return float(q)
    base = force(); assert abs(base-fit['average']['force_N']) < .06; pct = lambda q: 100*(q/base-1); show = lambda a, b: ' to '.join(f'{x:+.1f}'.replace('-', '--') for x in (a, b))
    rows = [('Thickness of the strips', '0.77 to 0.83 mm', pct(force((.77/t)**3)), pct(force((.83/t)**3))), ('Width of the strips', '7.9 to 8.1 mm', pct(force(7.9/8)), pct(force(8.1/8))), ('Radius after bending', f'{p.BEND_R+1:.0f} to {p.BEND_R-1:.0f} mm', pct(force(bend=p.BEND_R+1)), pct(force(bend=p.BEND_R-1))), ('Stiffness of the steel', '193 GPa (stainless) to 206 GPa (carbon steel)', 0., pct(force(206000/p.STEEL_E)))]
    total = math.sqrt(sum(max(abs(a), abs(b))**2 for *_, a, b in rows)); write('tab_budget.tex', ''.join(f'{n} & {q} & {show(a, b)} \\\\ \\hline\n' for n, q, a, b in rows)+f'\\textbf{{Together}} (root of the sum of squares) & & $\\pm${total:.0f} \\\\ \\hline\n')
    size = lambda r: next(n for n in range(3, 999) if Fd.ppf(.95, n-1, n-1)*Fd.ppf(.8, n-1, n-1) <= r*r)               # readings per group for which a one-sided F test finds this ratio of two standard deviations with a chance of 80 %
    V.update({'budget.total': f'{total:.0f}', 'budget.block': f'{abs(force(w=w+.5)-base):.2f}', 'n.ratio2': size(2), 'n.ratio15': size(1.5), 'fit.travel': f"{fit['large']['arm_mm']-fit['small']['arm_mm']:.0f}", 'bass.leak.30.abs': f"{abs(bass['Small leak, for example glasses']['30']):.0f}"})
    B = R['bench']; dev = [abs(b['ours']/b['known']-1) for b in B]; V.update({'bench.max': f'{100*max(dev):.1f}', 'bench.n': len({b['case'] for b in B if b['case']}), 'bench.values': len(B)}); V['model'] = R['drop_bottom']['model']
    write('numbers.tex', ''.join(f'\\rookdef{{{k}}}{{{v}}}\n' for k, v in sorted(V.items(), key=lambda q: q[0])))

    # --- table: checks against known answers
    fix = {'tip moves mm': 'Movement of the tip, mm', 'stress near x = 20 MPa': 'Stress near the wall, MPa', 'gets longer mm': 'Stretch, mm', 'strength used': 'Share of strength used', 'tip sinks mm': 'Tip sinks, mm', 'tip comes closer mm': 'Tip comes closer, mm', 'pressure MPa': 'Pressure, MPa', 'closes the 0.1 mm gap: moves mm': 'Closes a gap of 0.1 mm: movement, mm', 'foot moves mm': 'Movement of the foot, mm', 'force at the wall N': 'Force at the wall, N', 'force N': 'Force on the floor, N', 'touches the floor for ms': 'Time on the floor, ms'}
    case = {'bar bent by 5 N': 'Bar bent by 5 N', 'pulled across its layers, 10 MPa': 'Bar pulled across its layers, 10 MPa', 'strongly bent spring': 'Spring bent to half its length', 'block set down on another, 640 N': 'Block pressed on a block, 640 N', 'spring wedged in a stiff block': 'Spring wedged in a stiff block', 'bar falls 1.2 m on its end': 'Bar falls 1.2 m on its end'}
    digits = lambda x: f'{x:.0f}' if x >= 100 else f'{x:.2f}' if x >= 5 else f'{x:.3f}'
    write('tab_bench.tex', ''.join(f"{case.get(b['case'], b['case'])} & {fix.get(b['what'], b['what'])} & {digits(b['ours'])} & {digits(b['known'])} & {100*(b['ours']/b['known']-1):+.1f} \\\\".replace('-', '--').replace('+0.0', '0.0').replace('--0.0', '0.0')+('\\hline\n' if i+1 == len(B) or B[i+1]['case'] else '\n') for i, b in enumerate(B)))
    # --- table: strength
    t = ''
    for head, rows in LOADS:
        t += f'\\multicolumn{{6}}{{|l|}}{{\\textit{{{head}}}}} \\\\ \\hline\n'
        for key, name, load in rows: m = MESH.get(key); t += f"{name} & {load} & {V['part.'+key]} & \\textbf{{{V['use.'+key]}}} & {V['larger.'+key] if m else '--'} & {V['change.'+key] if m else '--'} \\\\ \\hline\n"
    write('tab_strength.tex', t)
    # --- table: falls of the pair
    pc = lambda u: 'past the limit' if u > 1 else f'{100*u:.0f}\\,\\%'; t = ''; low = lambda h: '10 or less' if h == 10 else h          # 10 cm is the lowest fall that was calculated
    for key, name, k in LAND: q = {n: p['use'] for n, p in R[key]['parts'].items()}; h = H[k]; t += f"{name} & {pc(q['hinge'])} & {pc(q['arm'])} & {pc(q['steel']) if q['steel'] < .99 or q['steel'] > 1 else 'at the limit'} & {h['hinge'] or 'above 120'} & {low(h['steel']) or 'above 120'} \\\\ \\hline\n"
    write('tab_landing.tex', t)
    # --- table: parts list, from BOM.md
    KIND = [('bluetooth', 'Semi-conductor'), ('driver', 'Other: transducer'), ('foam', 'Polymer'), ('battery', 'Other: lithium cell'), ('audio\\_board', 'Semi-conductor'), ('charger', 'Semi-conductor'), ('switch', 'Metal'), ('button', 'Metal'), ('aux', 'Metal'), ('gauge', 'Semi-conductor'), ('audio\\_board', 'Other: passive parts'), ('cable', 'Metal, polymer'), ('plug', 'Metal, polymer'), ('cable\\_band', 'Polymer'), ('shrink, tie', 'Polymer'), ('holders', 'Metal'), ('steel', 'Metal'), ('tool', 'Metal'), ('inserts', 'Metal'), ('screws, spacers, oring', 'Metal, polymer'), ('seal', 'Polymer'), ('printed parts', 'Polymer, composite')]
    SOURCE = {0: 'Electronics shops, sold as XY-LA02', 1: 'Any 50 mm driver with a flat rim', 2: 'Common spare part, sold online', 3: r'\href{https://www.adafruit.com/product/2011}{Adafruit 2011} or the same size', 4: 'Electronics shops, sold as MAX97220', 19: r'Hardware shops. Spacers: \href{https://www.digikey.ca/en/products/detail/w\%C3\%BCrth-elektronik/971060354/9488607}{W\"urth 971060354}', 16: 'Metal or model shops, 65Mn or C75S', 17: 'Hardware shops, skate shops', 21: 'Filament shops'}
    rows = [[c.strip() for c in l.strip().strip('|').split('|')] for l in (ROOT/'BOM.md').read_text(encoding='utf8').split('| Part | Qty')[1].split('**Together**')[0].splitlines()[2:] if l.count('|') > 4]; assert len(rows) == len(KIND), len(rows); t, total = '', 0
    for i, ((name, qty, about, _), (des, kind)) in enumerate(zip(rows, KIND)):
        cost = int(re.sub(r'\D', '', about)); total += cost; n = int(qty) if qty.isdigit() else 1; each = cost/n; u = f'{each:.2f}' if n > 1 else str(cost); t += f'\\texttt{{{des}}} & {tex(name)} & {tex(qty)} & {u} & {cost} & {SOURCE.get(i, "Electronics shops")} & {kind} \\\\ \\hline\n'
    assert abs(total-310) < 5, total; write('tab_bom.tex', t+f'\\multicolumn{{4}}{{|l|}}{{\\textbf{{Together, before tax and shipping}}}} & \\textbf{{{total}}} & & \\\\ \\hline\n')
    # --- table: printed parts, from BUILD.md
    rows = [[re.sub(r'`([^`]*)`', r'\\texttt{\1}', c.strip()).replace('_', '\\_') for c in l.strip().strip('|').split('|')] for l in (ROOT/'BUILD.md').read_text(encoding='utf8').split('| File | Qty | Plastic')[1].split('**Check:**')[0].splitlines()[2:] if l.count('|') > 4]
    write('tab_prints.tex', ''.join(' & '.join(tex(c).replace('\\\\_', '\\_') for c in r)+' \\\\ \\hline\n' for r in rows)); plan(V)

# ------------------------------------------------------------------------------------------------ the tests that wait for the first pair. Their limits were set before anything was measured
def plan(V):
    got = {}
    for r in csv.DictReader((HERE/'measurements.csv').open(encoding='utf8')): got.setdefault(r['test'].strip(), []).append(float(r['reading']))
    v = lambda k: V[k]
    T = [
     ('Prints', [
      ('P1', 'Strength of printed bars, PET-CF and ASA, along and across the layers', 'testing machine, ISO 527', '5 bars each', '74 and 35 MPa, 37 and 31 MPa', 'mean minus 2 SD is not below the value in the model'),
      ('P2', 'Sizes of the 14 fits in TOLERANCES.md', 'caliper, 0.01 mm, twice, turned by 90\\textdegree{}', '1 pair', 'all inside their limits', 'all inside their limits'),
      ('P3', 'Mass of the finished pair', 'scale, 1 g', '3 readings', f"{v('cad.total')} g", r'within 5\,\%')]),
     ('Headband', [
      ('B1', 'Clamping force on wooden heads of three sizes', 'load cell or scale, 0.05 N', '10, taken off each time', f"{v('fit.small.force_N')}, {v('fit.average.force_N')} and {v('fit.large.force_N')} N", r'mean within 15\,\%'),
      ('B2', 'Clamping force after 24 h on the widest head', 'the same', '3 pairs of strips', 'no change', r'less than 5\,\% lost')]),
     ('Strength', [
      ('S1', 'Loads of Table~\\ref{tab:strength}, every day and rough use, three times for 10 s', 'weights, luggage scale', '1 pair', 'no part above its limit, the hinge at it', 'no crack, less than 0.2 mm of lasting change'),
      ('S2', 'Load at the lower edge of a cup at which a hinge half breaks', 'weights, steps of 0.5 N', '5 hinges', f"{v('limit.tilt')} N", r'mean within 25\,\%'),
      ('S3', 'Height at which the pair takes damage: headband, slant, flat on a cup, upright', 'ruler, 3 falls at each height, steps of 5 cm', '3 sets of prints', f"{v('height.top.steel')}, at most {v('height.tilt.steel')}, {v('height.side.hinge')}, {v('height.bottom')} cm", 'within a factor of 1.5'),
      ('S4', 'Height at which a single cup takes damage: outer plate, front, hinge corner, buttons', 'the same, steps of 10 cm', '3 cups', f"{v('height.face')}, {v('height.front')}, {v('height.top')}, {v('height.bottom')} cm", 'within a factor of 1.5')]),
     ('Electronics', [
      ('E1', 'Output of the charger, and its own use', 'multimeter', '3 readings', '5 V', '4.9 to 5.2 V, less than 0.2 mA'),
      ('E2', r'Loudest 1 kHz tone into 33 $\Omega$', 'multimeter, AC', '3 readings', f"{v('level.volt')} V", 'never above 0.8 V'),
      ('E3', 'Direct voltage at the outputs', 'multimeter', 'each output', '0 mV', 'less than 10 mV'),
      ('E4', r'Hottest part after 10 min with 50 $\Omega$ at 5 V', 'thermocouple', '1 run', '--', r'below 50\,\textdegree{}C'),
      ('E5', 'Playing time at a fixed volume, with the measured current', 'clock, multimeter', '3 charges', f"{v('hours.80')}, {v('hours.120')} or {v('hours.160')} h at 80, 120 or 160 mA", r'within 15\,\%')]),
     ('Sound', [
      ('A1', 'Difference between the two drivers in the same baffle, 100 Hz to 5 kHz', 'microphone on the test plate', '5 seatings', '--', 'within 2 dB'),
      ('A2', 'Tape over all openings of the cup', 'the same', '5 with, 5 without', '0 dB', 'smaller than the spread of the five'),
      ('A3', 'Bass at 30 Hz with glasses', 'the same', '5 with, 5 without', f"up to {v('bass.leak.30')} dB", 'loses less than 6 dB'),
      ('A4', 'Vent: open, felt, closed, at 200 Hz', 'the same', '5 each', f"open {v('bass.vent.200')} dB, felt {v('bass.felt.200')} dB", 'no hump at 100 to 300 Hz with felt'),
      ('A5', 'Distortion at 85 and 95 dB', 'the same', '3 each', '--', r'below 1\,\% above 100 Hz, below 3\,\% at 50 Hz'),
      ('A6', 'Full chain against a plain headphone jack', 'the same', '5 each', '0 dB', 'within 0.5 dB, no hiss'),
      ('A7', 'Blind comparison with another headphone, levels within 0.5 dB', 'a second person switches', '16 trials', '--', '12 of 16')])]
    t = ''
    for head, rows in T:
        t += f'\\multicolumn{{7}}{{|l|}}{{\\textit{{{head}}}}} \\\\ \\hline\n'
        for id, what, how, n, guess, limit in rows:
            q = got.pop(id, []); m = 'not measured' if not q else f'{statistics.mean(q):.3g}'+(f' (SD {statistics.stdev(q):.2g}, n = {len(q)})' if len(q) > 1 else ''); t += f'{id} & {what} & {how} & {n} & {guess} & {limit} & {m} \\\\ \\hline\n'
    assert not got, f'unknown tests in measurements.csv: {list(got)}'; write('tab_plan.tex', t)

# ------------------------------------------------------------------------------------------------ charts
INK, SOFT, LINE, HOT, COLD = '#1b1d1f', '#4a4a4a', '#d0d0d0', '#cf4a14', '#257de0'
def style():
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    plt.rcParams.update({'font.family': 'Arial', 'font.size': 8, 'pdf.fonttype': 42, 'axes.edgecolor': '#8a8a8a', 'axes.linewidth': .6, 'axes.labelcolor': INK, 'text.color': INK, 'xtick.color': SOFT, 'ytick.color': INK, 'xtick.major.size': 2.5, 'ytick.major.size': 0, 'axes.spines.top': False, 'axes.spines.right': False, 'legend.frameon': False, 'legend.fontsize': 8}); return plt
def charts():
    plt = style(); save = lambda fig, n: (fig.savefig(FIG/f'{n}.pdf', bbox_inches='tight', pad_inches=.03, metadata={'CreationDate': None}), plt.close(fig))
    # strength used, with both sizes of the elements
    rows = [r for h, q in LOADS[:2] for r in q][::-1]; fig, ax = plt.subplots(figsize=(6.3, 3.5))
    for i, (key, name, _) in enumerate(rows):
        u = 100*worst(key)[0]; ax.plot([0, u], [i, i], color=HOT, lw=4.5, solid_capstyle='butt', zorder=2)
        if key in MESH: ax.plot(100*MESH[key]['larger'], i, 'o', ms=5, mfc='white', mec=INK, mew=1, zorder=3)
        ax.text(max(u, 100*MESH.get(key, {}).get('larger', 0))+2, i, f'{u:.0f}', va='center', color=INK)
    ax.axvline(100, color=INK, lw=.8, ls=(0, (4, 3)), zorder=1); ax.text(100, len(rows)-.35, 'limit', ha='center', va='bottom', color=INK); ax.set(xlim=(0, 118), ylim=(-.6, len(rows)-.4), xlabel='Strength used at the most loaded spot, %'); ax.set_yticks(range(len(rows)), [r[1] for r in rows]); ax.spines['left'].set_visible(False); ax.grid(axis='x', color=LINE, lw=.5); ax.set_axisbelow(True)
    ax.plot([], [], color=HOT, lw=4.5, label='elements as used'); MESH and ax.plot([], [], 'o', ms=5, mfc='white', mec=INK, mew=1, label='larger elements'); ax.legend(loc='upper center', bbox_to_anchor=(.42, -.13), ncol=2); save(fig, 'chart_strength')
    # from which height a fall does damage
    H = R['landing_height']; q = [('Pair, '+n[0].lower()+n[1:], min(v for v in (H[k]['hinge'], H[k]['steel']) if v) if H[k]['hinge'] or H[k]['steel'] else None, 'hinge' if H[k]['hinge'] and (not H[k]['steel'] or H[k]['hinge'] <= H[k]['steel']) else 'steel stays bent') for _, n, k in LAND[:3]]+[('Pair, upright on both cups', crack('drop_bottom'), 'shell, as for a single cup')]+[('Single cup, '+n[0].lower()+n[1:], crack(key), worst(key)[1]) for key, n, _ in LOADS[2][1]]; q = q[::-1]; fig, ax = plt.subplots(figsize=(6.3, 2.35))
    for i, (n, h, w) in enumerate(q): ax.plot([0, h or 120], [i, i], color=HOT if h else COLD, lw=6, solid_capstyle='butt', zorder=2); ax.text((h or 120)+1.5, i, f'{h:.0f} cm, {w}' if h else 'no damage at 120 cm', va='center')
    ax.axvline(120, color=INK, lw=.8, ls=(0, (4, 3)), zorder=1); ax.text(120, len(q)-.35, 'height of the tests', ha='center', va='bottom'); ax.set(xlim=(0, 150), ylim=(-.6, len(q)-.4), xlabel='Height at which the first part reaches its limit, cm'); ax.set_xticks(range(0, 121, 20)); ax.set_yticks(range(len(q)), [n for n, *_ in q]); ax.spines['left'].set_visible(False); ax.grid(axis='x', color=LINE, lw=.5); ax.set_axisbelow(True); save(fig, 'chart_falls')
    # clamping force
    import params as p; fit = read('cad/out/fit.json'); fig, (a, b) = plt.subplots(1, 2, figsize=(6.3, 2.2), gridspec_kw=dict(wspace=.32))
    from fit import wear; from scipy.optimize import fsolve; import numpy as np, fit as F
    w = np.linspace(128, 160, 17); a.plot(w, [wear(float(x), float(np.interp(x, [128, 145, 160], [118, 130, 145]))).F for x in w], color=HOT, lw=1.8, label='band model'); [a.plot(p.HEADS[h][0], fit[h]['force_N'], 'o', color=HOT, ms=5) for h in p.HEADS]; a.plot(p.HEADS['average'][0], float(R['band_worn']['text'].split('about ')[1].split(' N')[0]), 's', ms=5.5, mfc='white', mec=INK, mew=1.1, label='finite elements')
    a.set(xlabel='Width of the head at the ears, mm', ylabel='Force on each ear, N', ylim=(0, 6.5), xlim=(122, 166)); [a.text(p.HEADS[h][0], fit[h]['force_N']+.4, n, ha='center') for h, n in (('small', 'small'), ('average', 'average'), ('large', 'wide'))]; a.legend(loc='lower right')
    k = [int(q) for q in fit['bend']]; b.plot(k, list(fit['bend'].values()), 'o-', color=HOT, lw=1.8, ms=5); [b.text(x, y+.3, f'{y}', ha='center') for x, y in zip(k, fit['bend'].values())]; b.set(xlabel='Radius to which the strips are bent, mm', ylabel='Force on each ear, N', ylim=(0, 6.5), xticks=k)
    for x, t in ((a, 'a'), (b, 'b')): x.grid(axis='y', color=LINE, lw=.5); x.set_axisbelow(True); x.text(-.13, 1.03, t, transform=x.transAxes, fontweight='bold', fontsize=9)
    save(fig, 'chart_force')
    # bass
    from model import CASES, f, ref; fig, ax = plt.subplots(figsize=(4.6, 2.5))
    for (n, y), c, l in zip(CASES.items(), (INK, HOT, COLD, '#8a8a8a', COLD), ('-', '-', '-', '-', (0, (1, 1.4)))): ax.semilogx(f, y-ref, color=c, lw=1.6, ls=l, label={'Cushion seals well': 'good seal, vent closed', 'Small leak, for example glasses': 'leak, 4 mm wide and 15 mm long', 'Open vent hole': 'open vent', 'Half as much air in the cup': 'half the air behind the driver', 'Vent hole with felt': 'vent with felt'}[n])
    ax.set(xlim=(20, 1000), ylim=(-32, 9), xlabel='Frequency, Hz', ylabel='Level against 500 Hz, dB'); ax.set_xticks([20, 50, 100, 200, 500, 1000], ['20', '50', '100', '200', '500', '1000']); ax.minorticks_off(); ax.grid(color=LINE, lw=.5); ax.set_axisbelow(True); ax.legend(loc='lower right'); save(fig, 'chart_bass')
    # tolerances
    tol = read('cad/out/tolerances.json')['tuned']; S = [('a_arm_slides', 'Arm in the shoulder, play'), ('b_gap_after_clamping', 'Hinge halves, gap after clamping'), ('b_half_to_wall', 'Hinge half beside the shell'), ('o_nose_side', 'Nose of the hinge in its slot'), ('c_steel_width', 'Steel in the shoulder, width'), ('c_steel_thick', 'Steel in the shoulder, thickness'), ('n_steel_end', 'Steel against the end of its slot'), ('l_ear_depth', 'Ear of the lid in its notch'), ('d_steel_and_wire', 'Steel and wires in the mesh'), ('m_ridge', 'Ridge of the mesh in its groove'), ('e_seal_squeeze', 'Foam tape under the baffle, squeeze'), ('e_screw_room', 'Baffle screws in their holes'), ('f_magnet_grip', 'Magnets, squeeze of the ribs'), ('k_driver_clamped', 'Driver under its ring, squeeze'), ('g_plate_in_recess', 'Outer plate in its recess'), ('i_lid_side', 'Lid in the shoulder')][::-1]
    fig, ax = plt.subplots(figsize=(6.3, 3.4))
    for i, (k, n) in enumerate(S): q = tol[k]; ax.plot([q['worst_min'], q['worst_max']], [i, i], color='#a9a9a9', lw=1, zorder=2, solid_capstyle='butt'); ax.plot([q['p05'], q['p995']], [i, i], color=HOT, lw=4.5, zorder=3, solid_capstyle='butt'); ax.plot(q['typical'], i, 'o', ms=3.6, mfc='white', mec=INK, mew=.9, zorder=4)
    ax.axvline(0, color=INK, lw=.8, zorder=1); ax.set(xlabel='Room that is left in the fit, mm. Below zero it jams, or a joint is loose', ylim=(-.6, len(S)-.4), xlim=(-.25, 1.4)); ax.set_yticks(range(len(S)), [n for _, n in S]); ax.spines['left'].set_visible(False); ax.grid(axis='x', color=LINE, lw=.5); ax.set_axisbelow(True)
    ax.plot([], [], color='#a9a9a9', lw=1, label='worst case'); ax.plot([], [], color=HOT, lw=4.5, label='from 0.5 to 99.5 % of all builds'); ax.plot([], [], 'o', ms=3.6, mfc='white', mec=INK, mew=.9, label='middle of all builds'); ax.legend(loc='lower right'); save(fig, 'chart_tolerance')

# ------------------------------------------------------------------------------------------------ pictures of the project, for print
PICTURES = 'readme apart cutaway_labels cables wiring_left wiring_right amplifier cushion plate buttons_left buttons_right worn'.split()+['step_'+s for s in 'tool cut wires mesh shoulder_R lid magnets driver pads half_out arm half_in bluetooth_wires face_R buttons amplifier battery face_L switch charger_in ties close inserts_shell first_sound'.split()]+['test_'+s for s in 'band_open band_twist arm_out arm_pull hinge_stop cup_bag cup_usb band_lock landing_top landing_tilt landing_side landing_upright drop_face drop_front drop_top drop_bottom'.split()]
def pictures():
    from PIL import Image
    for n in PICTURES:
        im = Image.open(ROOT/f'docs/img/{n}.webp').convert('RGB'); w = 1600 if n in ('readme', 'apart', 'cutaway_labels', 'cables', 'wiring_left', 'wiring_right', 'plate') else 900; im.thumbnail((w, w), Image.LANCZOS); im.save(FIG/f'{n}.jpg', quality=86, optimize=True, dpi=(300, 300))
def sheets():
    "drawings and the wiring diagram as vector PDF, drawn by a browser"
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel='msedge'); pg = b.new_page()
        for f in [ROOT/'docs/img/wiring.svg', *(ROOT/f'docs/drawings/{n}.svg' for n in ('socket', 'shoulder', 'arm', 'steel'))]:
            s = f.read_text(encoding='utf8'); w, h = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', s).groups()); k = 1000/w; s = re.sub(r'(<svg[^>]*?) width="[^"]*" height="[^"]*"', r'\1', s, count=1).replace('<svg ', f'<svg width="{w*k:.0f}" height="{h*k:.0f}" ', 1)
            pg.set_content(f'<style>@page{{margin:0}}body{{margin:0}}svg{{display:block}}</style>{s}'); pg.pdf(path=str(FIG/f'sheet_{f.stem}.pdf'), width=f'{w*k:.0f}px', height=f'{h*k:.0f}px', print_background=True, page_ranges='1')
        b.close()
if __name__ == '__main__':
    for n in sys.argv[1:] or ('numbers', 'charts', 'pictures', 'sheets'): globals()[n]()
