"""Makes the website in docs/ from site/index.html, the steps in site/steps.py and the guides BOM.md, WIRING.md, STRENGTH.md, TOLERANCES.md and TESTS.md.   python site/build.py [--pictures]
BUILD.md is made from site/steps.py too. The look is docs/css/site.css, the rules for it are in site/check.py."""
import html, json, pathlib, re, sys, time
from markdown_it import MarkdownIt
from PIL import Image, ImageDraw, ImageFont
ROOT = pathlib.Path(__file__).resolve().parent.parent; HERE, DOCS = ROOT/'site', ROOT/'docs'; sys.path[:0] = [str(ROOT/q) for q in ('site', 'fea', 'render', 'cad')]
import steps, page as strength
REPO = 'https://github.com/hronkrobotics/DIY_Headphones'; SITE = 'https://rook.hronk.ca/'
PAGES = {'build.html': ('BUILD.md', 'Build guide', 'How to print and build the headphones, step by step.'), 'parts.html': ('BOM.md', 'Parts', 'Every part of the headphones, with its price and what to look for.'),
         'wiring.html': ('WIRING.md', 'Wiring', 'How the battery, boards, buttons and speakers are connected, and how to test them safely.'), 'strength.html': ('STRENGTH.md', 'Strength tests', 'How the computer stretched, twisted and dropped the headphones, what broke, and what was changed after that.'),
         'fits.html': ('TOLERANCES.md', 'Drawings', 'How exact the printed parts have to be, how to measure them, and the drawings.'), 'sound.html': ('TESTS.md', 'Sound', 'How to measure and tune the sound of the headphones.')}
REPORT = json.loads((ROOT/'cad/out/report.json').read_text()); MARKS = json.loads((ROOT/'render/marks.json').read_text())
PLASTIC = int(round(sum(REPORT['plastic'].values())+REPORT['tool'], -1))         # g, with the bending tool
INK, TEXT, LOAD = '#363636', '#4a4a4a', '#cf4a14'
MD = MarkdownIt('commonmark').enable('table'); esc = lambda s: html.escape(s, quote=True)
def slug(t): return re.sub(r'[^\w\- ]', '', re.sub('<[^>]+>', '', html.unescape(t)).strip().lower()).replace(' ', '-')      # the same names GitHub gives to headings

# ---- pieces of a page
# the name as it stands on the outer plates: a band over the two O's makes them a pair of headphones. The same lines as in cad/shapes.py
FAVICON = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="7.6 -1.9 19 19"><g fill="none" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path stroke="#363636" d="M12.2 3.1A4.9 3.1 0 0 1 22 3.1"/><g stroke="#cf4a14"><rect x="9" y="4.85" width="6.4" height="10" rx="3.2"/><rect x="18.8" y="4.85" width="6.4" height="10" rx="3.2"/></g></g></svg>'
ICONS = {'paper': '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 1.5h6.5L13 5v9.5H3zM9.5 1.5V5H13M5.5 8h5M5.5 11h5"/></svg>', 'guide': '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 3.5C6.5 2.4 4 2 1.5 2.3v10.4C4 12.4 6.5 12.9 8 14c1.5-1.1 4-1.6 6.5-1.3V2.3C12 2 9.5 2.4 8 3.5zM8 3.5V14"/></svg>',
         'parts': '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M5.5 3.5H14M5.5 8H14M5.5 12.5H14M2 3.5h.5M2 8h.5M2 12.5h.5"/></svg>', 'code': '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M5 4 1.5 8 5 12M11 4l3.5 4L11 12M9.3 2.5 6.7 13.5"/></svg>'}
FORWARD = f'<script>if (location.hostname === "hronkrobotics.github.io") location.replace("{SITE}" + location.pathname.split("/").slice(2).join("/") + location.hash)</script>'      # the site moved: old links lead to the new address
def head(title, about, file=''):
    title, about, url = esc(title), esc(about), SITE+file.removesuffix('.html'); return f'''<meta charset="utf-8" />
    {FORWARD}
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{title}</title>
    <meta name="description" content="{about}" />
    <meta property="og:title" content="{title}" />
    <meta property="og:description" content="{about}" />
    <meta property="og:type" content="website" />
    <meta property="og:url" content="{url}" />
    <meta property="og:image" content="{SITE}img/og.jpg" />
    <meta name="twitter:card" content="summary_large_image" />
    <link rel="canonical" href="{url}" />
    <link rel="icon" href="img/favicon.svg" type="image/svg+xml" />
    <link rel="preload" href="fonts/noto-sans.woff2" as="font" type="font/woff2" crossorigin />
    <link rel="stylesheet" href="css/site.css" />
    <noscript><link rel="stylesheet" href="css/plain.css" /></noscript>'''
