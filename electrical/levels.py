"""Loudness, input pad and battery life.  Run: python electrical/levels.py"""
import math, json, pathlib
DAC, AMP_MAX, R = 2.1, 2.0, 32.0        # V rms full scale (PCM5102A), V rms into 32 ohm at 5 V (125 mW, MAX97220), ohm
def level(rs, rsh, amp_db, sens=100.0, rin=20e3):
    p = rsh*rin/(rsh+rin); v = DAC*p/(p+rs)*10**(amp_db/20); clip = v > AMP_MAX; v = min(v, AMP_MAX); mw = v*v/R*1000
    return dict(v=round(v, 2), mW=round(mw, 1), dB=round(sens+10*math.log10(mw)), clips=clip)
def hours(mA, mAh=2000, eff=.85): return round(mAh/1000*3.7*eff/(5*mA/1000), 1)
if __name__ == '__main__':
    out = dict(no_resistors=level(1e-3, 1e9, 6, 106), chosen_10k_1k=level(10000, 1000, 6, 106), chosen_10k_1k_quieter_driver=level(10000, 1000, 6, 100), louder_4k7_1k=level(4700, 1000, 6, 106), hours={m: hours(m) for m in (80, 120, 160)}, wh=round(2*3.7, 1))      # 106 dB/mW is what the driver listing says
    for k, v in out.items(): print(k, v)
    (pathlib.Path(__file__).parent/'levels.json').write_text(json.dumps(out, indent=1))
