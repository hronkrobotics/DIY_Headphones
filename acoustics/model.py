"""Bass model of the closed cup (valid below about 1 kHz). Driver values are ASSUMED until measured: use it to compare changes, not to predict the sound.
Run: python acoustics/model.py"""
import json, pathlib, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
RHO, C = 1.2, 343.; here = pathlib.Path(__file__).parent
f = np.logspace(np.log10(20), 3, 300); w = 2j*np.pi*f
SD, FS, MMS, QMS, PAPER = 12.6e-4, 80., .35e-3, 2.0, 1.1e6              # 40 mm working diameter, assumed resonance, mass, damping, resistance of the damping paper on the back of the driver
def tube(d_mm, l_mm, r=0):
    a = np.pi*(d_mm/2000)**2; L = l_mm/1000+.85*d_mm/1000
    return 8*1.81e-5*L/(np.pi*(d_mm/2000)**4)+r+w*RHO*L/a
def ear(rear_cc=131, vent=None, vent_r=0, leak=None, front_cc=48):                       # air behind the driver from cad/report.py, air in the cushion minus the ear
    k = MMS*(2*np.pi*FS)**2; zm = MMS*2*np.pi*FS/QMS+w*MMS+k/w
    y = lambda cc: w*cc*1e-6/(RHO*C*C)
    zf = 1/(y(front_cc)+(1/tube(*leak) if leak else 0)); zr = PAPER+1/(y(rear_cc)+(1/tube(*vent, vent_r) if vent else 0))
    return 20*np.log10(abs(zf/(zm+SD**2*(zf+zr))*SD))
base = ear(); ref = base[np.argmin(abs(f-500))]
CASES = {'Cushion seals well': base, 'Small leak, for example glasses': ear(leak=(4, 15)), 'Open vent hole': ear(vent=(2.5, 1.8)), 'Half as much air in the cup': ear(rear_cc=65), 'Vent hole with felt': ear(vent=(2.5, 1.8), vent_r=3e7)}
if __name__ == '__main__':
    plt.rcParams.update({'font.family': ['Segoe UI', 'DejaVu Sans'], 'font.size': 11}); fig, ax = plt.subplots(figsize=(8.4, 4.5), dpi=200); res = {}; ink, soft = '#1f2329', '#6b7280'; fig.patch.set_facecolor('#fcfcfb'); ax.set_facecolor('#fcfcfb')
    for n, y in CASES.items(): res[n] = {str(q): round(float((y-ref)[np.argmin(abs(f-q))]), 1) for q in (30, 60, 100, 200)}
    for (n, y), c in zip(list(CASES.items())[:4], ('#257de0', '#f47230', '#00b894', '#f2a600')): ax.semilogx(f, y-ref, label=n, color=c, lw=2, solid_capstyle='round')
    ax.set(xlim=(20, 1000), ylim=(-32, 9)); ax.set_xticks([20, 50, 100, 200, 500, 1000], ['20 Hz', '50', '100', '200', '500', '1000']); ax.set_yticks([-30, -20, -10, 0], ['\u221230 dB', '\u221220', '\u221210', '0']); ax.minorticks_off(); ax.grid(axis='y', color='#e5e7eb', lw=.8); ax.set_axisbelow(True); ax.tick_params(length=0, colors=soft)
    [ax.spines[k].set_visible(False) for k in ('top', 'right', 'left')]; ax.spines['bottom'].set_color('#c9ced6'); ax.annotate('A leak takes away the bass', (42, -20), (46, -24), color=ink, fontsize=11, va='center')
    fig.suptitle('What changes the bass', x=.065, y=.975, ha='left', fontsize=15, fontweight='bold', color=ink); fig.text(.065, .885, 'Calculated, compared with 500 Hz. The driver values are assumed, so trust the direction, not the numbers.', color=soft, fontsize=10.5); ax.legend(frameon=False, fontsize=10.5, ncols=4, loc='upper left', bbox_to_anchor=(-.06, 1.1), handlelength=1.3, columnspacing=1.4, labelcolor=ink)
    fig.subplots_adjust(left=.085, right=.96, bottom=.09, top=.77); fig.savefig(here.parent/'docs/img/bass.png', facecolor=fig.get_facecolor()); print(json.dumps(res)); (here/'model.json').write_text(json.dumps(res, indent=1))