def nav(file=''):
    "the row of links below the title of every page but the first"
    return '<nav class="by links" aria-label="Site"><a href="./">ROOK</a>'+''.join(f'<span aria-current="page">{t}</span>' if f == file else f'<a href="{f}">{t}</a>' for f, (_, t, _) in PAGES.items())+'</nav>'
FOOTER = f'<footer><div class="column"><p>ROOK is open source under the MIT license. Print it, change it, share it. <a href="{REPO}">Code and files</a></p></div></footer>'
def shape(f): w, h = Image.open(DOCS/f).size; return f'width="{w}" height="{h}"'
def picture(name, alt): f = name if '.' in name else f'img/{name}.webp'; return f'<img src="{f}" {"" if f.endswith("svg") else shape(f)+" "}alt="{esc(alt)}" loading="lazy" />'
def film(name, label):
    "a film that plays without sound while it is on the screen. Its first picture has the same name"
    p = f'img/{name if name.startswith("test_") else "film_"+name}.webp'; assert (DOCS/f'video/{name}.mp4').exists(), f'no film: {name}'; return f'<video controls muted loop playsinline preload="none" poster="{p}" {shape(p)} aria-label="{esc(label)}"><source src="video/{name}.mp4" type="video/mp4" /></video>'
def tabs(name, items):
    "a row of names, and below it the picture or film of the chosen one"
    b = ''.join(f'<button type="button" role="tab" id="{name}-{i}" aria-controls="{name}-{i}-panel" aria-selected="{"false" if i else "true"}" tabindex="{-1 if i else 0}">{t}</button>' for i, (t, _) in enumerate(items))
    return f'<div class="tabs"><div class="tab-list" role="tablist">{b}</div>'+''.join(f'<div class="panel" role="tabpanel" id="{name}-{i}-panel" aria-labelledby="{name}-{i}"{" hidden" if i else ""}>{q}</div>' for i, (_, q) in enumerate(items))+'</div>'

# ---- the front page
CLIPS = {'turn': 'The whole pair turns once', 'wear': 'The band opens and goes over a head', 'hinge': 'A cup tilts around its ball', 'cushion': 'The cushion clicks on', 'size': 'The arms slide out and in', 'bend': 'The steel runs through the bending tool', 'apart': 'A cup comes apart', 'test_band_open': 'The computer pulls the band open'}
def strip(): return '<div class="strip-box"><div class="strip" tabindex="0" role="group" aria-label="Short films of the headphones">'+''.join(f'<video muted loop playsinline preload="none" poster="img/clip_{k}.webp" width="600" height="400" aria-label="{t}"><source src="video/clip_{k}.mp4" type="video/mp4" /></video>' for k, t in CLIPS.items())+'</div><button class="strip-stop" type="button" hidden>Pause</button></div>'
def colours():
    from pictures import COLORS
    return '<div class="colours">'+''.join(f'<figure>{picture("hero_"+k, f"The headphones printed in {k}")}<figcaption>{k.capitalize()}</figcaption></figure>' for k in COLORS)+'</div>'
def look(name='graphite'):
    "colours of the 3D model"
    from pictures import COLORS
    s, f, r, d, a, b = COLORS[name]; return esc(json.dumps(dict(shell=s, face=f, ring=r, dark=d, knit=[a, b]), separators=(',', ':')))
def inside():
    wide = lambda *a: f'<div class="scroll">{picture(*a)}</div>'
    return tabs('inside', [('The right cup, cut in half', wide('cutaway_labels', 'The right cup cut in half. From the outside in: outer plate, Bluetooth board, air, speaker, baffle, cushion. The ball hinge sits at the top, a button at the bottom')+'<p>The boards sit flat against the outside, so most of the cup is air. That air gives the speaker its bass.</p>'),
        ('Cables', wide('cables', NAMES['xray'][0])+'<p>Seven small plugs join everything. The <a href="wiring.html">wiring page</a> shows every wire.</p>'),
        ('Buttons and lights', f'<div class="pair">{picture("buttons_right", NAMES["controls_R"][0])}{picture("buttons_left", NAMES["controls_L"][0])}</div><p>Press the small button on the left cup, and four bars show how full the battery is.</p>'), ('Colours', colours())])
