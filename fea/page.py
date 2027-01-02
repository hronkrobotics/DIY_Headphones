"""Writes STRENGTH.md: every strength test with its load, its result from fea/results, and what was changed after it. The website takes its table and its films from here too.   python fea/page.py"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent; sys.path.append(str(ROOT/'render')); from shoot import model
def result(key):
    r = json.loads((ROOT/f'fea/results/{key}.json').read_text(encoding='utf8'))
    if r.get('model') != model(): print(f'{key} was tested with older parts: run it again')
    return r
def use(key):
    "how much of its strength the hardest working spot uses, in percent"
    r = result(key); return round(100*max([r['peak']]+[q['use'] for n, q in r['parts'].items() if part(n) and not key.startswith('drop_')]))
def exact():
    M = json.loads((ROOT/'fea/results/mesh.json').read_text(encoding='utf8'))['tests']; ch = lambda k: 100*abs(M[k]['change']); h, a = M['hinge_stop'], M['arm_pull']; c = sorted(map(ch, M)); far = {k for k in M if ch(k) > 10}; p = lambda v: f'{100*v:.0f}'
    assert far == {'hinge_stop', 'arm_pull', 'arm_out', 'drop_front', 'drop_top', 'drop_bottom'}, ('the accuracy changed: write these sentences again', far)
    return (f"- The exact numbers. The computer cuts every part into small blocks. All {len(M)} tests ran a second time with larger blocks. {len(M)-len(far)} of them moved by less than 10 %. The cup that is tilted too far went from {p(h['usual'])} to {p(h['larger'])} %, and the cup that is pulled down from {p(a['usual'])} to {p(a['larger'])} %. With smaller blocks these two gave {p(h['finer'])} and {p(a['finer'])} %, so the first numbers stand. The cup pushed sideways gave {p(M['arm_out']['larger'])} instead of {p(M['arm_out']['usual'])} %.\n"
            f"- How hard a single cup really gets hit. These four falls are rough estimates. With larger blocks three of them gave about a fifth to a quarter less, and the fall on the outer plate gave anything from 104 to 162 % in four runs. Every run ended above 100 %, so expect a crack, but do not trust the exact number or height.")
def share(key): return 'past the limit' if key.startswith('landing_') and use(key) > 100 else f'{use(key)} %'                    # how far past it nobody knows: the part is broken by then
def height(key):
    "from which height a fall breaks something. A cup alone springs back up to its limit, so its load grows with the speed on the floor, the root of the height"
    if key.startswith('drop_'): h = 120/result(key)['peak']**2; return f' That starts at a height of about {5*round(h/5)} cm.' if h < 120 else ''
    h = result('landing_height')[key[8:]]['hinge']; return f' That starts at a height of about {5*round(h/5)} cm.' if h else ''
WORDS = dict(shoulder='the shoulder', cover='the lid', steel='the steel', arm='the arm', socket_in='the inner half of the hinge', socket_out='the outer half of the hinge', pad='the soft pads', shell='the shell', face='the outer plate', baffle='the baffle', usb='the charger holder', cradle='the battery holder', clamp='the ring of the speaker', slide_ring='the soft ring')
def part(name): return next((v for k, v in WORDS.items() if name.startswith(k)), None)
def uses(key, n=2, falls=False):
    "the parts that work hardest, as words"
    best = {}
    for name, q in result(key)['parts'].items():
        w = part(name); u = q.get('away', q['use']) if falls else q['use']
        if w: best[w] = max(best.get(w, 0), u)                                    # stand-ins for bought parts are not judged
    top = sorted(best.items(), key=lambda q: -q[1])[:n]; t = [f'{w} uses {100*u:.0f} %' for w, u in top]; t = ' and '.join([t[0]+' of its strength']+[q.replace(' uses', '') for q in t[1:]]); return t[0].upper()+t[1:]+'.'
def force(key): return float(result(key)['text'].split('about ')[1].split(' N')[0])

# key, title, on the front page?, what was pushed and how hard, result, what was changed after it, command
TESTS = [
 ('Every day', [
  ('band_worn', 'Worn on an average head', True, 'The band opens as far as an average head needs.', lambda k: f'Each cup presses with {force(k):.1f} N, as if {round(force(k)/9.81*1000, -1):.0f} g lay on your ear. '+uses(k), 'The spring was a printed rail at first. It worked harder, and plastic slowly gives in when it stays bent. Now two strips of spring steel do this work.', 'band.py stretch'),
  ('band_open', 'Put on a wide head', True, 'Both cups are pulled as far apart as it takes to get over a wide head.', lambda k: uses(k), 'The steel sits in a slot of the shoulder. The walls beside this slot were 4.6 mm wide and nearly at their limit. They are 5 mm wide now.', 'band.py large'),
  ('band_pocket', 'The steel in its slot', False, 'The end of one strip lies loose in its slot, with the small gaps it really has, and is bent as far as when you put the pair on.', lambda k: uses(k, 1), 'The mouth of the slot opens a little wider now, so the steel does not press on a sharp edge.', 'band.py pocket'),
  ('band_lock', 'Pulling at the steel', False, 'Two ears on the lid keep the strips from sliding out. Each strip is pulled with 30 N, about the weight of 3 kg, once outwards and once inwards.', lambda k: f'Pulled outwards, the ears use {use(k)} % of their strength. They reach their limit at about {30/result(k)["peak"]:.0f} N. Pushed inwards, the strip rests on the bottom of its slot, which hardly notices.', 'A strip that is too short would push on the ears in both directions. The guide now says how long it has to be.', 'band.py lock'),
  ('hinge_clamp', 'Hinge screws tightened', False, 'The two screws press the hinge halves onto the ball until the cup holds its angle, with about 16 N each.', lambda k: uses(k, 1), '', 'arm.py clamp'),
  ('cup_button', 'Buttons pressed hard', True, 'A thumb pushes a button with 30 N and the power switch with 40 N.', lambda k: uses(k, 1), '', 'cup.py button'),
  ('cup_usb', 'Rough hands on the charging plug', True, 'The plug is pushed in with 40 N, and bent sideways and up with 20 N.', lambda k: uses(k), '', 'cup.py usb'),
  ('cup_cushion', 'Cushion pulled off', False, 'The 14 magnets are pulled with 60 N together. That is more than they can hold.', lambda k: uses(k, 1), 'The magnets now sit on the side of the cushion. Nothing lies between them and the cushion, so they hold better. A drop of glue keeps them in their holes.', 'cup.py cushion'),
  ('cup_screw', 'A screw done up tight', False, 'One screw presses the baffle onto its post with 300 N.', lambda k: uses(k, 1), '', 'cup.py screw')]),
 ('Rough use', [
  ('band_twist', 'Band twisted', True, 'One cup is held, the other one is pushed to the front.', lambda k: result(k)['text'].split('to the front. ')[-1], '', 'band.py twist'),
  ('arm_out', 'Cup pushed sideways', True, 'The arm is pulled all the way out, and the cup is pushed with 25 N, about the weight of 2.5 kg, outwards and inwards.', lambda k: uses(k, 1)+' '+limit(k), 'The arms were 8 mm thick at first and are 9.3 mm thick now.', 'arm.py sideways'),
  ('arm_front', 'Cup pushed to the front', False, 'The same push of 25 N, but to the front and to the back.', lambda k: uses(k, 1)+' '+limit(k), '', 'arm.py sideways'),
  ('arm_pull', 'Cup pulled down', True, 'The arm is all the way out, and the cup is pulled down with 80 N, about the weight of 8 kg. Only the small stop screw holds it.', lambda k: uses(k, 1)+f' It reaches its limit at about {80/result(k)["peak"]:.0f} N.', '', 'arm.py pull'),
  ('hinge_stop', 'Cup tilted too far', True, 'The cup is pushed past the end of its swing, with 1 kg at its lower edge, to both sides.', lambda k: uses(k)+' That is as much as the hinge can take, so do not force a cup any further.', 'This is the weakest spot of the whole design, and it used to be weaker. The outer half got a nose that catches the arm, two metal spacers hold this half to the shell, and the ball got smaller so that the hollow around it could get thicker.', 'arm.py stop'),
  ('cup_thumb', 'A thumb on the outer plate', False, 'A thumb presses on the middle of the plate with 50 N.', lambda k: uses(k, 1), '', 'cup.py thumb'),
  ('cup_bag', 'Something heavy in the bag', True, 'A cup lies on its cushion, and 30 kg lie on its outer plate.', lambda k: uses(k), 'The first plate would have cracked. It is thicker now.', 'cup.py bag')]),
 ('Falls from 1.2 m', [
  ('landing_top', 'The pair lands on its headband', True, 'The whole pair falls onto a hard floor with the headband first. Both cups swing on and pull the band open.', lambda k: result(k)['text']+height(k), 'The first arms, 8 mm thick, would have snapped. They are 9.3 mm thick now.', 'landing.py top'),
  ('landing_tilt', 'The pair lands on its headband at a slant', True, 'The same fall, but turned a little, so one side has to stop both cups.', lambda k: result(k)['text']+height(k), '', 'landing.py tilt'),
  ('landing_side', 'The pair lands flat on one cup', True, 'The pair falls on its side. The upper cup keeps falling and lands on the lower one.', lambda k: result(k)['text']+height(k), 'We tried hinge halves that are printed on their side, so that their layers run the other way. They gave way at the same angle, so they stay flat.', 'landing.py side'),
  ('landing_upright', 'The pair lands on both cups', False, 'The pair falls the way you would put it down.', lambda k: uses(k)+' '+result(k)['text']+f' But both cups hit the floor with their lower edges, and this test does not look at their shells. [The test with a single cup](#one-cup-lands-on-its-buttons) does: a shell can crack there from a height of about {5*round(24/result("drop_bottom")["peak"]**2)} cm.', '', 'landing.py upright'),
  ('drop_face', 'One cup lands on its outer plate', True, 'The left cup, the heavier one, falls on a wooden floor with its battery, speaker and buttons inside.', lambda k: uses(k, falls=True)+height(k), 'The outer plate stands out by 0.4 mm, so it meets the floor and not the thin rim around it.', 'drop.py face'),
  ('drop_front', 'One cup lands on its front', False, 'The same cup, falling on its front edge.', lambda k: uses(k, falls=True)+height(k), '', 'drop.py front'),
  ('drop_top', 'One cup lands on its upper corner', False, 'The same cup, falling on the corner beside the hinge.', lambda k: uses(k, falls=True)+height(k), 'The hinge used to sit on two free posts that would have broken off. It sits on a solid block now.', 'drop.py top'),
  ('drop_bottom', 'One cup lands on its buttons', True, 'The same cup, falling on its lower edge with the switch and the button.', lambda k: uses(k, falls=True)+height(k), 'The arm pulls at the corner behind the hinge in this fall. This corner was sharp and would have cracked. It has a slope now.', 'drop.py bottom')])]
INTRO = {'Falls from 1.2 m': 'In the films of the whole pair, the fall is about 80 times slower than for real. The cups are see-through, so that you can watch the hinges.\n\n'}
def limit(k): return result(k)['text'].split('; ')[-1].replace('it would take', 'It would take') if '; ' in result(k)['text'] else ''
FILMS = [('Putting them on', 'band_open', 'Both cups are pulled apart until the band fits over a wide head.'), ('Twisting', 'band_twist', 'One cup is held, the other one is pushed to the front.'), ('Pushing a cup', 'arm_out', 'The arm is all the way out, and the cup is pushed sideways.'),
         ('A heavy bag', 'cup_bag', '30 kg lie on one cup.'), ('Falling on the band', 'landing_tilt', 'The whole pair falls on its headband at a slant.'), ('Falling on a cup', 'drop_face', 'One cup falls on its outer plate.')]
FAILED = [('The first arms, 8 mm thick', 'A fall on the headband snapped them', 'Thicker arms, 9.3 mm where they slide'), ('A thin outer plate', 'It cracked under 30 kg', 'A thicker plate'), ('Hinge screws in two free posts', 'They broke off when a cup fell on its lower edge', 'A solid block under the hinge'),
          ('A sharp corner behind the hinge', 'It cracked when a cup fell on its buttons', 'A slope in this corner'), ('Springs printed from plastic', 'They worked well at first, but bent plastic slowly gives in', 'Two strips of spring steel'),
          ('The arm stops at the thin edge of the shell', 'The edge used all of its strength', 'A nose on the outer half of the hinge catches the arm first'), ('A hinge half held by the screws alone', 'It tipped when the arm pushed on its nose', 'Two metal spacers hold it to the shell'),
          ('Hinge halves printed on their side', 'In a fall they gave way at the same angle', 'Printed flat, as before'), ('Mesh edges of 4.6 mm', 'The wall beside the steel used 99 % when the band was knocked open', 'Edges of 5 mm and a wider mouth')]
def pictures(): return [t[0] for _, T in TESTS for t in T]
def table(short=False):
    "all tests as one table, or only those for the front page"
    return '| Test | Strength used |\n|---|---|\n'+'\n'.join(f'| **{g}** | |\n'+'\n'.join(f'| {t[1]}{", band only" if t[0] == "landing_upright" else ""} | {share(t[0])} |' for t in T if t[2] or not short) for g, T in TESTS)+'\n'
def verdict():
    day, rough = (max(use(t[0]) for t in T if t[0] != 'hinge_stop') for _, T in TESTS[:2]); hinge = use('hinge_stop'); H = result('landing_height'); one = max(use(t[0]) for t in TESTS[2][1] if t[0].startswith('drop'))
    assert max(day, rough) < 95 and 95 <= hinge <= 105 and H['top']['hinge'] and H['side']['hinge'] and not H['upright']['hinge'] and one > 100, 'the results changed: write these sentences again'
    return f'The line marks the limit. In daily use everything stays below it. In rough use the hinge is the weak spot: 1 kg at the lower edge of a cup, pushed past the end of its swing, takes it right to the limit. A fall from 1.2 m onto a hard floor is another matter. When the whole pair lands on its headband or flat on one cup, a hinge half is likely to crack, so print spare ones. A single cup can crack too, most easily when it lands on its buttons or on the corner beside the hinge.'
def entry(t):
    key, title, _, load, res, changed, run = t; film = (ROOT/f'docs/video/test_{key}.mp4').exists(); im = f'![{title}](docs/img/test_{key}.webp)'
    return f'### {title}\n\n'+(f'[{im}](docs/video/test_{key}.mp4)' if film else im)+f'\n\n**Load.** {load}\n\n**Result.** {res(key)}\n\n'+(f'**Changed after it.** {changed}\n\n' if changed else '')+f'`python fea/{run}`\n'
def page():
    return f'''# Strength tests

Before the first pair goes together, a computer did the stretching, twisting and dropping. It took the real shape of every printed part, its plastic, and the direction of its layers, because a print is much weaker across its layers than along them. The method is called finite element analysis, or FEA.

**How to read the numbers.** Every test looks for the spot that works hardest and says how much of its strength it uses there. Up to 100 % the part springs back. Above that it may stay bent or crack at this spot. In the pictures, dark red marks these places. The bending is drawn larger than it is where you would not see it otherwise. The soft mesh carries almost nothing, so it is left out of the calculation and drawn as a thin veil.

Where a test led to a change, its entry says so.

{table()}
'''+''.join(f'\n## {g}\n\n'+INTRO.get(g, '')+'\n'.join(entry(t) for t in T) for g, T in TESTS)+f'''
## What a fall really does

{{falls}}

## What failed on the way

These designs did not survive their test. They are the reason why the parts look the way they do now.

| First design | What happened | What came after it |
|---|---|---|
'''+'\n'.join(f'| {a} | {b} | {c} |' for a, b, c in FAILED)+'''

## What the computer cannot know

'''+exact()+'''
- How good your print is. Wet filament or a cold nozzle can halve the strength between the layers. Dry PET-CF for 8 hours before you print.
- What happens after years of use. Do not leave the pair in a hot car, and never pull the cushions further apart than 19 cm.
- The exact strength between the layers when they slide on each other. Nobody publishes it, so the tests use an estimate on the low side.
- Anything harder than one fall. Look the pair over after a bad one: arms, hinges, and the shell around the arm.

## Run the tests yourself

The scripts and their results are in [fea](fea). [How to set it up](fea/README.md).
'''
FALLS = '''**The hinges give way first.** The cups are heavy, and each one hangs on a ball. When the band stops on the floor, the cups swing on and hit the end of their hinges. A hinge half can crack from a height of about {top} cm when the pair lands on its headband, {side} cm when it lands flat on one cup, and {tilt} cm when it lands at a slant. When it lands upright, the headband and the hinges hold. Then the cups hit the floor with their lower edges, and that is one of the two weakest spots of a cup.

The arms hold in all four falls. A hinge half is a small print behind the cushion and quick to change, so make two spare ones of each kind while the printer is set up. A stronger hinge is the next thing to work on.

**The steel may stay bent.** It takes most of the hit when the band lands first. Take the strips out and roll them again.

**A single cup** goes past its limit too when it falls 1.2 m. It is weakest when it lands on its buttons or on the upper corner beside the hinge. There the shell can crack from a height of about {low} cm. On its front a cup takes about {front} cm, and there the baffle gives way first, beside the holes for the magnets. On the outer plate it takes about {face} cm. A cracked shell is no lost cup. Print a new one and move everything over with a hex key and a soldering iron.

The model glues parts together where they touch. In reality they can slide a little, so the numbers leave out the places right beside such a joint.'''
def falls(): H = result('landing_height'); return FALLS.format(**{k: 5*round(H[k]['hinge']/5) for k in ('top', 'side', 'tilt')}, **{k: 5*round(24/result('drop_'+k)['peak']**2) for k in ('front', 'face')}, low=5*round(24/max(result('drop_'+k)['peak'] for k in ('top', 'bottom'))**2))
if __name__ == '__main__': (ROOT/'STRENGTH.md').write_text(page().replace('{falls}', falls()), encoding='utf8', newline='\n'); print('STRENGTH.md', len(pictures()), 'tests', verdict())