def films(): return tabs('tests', [(t, film('test_'+k, d)+f'<p>{d}</p>') for t, k, d in strength.FILMS])
def costs():
    "adds up the tables of BOM.md, so that the front page and the list always agree"
    text = (ROOT/'BOM.md').read_text(encoding='utf8'); rows = re.findall(r'^\| (.+?) \| (.+?) \| C\$(\d+) \|', text, re.M)
    G = {'Speakers': ('Speakers',), 'Boards, charger, buttons, wire and plugs': ('Bluetooth', 'Amplifier', 'USB-C', 'Power', 'Push', 'AUX', 'Battery gauge', 'Resistors', 'Silicone wire', 'Plugs', 'Braided', 'Heat-shrink'), 'Cushions': ('Ear cushions',), 'Battery': ('Battery, 1',), 'Spring steel, with bearings and bolts to bend it': ('Spring steel', 'Ball bearings'), 'Magnets, screws and foam': ('Magnets', 'M3', 'Foam'), 'Plastic': ('Filament',)}
    tot, out, used = sum(int(r[2]) for r in rows), '', 0
    for t, ks in G.items(): v = sum(int(r[2]) for r in rows if r[0].replace('**', '').startswith(ks)); used += v; out += f'<tr><th scope="row">{t}</th><td>C${v}</td></tr>'
    price = f'C${round(tot, -1)}'; assert used == tot, (used, tot, [r[0] for r in rows]); assert text.count(price) >= 2, f'BOM.md must say {price}'
    q, ten = REPORT['plastic'], lambda v: int(round(v, -1))
    for t in (f'about {PLASTIC} g', f'{ten(q["asa"])} g of ASA', f'{ten(q["petcf"])} g of PET-CF', f'{round(q["tpu"])} g of soft TPU', f'{ten(REPORT["tool"])} g of PETG'): assert t in text, f'BOM.md must say: {t}'
    return out, price

# ---- the guides
def link(u):
    if re.match(r'https?:|#|mailto:', u): return u
    f, _, h = u.partition('#'); page = next((p for p, v in PAGES.items() if v[0] == f), None)
    if page: return page+('#'+h if h else '')
    if f == 'README.md': return REPO+('#'+h if h else '')
    if f.startswith('docs/'): return f[5:]
    assert (ROOT/f).exists(), f'dead link: {u}'; return f'{REPO}/{"tree" if (ROOT/f).is_dir() else "blob"}/main/{f}'
def links(b): return re.sub(r'<a href="([^"]+)"', lambda m: f'<a href="{link(html.unescape(m[1]))}"', b)
def bars(b):
    "a table whose second column is a share of the strength gets a bar in every line. The limit is in the middle, so a bar ends at 200 %"
    def one(m):
        if 'Strength used' not in m[0]: return m[0]
        t = m[0].replace('<table>', '<table class="bars">').replace('<th>Strength used</th>', '<th>Strength used</th>\n<th class="bar">limit</th>'); t = re.sub(r'<td><strong>(.*?)</strong></td>\n<td></td>', r'<th scope="rowgroup" colspan="3"><strong>\1</strong></th>', t)
        return re.sub(r'<td>([^\n]*?)</td>\n<td>(?:(\d+) %|past the limit)</td>', lambda q: f'<th scope="row">{q[1]}</th>\n<td>{q[2]+" %" if q[2] else "past the limit"}</td>\n<td class="bar" style="--share:{min(int(q[2] or 200), 200)}%"><span></span></td>', t)
    return re.sub(r'<table>.*?</table>', one, b, flags=re.S)
def article(text):
    "Markdown as HTML: links lead to the pages of the site, films play, wide tables can be moved sideways. A test has its words on the left and its film on the right"
    def media(m):
        f, src, alt, words = m[1], m[2].removeprefix('docs/'), html.unescape(m[3]), m[4]
        if f and f.endswith('.mp4'): a = film(pathlib.Path(f).stem, alt)
        else: a = f'<a href="{src}" title="Open in full size">{picture(src, alt)}</a>'
        return f'<figure>{a}'+(f'<figcaption>{words}</figcaption>' if words else '')+'</figure>'
    b = re.sub(r' style="text-align:\w+"', '', links(MD.render(text))); b = re.sub(r'<p>(?:<a href="([^"]+)">)?<img src="([^"]+)" alt="([^"]*)" />(?:</a>)?(?:\n<em>(.*?)</em>)?</p>', media, b)
    b = re.sub(r'<h([23])>(.*?)</h\1>', lambda m: f'<h{m[1]} id="{slug(m[2])}">{m[2]}</h{m[1]}>', b); b = bars(b).replace('<table', '<div class="scroll"><table').replace('</table>', '</table></div>')
    return ''.join(re.sub(r'^(<h3.*?</h3>)\n(<figure>.*?</figure>)\n(.*)$', r'<section>\1<div class="beside"><div class="words">\3</div>\2</div></section>', q, flags=re.S) for q in re.split(r'(?=<h[23] )', b))
def contents(b): return '<ul>'+''.join(f'<li><a href="#{i}">{t}</a></li>' for i, t in re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', b))+'</ul>'
def numbered():
    "every step with its number, its part and the name of its heading"
    n = 0
    for k, (part, about, S) in enumerate(steps.PARTS, 1):
        for q in S: n += 1; yield dict(q, n=n, k=k, part=part, h=f'{n}. {q["title"]}', slug=slug(f'{n}. {q["title"]}'))
def alt(q): return f'Step {q["n"]}: {q["title"]}'
def shown(q):
    "picture or film of a step as Markdown"
    p = q['pic']; f = f'docs/img/{p if "." in p else p+".webp"}' if not p.startswith('film_') else ''; return f'![{alt(q)}]({f})' if f else f'[![{alt(q)}](docs/img/{p}.webp)](docs/video/{p[5:]}.mp4)'
def ranges(A):
    for k, (part, about, S) in enumerate(steps.PARTS, 1): a = [q for q in A if q['k'] == k]; yield k, part, about, a, slug(f'Part {k}: {part}'), f'steps {a[0]["n"]} to {a[-1]["n"]}'
def steps_md():
    "BUILD.md, the guide for people who read on GitHub"
    A = list(numbered()); o = [f'# Build\n\n{steps.INTRO}\n\n**On the [website]({SITE}build) you can tick off every step.**\n']+[f'{k}. [{part}](#{i}), {r}' for k, part, _, _, i, r in ranges(A)]
    for k, part, about, a, i, _ in ranges(A):
        o.append(f'\n## Part {k}: {part}\n\n{about}')
        for q in a:
            o.append(f'\n### {q["h"]}\n'); o += [f'*{q["times"].capitalize()}*\n']*bool(q['times'])+([shown(q)+'\n'] if q['pic'] else [])+[f'**You need:** {", ".join(q["need"])}\n']*bool(q['need'])
            o += [f'{i}. {d}' for i, d in enumerate(q['do'], 1)] if q['id'] != 'tools' else [f'- {d}' for d in q['do']]
            o += ['\n'+q['table']]*bool(q['table'])+[f'\n**Check:** {q["check"]}']*bool(q['check'])+[f'\n> {q["note"]}']*bool(q['note'])
    return '\n'.join(o)+'\n'
def steps_html():
    "the same guide, one step after the other: words on the left, picture on the right"
    line = lambda s: links(MD.renderInline(s)); A = list(numbered())
    o = [f'<p>{line(steps.INTRO)}</p><ol>'+''.join(f'<li><a href="#{i}">{part}</a>, {r}</li>' for k, part, _, _, i, r in ranges(A))+'</ol><div class="progress" hidden><p><strong></strong> <a href="#main"></a> <button type="button">Start again</button></p></div>']
    for k, part, about, a, i, _ in ranges(A):
        o.append(f'<h2 id="{i}">Part {k}: {part}</h2><p>{line(about)}</p>')
        for q in a:
            tag = 'ul' if q['id'] == 'tools' else 'ol'; words = f'<p><strong>You need</strong> {line(", ".join(q["need"]))}</p>' if q['need'] else ''; words += f'<{tag}>'+''.join(f'<li>{line(x)}</li>' for x in q['do'])+f'</{tag}>'
            words += (f'<p><strong>Check</strong> {line(q["check"])}</p>' if q['check'] else '')+(f'<p>{line(q["note"])}</p>' if q['note'] else ''); side = article(shown(q)) if q['pic'] else ''; table = article(q['table']) if q['table'] else ''
            o.append(f'<section class="step" id="{q["slug"]}" data-step="{q["id"]}"><header><h3><span>{q["h"]}</span>{" ("+q["times"]+")" if q["times"] else ""}</h3><label class="tick" hidden><input type="checkbox" /> Done</label></header><div class="{"beside" if side else "alone"}"><div class="words">{words}</div>{side}</div>{table}</section>')
    return ''.join(o)
def guide(file):
    md, name, about = PAGES[file]; t = fill((HERE/'page.html').read_text(encoding='utf8').replace('TITLE', name).replace('ABOUT', about).replace('FILE', file).replace('SCRIPT', 'build' if file == 'build.html' else 'page'))
    if file == 'build.html': return t.replace('HEADING', 'Build your own ROOK').replace('CONTENT', steps_html())
    first, rest = (ROOT/md).read_text(encoding='utf8').split('\n', 1); b = article(rest); n = b.count('<h2 '); intro, sep, tail = b.partition('<h2 '); return t.replace('HEADING', first.removeprefix('# ')).replace('CONTENT', intro+(contents(b) if n > 4 else '')+sep+tail)
def fill(t):
    cost, price = costs(); word = lambda s: lambda: s
    F = dict(head=head, nav=nav, footer=word(FOOTER), icon=lambda k: ICONS[k], repo=word(REPO), picture=picture, film=film, strip=strip, inside=inside, films=films, look=look, still=lambda: picture('apart', 'The right cup taken apart: outer plate, Bluetooth board, shell, speaker, baffle and cushion in a row').replace('<img', '<img class="still"'),
             steps=word(str(sum(len(q[2]) for q in steps.PARTS))), costs=word(cost), price=word(price), weight=word(str(round(REPORT['total'], -1))), plastic=word(str(PLASTIC)), largest=word('84 \u00d7 104 \u00d7 37 mm'), bars=lambda: bars(MD.render(strength.table(True))), verdict=strength.verdict)
    def sub(m): k, *a = m[1].split('|'); return F[k](*a)
    return re.sub(r'\{\{([^{}]+)\}\}', sub, t)
UNIT = re.compile(r'(?<=\d) (?=(?:%|°C|mm|cm|m|N|kg|g|V|A|mA|mAh|W|Hz|kHz|dB|MPa|Ω|kΩ|µF|AWG|hours|minutes|steps|times)(?![\w/]))')
def tight(page):
    "a number and its unit stay on one line. Commands and scripts are left alone"
    out, still = [], 0
    for q in re.split(r'(<[^>]+>)', page):
        if m := re.match(r'<(/?)(code|pre|script|style|title)\b', q): still += -1 if m[1] else 1
        out.append(q if still or q.startswith('<') else UNIT.sub('\u00a0', q))
    return ''.join(out)
def missing():
    "the page for an address that does not exist"
    return fill('''<!doctype html>
<html lang="en">
  <head>
    <base href="/" />
    {{head|Page not found: ROOK headphones|This page does not exist.}}
  </head>
  <body>
    <header class="title column">
      <h1>This page does not exist</h1>
      {{nav}}
    </header>
    {{footer}}
  </body>
</html>
''')

# ---- pictures with names on them
# place on the picture (from render/marks.json, or written here), text, small text, side, height of the text in percent
NAMES = {
 'xray': ('The headphones with see-through plastic, from the back: a thin cable runs from the left cup up through the arm, across the headband and down into the right cup', [
   ('band', 'Four thin wires', '5 volts, ground and the sound for the left ear', 'l', 9), ('loopL', 'Loop', 'gives length when you pull the band', 'l', 48), ('battery', 'Battery', 'right beside its charger', 'l', 66), ('switch', 'Charger and switch', '', 'l', 88),
   ('loopR', 'The same loop', '', 'r', 48), ('bluetooth', 'Bluetooth board', '', 'r', 62), ('amp', 'Amplifier', 'behind the speaker', 'r', 76), ('buttons', 'Buttons', '', 'r', 90)]),
 'wires_R': ('The right cup from the inside, with every cable: the cable of the headband with its loop, the amplifier board, the Bluetooth board, three buttons and the AUX socket', [
   ('xha', 'Plug F', 'sound to the amplifier', 'l', 12), ('xhb', 'Plug G', 'sound from the AUX socket', 'l', 26), ('amp', 'Amplifier board', 'slides into two rails', 'l', 40), ('pluge', 'Plug E', 'right speaker', 'l', 55), ('aux', 'AUX socket', '', 'l', 70), ('plugd', 'Plug D', 'cable of the headband', 'l', 89),
   ('loop', 'Loop', 'room for the slide', 'r', 14), ('power', '5 V and ground', 'for the Bluetooth board', 'r', 36), ('keys', 'Button wires', '', 'r', 55), ('tie', 'Two cable ties', 'take every pull', 'r', 73), ('buttons', 'Joint', 'one wire of each button', 'r', 90)]),
 'wires_L': ('The left cup from the inside, with every cable: battery, charger, power switch, battery button and the cable of the headband', [
   ('loop', 'Loop', 'room for the slide', 'l', 14), ('battery', 'Battery', 'in its holder', 'l', 36), ('tie', 'Two cable ties', 'take every pull', 'l', 57), ('button', 'Battery button', '', 'l', 73), ('plugb', 'Plug B', 'cable of the headband', 'l', 89),
   ('plugc', 'Plug C', 'left speaker', 'r', 20), ('pluga', 'Plug A', 'battery', 'r', 37), ('gauge', 'Battery lights', '', 'r', 54), ('charger', 'USB-C charger', 'slides in, one screw', 'r', 71), ('switch', 'Power switch', '', 'r', 90)]),
 'board': ('The amplifier board with its wires. On the left: left speaker, power from plug D, power to the Bluetooth board, right speaker. On the right: sound right, sound ground, sound left', [
   ('l0', 'left \u2013', 'plug D, blue', 'l', 0), ('l1', 'left +', 'plug D, white', 'l', 0), ('l2', 'ground', 'plug D', 'l', 0), ('l3', '5 V', 'plug D', 'l', 0), ('l4', 'ground', 'Bluetooth', 'l', 0), ('l5', '5 V', 'Bluetooth', 'l', 0), ('l6', 'right \u2013', 'plug E', 'l', 0), ('l7', 'right +', 'plug E', 'l', 0),
   ('cap', 'Capacitor', '470 uF', 'r', 14), ('res', 'Six resistors', '', 'r', 33), ('r0', 'sound right', '', 'r', 0), ('r1', 'sound ground', '', 'r', 0), ('r2', 'sound left', '', 'r', 0)]),
 'cutaway': ('The right cup cut in half from the front, with every part inside', [('hinge', 'Ball hinge', 'lets the cup tilt', 'l', 6), ('shell', 'Shell', 'printed', 'l', 17), ('board', 'Bluetooth board', '', 'l', 36), ('face', 'Outer plate', 'the board hangs on it', 'l', 57), ('air', 'Air', 'gives the bass', 'l', 79), ('button', 'Button', '', 'l', 95),
   ((.4661, .05), 'Arm', 'slides, wires inside', 'r', 5), ('cushion', 'Cushion', '', 'r', 17), ('ring', 'Small magnets', 'hold the cushion', 'r', 30), ('driver', 'Speaker, 50 mm', '', 'r', 47), ('baffle', 'Baffle', 'printed, in any colour', 'r', 80)]),
 'controls_R': ('The right cup from below. Middle button: play and pause. Front button: next, hold for louder. Back button: previous, hold for quieter. Beside them the AUX socket', [('a', 'Back', 'previous, hold for quieter', 'l', 93), ('b', 'Middle', 'play and pause', 'r', 93), ('c', 'Front', 'next, hold for louder', 'r', 74), ('aux', 'AUX', '3.5 mm cable', 'r', 26)]),
 'controls_L': ('The left cup from below: USB-C socket, power switch with a light ring, battery button and four small battery lights', [('gauge', 'Battery lights', 'glow while you press', 'l', 30), ('usb', 'USB-C', 'to charge', 'l', 65), ('power', 'On and off', 'the ring lights up', 'l', 93), ('check', 'Battery button', 'shows how full it is', 'r', 84)])}
OUT = {'cutaway': 'cutaway_labels', 'xray': 'cables', 'wires_R': 'wiring_right', 'wires_L': 'wiring_left', 'board': 'amplifier', 'controls_R': 'buttons_right', 'controls_L': 'buttons_left'}
def font(px, bold=False): f = ImageFont.truetype(str(DOCS/'fonts/noto-sans.woff2'), round(px)); f.set_variation_by_axes([600 if bold else 400]); return f
def labels(pic):
    from shoot import RAW, keep
    im = Image.open(RAW/f'{pic}.webp').convert('RGB'); w, h = im.size; big = im.resize((w*2, h*2), Image.LANCZOS); d = ImageDraw.Draw(big); q = w/1800; B, S = font(62*q, True), font(52*q); edge = .175 if pic.startswith('controls') else .22
    def lines(t, f):
        "breaks a text so that it fits between the edge of the picture and its line"
        out = ['']
        for word in t.split(): long = f'{out[-1]} {word}'.strip(); out = out[:-1]+[long] if not out[-1] or d.textlength(long, font=f) < (edge-.015)*w*2-22*q and not out[-1].endswith(',') else out+[word]
        return '\n'.join(out)
    for mark, name, small, side, height in NAMES[pic][1]:
        x, y = mark if isinstance(mark, tuple) else MARKS[pic][mark]; x, y = x*w*2, y*h*2; l = side == 'l'
        if not height:                                                                           # the name stands right beside the end of a wire
            g = 26*q; d.text((x-g if l else x+g, y), name, font=B, fill=INK, anchor='rm' if l else 'lm'); d.text((x-g*1.8-d.textlength(name, font=B), y+3*q), small, font=S, fill=TEXT, anchor='rm') if small else None; continue
        X, Y = (edge if l else 1-edge)*w*2, height/100*h*2; words = [(lines(name, B), B, INK)]+([(lines(small, S), S, TEXT)] if small else [])
        d.line((X, Y, x, y), fill='white', width=round(12*q)); d.line((X, Y, x, y), fill=INK, width=round(4*q)); [d.ellipse((x-r*q, y-r*q, x+r*q, y+r*q), fill=c) for r, c in ((18, 'white'), (13, LOAD))]
        hh = [d.multiline_textbbox((0, 0), t, font=f, spacing=4)[3]+8*q for t, f, _ in words]; yy = min(max(Y-hh[0]*.6, 8), h*2-sum(hh)-10)
        for (t, f, c), k in zip(words, hh): d.multiline_text((X-22*q if l else X+22*q, yy), t, font=f, fill=c, anchor='ra' if l else 'la', align='right' if l else 'left', spacing=4); yy += k
    keep(big.resize((1600, round(1600*h/w)), Image.LANCZOS), DOCS/f'img/{OUT[pic]}.webp', quality=88, method=6)
def pictures():
    "pictures that are put together from others: those with names, the one on top of the README and the one for shared links. Each one gets the stamp of its source"
    from shoot import RAW, keep, stamp
    for pic in OUT: labels(pic)
    hero = Image.open(DOCS/'img/hero_graphite.webp').convert('RGBA'); r = Image.new('RGBA', (1600, 900), 'white'); q = hero.resize((round(860*1900/1500), 860), Image.LANCZOS); r.alpha_composite(q, (800-q.width//2, 22)); keep(r.convert('RGB'), DOCS/'img/readme.webp', quality=88, method=6)
    o = Image.new('RGBA', (1200, 630), 'white'); q = hero.resize((round(620*1900/1500), 620), Image.LANCZOS); o.alpha_composite(q, (460, 6)); d = ImageDraw.Draw(o); d.text((64, 170), 'ROOK', font=font(104, True), fill=INK); d.multiline_text((68, 322), 'Open-source headphones\nto print and build at home', font=font(32), fill=TEXT, spacing=10); keep(o.convert('RGB'), DOCS/'img/og.jpg', quality=90)
    for new, old in [*((v, k) for k, v in OUT.items()), ('readme', 'hero_graphite'), ('og.jpg', 'hero_graphite')]: stamp(DOCS/'img'/(new if '.' in new else new+'.webp'), f'{old}.webp')
def write(f, t):
    "Windows refuses for a moment while another program looks at the old file, so it tries again"
    for n in range(20):
        try: return f.write_text(t, encoding='utf8', newline='\n')
        except OSError: time.sleep(.5)
    raise OSError(f'cannot write {f}')
def main():
    if '--pictures' in sys.argv: pictures()
    (DOCS/'ROOK_paper.pdf').write_bytes((ROOT/'paper/ROOK_paper.pdf').read_bytes())
    write(DOCS/'img/favicon.svg', FAVICON); write(ROOT/'BUILD.md', steps_md()); (DOCS/'.nojekyll').touch(); write(DOCS/'index.html', tight(fill((HERE/'index.html').read_text(encoding='utf8'))))
    for f in PAGES: write(DOCS/f, tight(guide(f)))
    write(DOCS/'404.html', missing()); print('index.html', *PAGES, '404.html')
if __name__ == '__main__': main()
