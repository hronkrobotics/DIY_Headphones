"""Makes the website in docs/ from site/index.html, the steps in site/steps.py and the guides BOM.md, WIRING.md, TESTS.md, STRENGTH.md and TOLERANCES.md.   python site/build.py [--pictures]
BUILD.md is made from site/steps.py too."""
import html, json, pathlib, re, sys
from markdown_it import MarkdownIt
import steps
from PIL import Image, ImageDraw, ImageFont
ROOT = pathlib.Path(__file__).resolve().parent.parent; HERE, DOCS = ROOT/'site', ROOT/'docs'; REPO = 'https://github.com/hronkrobotics/DIY_Headphones'; SITE = 'https://rook.hronk.ca/'
PAGES = {'build.html': ('BUILD.md', 'Build', 'How to print and build the headphones, step by step.'), 'parts.html': ('BOM.md', 'Parts', 'Every part of the headphones, with price and what to look for.'),
         'wiring.html': ('WIRING.md', 'Wiring', 'How the battery, boards, buttons and speakers are connected, and how to test them safely.'), 'sound.html': ('TESTS.md', 'Sound', 'How to measure and tune the sound of the headphones.'),
         'strength.html': ('STRENGTH.md', 'Strength', 'What happened when the computer stretched, dropped and twisted the headphones, and what we changed after that.'), 'fits.html': ('TOLERANCES.md', 'Fits', 'How exact the printed parts have to be, how to measure them, and the drawings.')}
# the name as it stands on the outer plates: a band over the two O's makes them a pair of headphones. The same lines as in cad/shapes.py
OO = '<g fill="none" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path stroke="currentColor" d="M12.2 3.1A4.9 3.1 0 0 1 22 3.1"/><g stroke="#d9571c"><rect x="9" y="4.85" width="6.4" height="10" rx="3.2"/><rect x="18.8" y="4.85" width="6.4" height="10" rx="3.2"/></g>'
LOGO = f'<svg viewBox="-1.2 -1.2 36.8 17.3" role="img" aria-label="ROOK">{OO}<path stroke="currentColor" d="M0 14.85V4.85H3a2.6 2.6 0 0 1 0 5.2H0M3 10.05 5.6 14.85M28.6 4.85V14.85M34.2 4.85 28.6 10.65M30.6 8.65 34.4 14.85"/></g></svg>'
ICON = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="7.6 -1.9 19 19">{OO}</g></svg>'.replace('currentColor', '#64748b')
GITHUB = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg>'
# names on the pictures: place on the picture (from render/marks.json, or written here), text, small text, side, height of the text in percent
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
   ('l0', 'left −', 'plug D, blue', 'l', 0), ('l1', 'left +', 'plug D, white', 'l', 0), ('l2', 'ground', 'plug D', 'l', 0), ('l3', '5 V', 'plug D', 'l', 0), ('l4', 'ground', 'Bluetooth board', 'l', 0), ('l5', '5 V', 'Bluetooth board', 'l', 0), ('l6', 'right −', 'plug E', 'l', 0), ('l7', 'right +', 'plug E', 'l', 0),
   ('cap', 'Capacitor', '470 µF', 'r', 14), ('res', 'Six resistors', '', 'r', 33), ('r0', 'sound right', '', 'r', 0), ('r1', 'sound ground', '', 'r', 0), ('r2', 'sound left', '', 'r', 0)]),
 'cutaway': ('The right cup cut in half from the front, with every part inside', [('hinge', 'Ball hinge', 'lets the cup tilt', 'l', 6), ('shell', 'Shell', 'printed', 'l', 17), ('board', 'Bluetooth board', '', 'l', 36), ('face', 'Outer plate', 'the board hangs on it', 'l', 57), ('air', 'Air', 'gives the bass', 'l', 79), ('button', 'Button', '', 'l', 95),
   ((.4661, .05), 'Arm', 'slides, wires inside', 'r', 5), ('cushion', 'Cushion', '', 'r', 17), ('ring', 'Small magnets', 'hold the cushion', 'r', 30), ('driver', 'Speaker, 50 mm', '', 'r', 47), ('baffle', 'Baffle', 'printed, in any colour', 'r', 80)]),
 'controls_R': ('The right cup from below: three metal buttons and the AUX socket', [('b', 'Middle', 'play and pause'), ('c', 'Front', 'next, hold for louder'), ('a', 'Back', 'previous, hold for quieter'), ('aux', 'AUX', '3.5 mm cable')]),
 'controls_L': ('The left cup from below: USB-C socket, power switch with a light ring and four small battery lights', [('power', 'On and off', 'the ring lights up'), ('usb', 'USB-C', 'to charge'), ('check', 'Battery button', 'shows how full the battery is'), ('gauge', 'Four lights', 'glow while you press it')])}
BADGE = {'controls_R': (-.055, -.125), 'controls_L': (0, -.135)}                                 # the numbers stand beside the buttons, not on them
TITLES = {'controls_R': 'Right cup', 'controls_L': 'Left cup'}                                    # pictures that stand side by side: numbers on them, names below
# the plugs on the front page: place, letter as in WIRING.md, text, small text
PLUGS = {'L': [('pluga', 'A', 'Battery', 'and its charger'), ('plugb', 'B', 'Headband', 'four wires to the other cup'), ('plugc', 'C', 'Left speaker', '')],
         'R': [('plugd', 'D', 'Headband', 'four wires from the other cup'), ('pluge', 'E', 'Right speaker', ''), ('xha', 'F', 'Sound', 'from Bluetooth to the amplifier'), ('xhb', 'G', 'AUX socket', '')]}
CROP = (.17, .83)                                                                                # this part of the wide picture shows only the cup
MARKS = json.loads((ROOT/'render/marks.json').read_text()); REPORT = json.loads((ROOT/'cad/out/report.json').read_text())
esc = lambda s: html.escape(s, quote=True)
def size(f): return Image.open(DOCS/'img'/f).size
def slug(t): return re.sub(r'[^\w\- ]', '', re.sub('<[^>]+>', '', html.unescape(t)).strip().lower()).replace(' ', '-')      # the same names GitHub gives to headings
FORWARD = f'<script>if (location.hostname === "hronkrobotics.github.io") location.replace("{SITE}" + location.pathname.split("/").slice(2).join("/") + location.hash)</script>'      # the site moved: old links lead to the new address
def head(title, about, file=''):
    title, about, url = esc(title), esc(about), SITE+file.removesuffix('.html'); return f'''<meta charset="utf-8" />
    {FORWARD}
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <meta name="color-scheme" content="light dark" />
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
    <link rel="stylesheet" href="css/site.css" />'''
def header(file=''):
    now = lambda f: ' aria-current="page"' if f == file else ''
    return f'<a class="skip" href="#main">Skip to the text</a>\n    <header class="site-header"><div class="inner"><a class="brand" href="./" aria-label="ROOK, start page">{LOGO}</a><nav class="site-nav" aria-label="Site">'+''.join(f'<a href="{f}"{now(f)}>{t}</a>' for f, (_, t, _) in PAGES.items())+f'<a href="{REPO}">GitHub</a></nav></div></header>'
def side(file): return ''.join(f'<li><a href="{f}"'+(' aria-current="page"' if f == file else '')+f'>{t}</a></li>' for f, (_, t, _) in PAGES.items())
def nxt(file):
    k = list(PAGES); i = k.index(file); a = f'<a href="{k[i-1]}">\u2190 {PAGES[k[i-1]][1]}</a>' if i else '<a href="./">\u2190 Start page</a>'; b = f'<a href="{k[i+1]}">{PAGES[k[i+1]][1]} \u2192</a>' if i+1 < len(k) else f'<a href="{REPO}">Code and files \u2192</a>'; return f'<nav class="next" aria-label="Next guide">{a}{b}</nav>'
FOOTER = f'<footer class="site-footer"><div class="container inner"><p>ROOK is open source under the MIT license. Print it, change it, share it.</p><p><a href="{REPO}">Code and files</a></p></div></footer>'
def place(pic, q): return tuple(q) if isinstance(q, tuple) else tuple(MARKS[pic][q])
def named(pic):
    alt, items = NAMES[pic]; w, h = size(pic+'.webp'); lines, dots, words, legend = '', '', '', ''; few = pic in TITLES
    for i, it in enumerate(items, 1):
        x, y = place(pic, it[0]); bx, by = BADGE.get(pic, (0, 0)); lines += f'<path d="M{(x+bx)*w:.0f} {(y+by)*h:.0f}L{x*w:.0f} {y*h:.0f}"/>' if by else ''; dx, dy = x+bx, y+by; dots += f'<span class="dot" style="--x:{dx*100:.2f}%;--y:{dy*100:.2f}%" aria-hidden="true">{i}</span>'; small = f'<small>{it[2]}</small>' if it[2] else ''; legend += f'<li><div><strong>{it[1]}</strong>'+(f' {it[2]}' if it[2] and few else f' {small}')+'</div></li>'
        if not few: X = 23.5 if it[3] == 'l' else 76.5; d = f'M{X*w/100:.0f} {it[4]*h/100:.0f}L{x*w:.0f} {y*h:.0f}'; lines += f'<path class="under" d="{d}"/><path d="{d}"/>'; words += f'<span class="name {it[3]}" style="--x:{X-.8 if it[3] == "l" else X+.8:.1f}%;--y:{it[4]}%">{it[1]}{small}</span>'
    svg = f'<svg class="lines" viewBox="0 0 {w} {h}" preserveAspectRatio="none" aria-hidden="true">{lines}</svg>' if lines else ''
    return f'<figure class="named"><div class="shot"><img src="img/{pic}.webp" width="{w}" height="{h}" alt="{alt}" loading="lazy" />{svg}{dots}<div aria-hidden="true">{words}</div></div>'+(f'<h3>{TITLES[pic]}</h3>' if pic in TITLES else '')+f'<ol class="legend">{legend}</ol></figure>'
def plugs(c):
    "a cup with the letters of its plugs"
    f = f'plugs_{c}.webp'; w, h = size(f); dots, legend = '', ''
    for m, k, t, small in PLUGS[c]: x, y = place(f'wires_{c}', m); dots += f'<span class="dot" style="--x:{(x-CROP[0])/(CROP[1]-CROP[0])*100:.2f}%;--y:{y*100:.2f}%" aria-hidden="true">{k}</span>'; legend += f'<li data-k="{k}"><div><strong>{t}</strong>'+(f' {small}' if small else '')+'</div></li>'
    return f'<figure class="named"><div class="shot"><img src="img/{f}" width="{w}" height="{h}" alt="{NAMES["wires_"+c][0]}" loading="lazy" />{dots}</div><h3>{dict(L="Left cup", R="Right cup")[c]}</h3><ul class="legend letters">{legend}</ul></figure>'
def swatches():
    sys.path[:0] = [str(ROOT/'render'), str(ROOT/'cad')]; src = (ROOT/'render/pictures.py').read_text(encoding='utf8'); a = src.index('COLORS = {'); ns = {}; exec(src[a:src.index('\ndef color', a)], ns); r = ''
    for i, (k, (s, f, ring, d, k0, k1)) in enumerate(ns['COLORS'].items()): look = json.dumps(dict(shell=s, face=f, ring=ring, dark=d, rail=d, knit=[k0, k1]), separators=(',', ':')); r += f'<button type="button" data-colour="{k}" data-look="{esc(look)}" aria-pressed="{"true" if i == 0 else "false"}" aria-label="{k.capitalize()}" title="{k.capitalize()}" style="--a:{s};--b:{ring}"></button>'
    return r
def every():
    I = json.loads((DOCS/'models/parts.json').read_text())['info']; return '<div class="all-lists">'+''.join(f'<div><h3>{t}</h3><dl>'+''.join(f'<dt>{v["name"]}</dt><dd>{v["text"]}</dd>' for k, v in I.items() if v['how'] == h and not k.startswith(('cable_R', 'cable_L')))+'</dl></div>' for h, t in (('printed', '3D printed'), ('bought', 'Bought'), ('cut', 'Cut to size'), ('made', 'Soldered by you')))+'</div>'
def costs():
    "adds up the tables of BOM.md, so that the front page and the list always agree"
    rows = re.findall(r'^\| (.+?) \| (.+?) \| C\$(\d+) \|', (ROOT/'BOM.md').read_text(encoding='utf8'), re.M); G = [('Speakers', '50 mm, 32 \u03a9, one pair', ('Speakers',)), ('Electronics', 'boards, charger, buttons, wire and plugs', ('Bluetooth', 'Amplifier', 'USB-C', 'Power', 'Push', 'AUX', 'Battery gauge', 'Resistors', 'Silicone wire', 'Plugs', 'Braided', 'Heat-shrink')), ('Cushions', 'the common oval kind with magnets', ('Ear cushions',)), ('Battery', '2000 mAh, with protection', ('Battery, 1',)), ('Magnets, screws, foam and glue', '', ('Magnets', 'M3', 'Foam', 'Epoxy')), ('Plastic', 'about 225 g of filament', ('Filament',))]
    tot, out, used = sum(int(r[2]) for r in rows), '', 0
    for t, s, ks in G: v = sum(int(r[2]) for r in rows if r[0].replace('**', '').startswith(ks)); used += v; out += f'<tr><th scope="row">{t}'+(f'<small>{s}</small>' if s else '')+f'</th><td>C${v}</td></tr>'
    assert used == tot, (used, tot, [r[0] for r in rows]); return out, f'C${round(tot, -1)}'
def link(u):
    if re.match(r'https?:|#|mailto:', u): return u
    f, _, h = u.partition('#'); page = next((p for p, v in PAGES.items() if v[0] == f), None)
    if page: return page+('#'+h if h else '')
    if f == 'README.md': return REPO+('#'+h if h else '')
    if f.startswith('docs/'): return f[5:]
    assert (ROOT/f).exists(), f'dead link: {u}'; return f'{REPO}/{"tree" if (ROOT/f).is_dir() else "blob"}/main/{f}'
def numbered():
    "every step with its number, its part and the name of its heading"
    n = 0
    for k, (part, about, S) in enumerate(steps.PARTS, 1):
        for q in S: n += 1; yield dict(q, n=n, k=k, part=part, h=f'{n}. {q["title"]}', slug=slug(f'{n}. {q["title"]}'))
def alt(q): return f'Step {q["n"]}: {q["title"]}'
def file_of(pic): return pic if pic.endswith('.svg') else pic+'.webp'
def steps_md():
    "BUILD.md, the guide for people who read on GitHub"
    A = list(numbered()); o = [f'# Build\n\n{steps.INTRO}\n\n**On the [website]({SITE}build) you can tick off every step.**\n']
    for k, (part, about, S) in enumerate(steps.PARTS, 1): a = [q for q in A if q['k'] == k]; o.append(f'{k}. [{part}](#{slug(f"Part {k}: {part}")}), steps {a[0]["n"]} to {a[-1]["n"]}')
    for k, (part, about, S) in enumerate(steps.PARTS, 1):
        o.append(f'\n## Part {k}: {part}\n\n{about}')
        for q in A:
            if q['k'] != k: continue
            o.append(f'\n### {q["h"]}\n')
            if q['times']: o.append(f'*{q["times"].capitalize()}*\n')
            if q['pic']: o.append(f'![{alt(q)}](docs/img/{file_of(q["pic"])})\n')
            if q['need']: o.append(f'**You need:** {", ".join(q["need"])}\n')
            o += [f'{i}. {d}' for i, d in enumerate(q['do'], 1)] if q['id'] != 'tools' else [f'- {d}' for d in q['do']]
            if q['table']: o.append('\n'+q['table'])
            if q['check']: o.append(f'\n**Check:** {q["check"]}')
            if q['note']: o.append(f'\n> {q["note"]}')
    return '\n'.join(o)+'\n'
def steps_html():
    "the same guide as cards that can be ticked off, and the list for the side"
    M = MarkdownIt('commonmark').enable('table'); md = lambda s: re.sub(r'<a href="([^"]+)"', lambda m: f'<a href="{link(html.unescape(m[1]))}"', M.renderInline(s)); A = list(numbered()); o, toc = [f'<h1>Build ROOK</h1><p class="intro">{md(steps.INTRO)}</p><div class="progress" hidden><progress max="{len(A)}" value="0"></progress><p><strong></strong> <a href="#"></a></p><button type="button">Start again</button></div>'], ''
    for k, (part, about, S) in enumerate(steps.PARTS, 1):
        i = slug(f'Part {k}: {part}'); a = [q for q in A if q['k'] == k]; toc += f'<li><a href="#{i}">{part}<small>{a[0]["n"]} to {a[-1]["n"]}</small></a></li>'; o.append(f'<h2 id="{i}"><small>Part {k}</small>{part}</h2><p>{md(about)}</p>')
        for q in a:
            pic = ''
            if q['pic']: f = 'img/'+file_of(q['pic']); wh = '' if f.endswith('.svg') else ' width="{}" height="{}"'.format(*Image.open(DOCS/f).size); pic = f'<a class="full" href="{f}" title="Open in full size"><img src="{f}" alt="{esc(alt(q))}"{wh} loading="lazy" /></a>'
            need = '<ul class="need" aria-label="You need">'+''.join(f'<li>{md(x)}</li>' for x in q['need'])+'</ul>' if q['need'] else ''; tag = 'ul' if q['id'] == 'tools' else 'ol'; do = f'<{tag} class="do">'+''.join(f'<li>{md(x)}</li>' for x in q['do'])+f'</{tag}>'
            table = '<div class="table-wrap">'+re.sub(r'<a href="([^"]+)"', lambda m: f'<a href="{link(html.unescape(m[1]))}"', M.render(q['table']))+'</div>' if q['table'] else ''; check = f'<p class="check"><strong>Check</strong> {md(q["check"])}</p>' if q['check'] else ''; note = f'<p class="note">{md(q["note"])}</p>' if q['note'] else ''; times = f'<span class="times">{q["times"]}</span>' if q['times'] else ''
            o.append(f'<section class="step{"" if pic else " plain"}" id="{q["slug"]}" data-step="{q["id"]}"><header><span class="no" aria-hidden="true">{q["n"]}</span><h3>{q["title"]}{times}</h3><label class="tick" hidden><input type="checkbox" /> Done</label></header>{pic}<div class="what">{need}{do}{check}{note}</div>{table}</section>')
    return ''.join(o), toc
def guide(file):
    md, name, about = PAGES[file]
    if file == 'build.html':
        b, toc = steps_html(); t = (HERE/'page.html').read_text(encoding='utf8').replace('TITLE', name).replace('ABOUT', about).replace('FILE', file).replace('<body>', '<body class="wide">').replace('js/guide.js', 'js/build.js'); t = re.sub(r'\s*<nav class="docs-sidebar".*?</nav>', '', t); return fill(t).replace('CONTENT', b).replace('TOC', toc).replace('On this page', 'The parts of this guide')
    b = MarkdownIt('commonmark').enable('table').render((ROOT/md).read_text(encoding='utf8')); toc = ''
    def heading(m):
        nonlocal toc
        n, t = m[1], m[2]; i = slug(t); toc += f'<li><a href="#{i}">{t}</a></li>' if n == '2' else ''; return f'<h{n} id="{i}">{t} <a class="anchor" href="#{i}" aria-label="Link to this part">#</a></h{n}>'
    b = re.sub(r'<h([23])>(.*?)</h\1>', heading, b); b = re.sub(r'<a href="([^"]+)"', lambda m: f'<a href="{link(html.unescape(m[1]))}"', b)
    def pic(m):
        f = m[1].removeprefix('docs/'); q = DOCS/f; wh = '' if f.endswith('.svg') else ' width="{}" height="{}"'.format(*Image.open(q).size); assert q.exists(), f; return f'<a class="full" href="{f}" title="Open in full size"><img src="{f}" alt="{m[2]}"{wh} loading="lazy" /></a>'
    b = re.sub(r'<img src="([^"]+)" alt="([^"]*)" />', pic, b); b = b.replace('<table>', '<div class="table-wrap"><table>').replace('</table>', '</table></div>')
    t = (HERE/'page.html').read_text(encoding='utf8').replace('TITLE', name).replace('ABOUT', about).replace('FILE', file); t = fill(t); t = t if toc else re.sub(r'\s*<nav class="docs-toc".*?</nav>', '', t); return t.replace('CONTENT', b).replace('TOC', toc)
def chapters():
    "the parts of the build guide as cards for the front page"
    A = list(numbered()); r = ''
    for k, (part, about, S) in enumerate(steps.PARTS, 1):
        a = [q for q in A if q['k'] == k]; f = 'img/'+file_of(CHAPTER.get(k) or next(q['pic'] for q in a if q['pic'])); w, h = size(f[4:]); r += f'<li><a href="build.html#{slug(f"Part {k}: {part}")}"><img src="{f}" width="{w}" height="{h}" alt="" loading="lazy" /><div><strong>{part}</strong><span>Steps {a[0]["n"]} to {a[-1]["n"]}</span></div></a></li>'
    return r
CHAPTER = {1: 'board', 2: 'plate', 4: 'hinge', 9: 'worn'}                                         # pictures of the cards, else the first one of the part
TESTS = (('band_open', 'Stretched wide', 'pulled open for a wide head'), ('landing_tilt', 'Dropped on the headband', 'the whole headset from 1.2 m'), ('drop_face', 'Dropped on a cup', 'from 1.2 m onto a wooden floor'), ('cup_bag', 'Squeezed in a bag', 'with 30 kg on one cup'), ('band_twist', 'Twisted', 'one cup turned to the front by 45 mm'), ('hinge_stop', 'Tilted too far', 'the cup pushed past the end of its swing'))
def word(p): return f'It uses {100*p:.0f} % of its strength.' if p <= 1 else f'One spot goes past its limit, to {100*p:.0f} %. Expect a dent there.'
def tests():
    "six of the strength tests for the front page: the texts come out of fea/results"
    r = ''
    for k, t, how in TESTS:
        q = json.loads((ROOT/f'fea/results/{k}.json').read_text(encoding='utf8')); w, h = size(f'test_{k}.webp'); r += f'<li><img src="img/test_{k}.webp" width="{w}" height="{h}" alt="{esc(q["text"])}" loading="lazy" /><div><strong>{t}</strong><span>{how}. {word(q["peak"])}</span></div></li>'
    return r
def fill(t):
    cost, price = costs(); F = dict(chapters=chapters, tests=tests, steps=lambda: str(sum(len(q[2]) for q in steps.PARTS)), head=head, header=header, footer=lambda: FOOTER, side=side, next=nxt, named=named, plugs=plugs, swatches=swatches, all=every, costs=lambda: cost, price=lambda: price, repo=lambda: REPO, github=lambda: GITHUB, weight=lambda: str(round(REPORT['total'], -1)), largest=lambda: '84 \u00d7 104 \u00d7 37 mm')
    def sub(m): k, *a = m[1].split('|'); return F[k](*(a if a != [''] or k == 'header' else []))
    return re.sub(r'\{\{([^{}]+)\}\}', sub, t)
def font(px, bold=False):
    for f in (('segoeuib.ttf', 'DejaVuSans-Bold.ttf') if bold else ('segoeui.ttf', 'DejaVuSans.ttf')):
        try: return ImageFont.truetype(f, px)
        except OSError: pass
    return ImageFont.load_default(px)
def labels(pic, out):
    "the picture with its names drawn in, for GitHub and the guides"
    im = Image.open(DOCS/f'img/{pic}.webp').convert('RGB'); w, h = im.size; big = im.resize((w*2, h*2), Image.LANCZOS); d = ImageDraw.Draw(big); q = w/1800; B, S = font(round(66*q), True), font(round(54*q)); dark, grey = (15, 23, 42), (71, 85, 105)
    for it in NAMES[pic][1]:
        x, y = place(pic, it[0]); x, y = x*w*2, y*h*2; l = it[3] == 'l'
        if not it[4]:                                                                            # the name stands right beside the end of a wire
            g = 26*q; d.text((x-g if l else x+g, y), it[1], font=B, fill=dark, anchor='rm' if l else 'lm'); d.text((x-g*1.8-d.textlength(it[1], font=B), y+3*q), it[2], font=S, fill=grey, anchor='rm') if it[2] else None; continue
        X, Y = (.22 if l else .78)*w*2, it[4]/100*h*2; words = [(it[1].replace(' and ', '\nand ') if len(it[1]) > 18 else it[1], B, dark)]+([(it[2].replace(', ', ',\n'), S, grey)] if it[2] else [])
        d.line((X, Y, x, y), fill=(255, 255, 255), width=round(12*q)); d.line((X, Y, x, y), fill=dark, width=round(4*q)); [d.ellipse((x-r*q, y-r*q, x+r*q, y+r*q), fill=c) for r, c in ((18, (255, 255, 255)), (13, (184, 65, 15)))]
        hh = [d.multiline_textbbox((0, 0), t, font=f, spacing=4)[3]+10*q for t, f, _ in words]; yy = min(max(Y-hh[0]*.5, 8), h*2-sum(hh)-10)
        for (t, f, c), k in zip(words, hh): d.multiline_text((X-22*q if l else X+22*q, yy), t, font=f, fill=c, anchor='ra' if l else 'la', align='right' if l else 'left', spacing=4); yy += k
    big.resize((1600, round(1600*h/w)), Image.LANCZOS).save(DOCS/f'img/{out}.webp', quality=88, method=6)
def pictures():
    "pictures that are put together from others: the cut with its names for GitHub, the picture on top of the README, the one for shared links, and those of the strength tests"
    used = {q[0] for q in TESTS} | set(re.findall(r"pic\('(\w+)'", (ROOT/'fea/page.py').read_text(encoding='utf8')))
    for f in [ROOT/f'cad/out/fea/{k}.png' for k in sorted(used)]:
        im = Image.open(f).convert('RGB'); im.thumbnail((1200, 1200), Image.LANCZOS); im.save(DOCS/f'img/test_{f.stem}.webp', quality=86, method=6)
    for pic, out in (('cutaway', 'cutaway_labels'), ('xray', 'cables'), ('wires_R', 'wiring_right'), ('wires_L', 'wiring_left'), ('board', 'amplifier')): labels(pic, out)
    for c in 'LR': im = Image.open(DOCS/f'img/wires_{c}.webp'); w, h = im.size; im.crop((round(CROP[0]*w), 0, round(CROP[1]*w), h)).save(DOCS/f'img/plugs_{c}.webp', quality=88, method=6)
    hero = Image.open(DOCS/'img/hero_graphite.webp').convert('RGBA')
    def ground(w, h): yy, xx = __import__('numpy').mgrid[0:h, 0:w]; import numpy as np; r = np.clip(np.hypot((xx/w-.62)/.62, (yy/h-.45)/.8), 0, 1)[..., None]; b = np.array([252, 252, 253])*(1-r)+np.array([214, 220, 228])*r; return Image.fromarray((b+np.random.default_rng(1).uniform(-.5, .5, (h, w, 1))).round().clip(0, 255).astype('u1')).convert('RGBA')
    r = ground(1600, 900); q = hero.resize((round(860*1900/1500), 860), Image.LANCZOS); r.alpha_composite(q, (800-q.width//2, 22)); r.convert('RGB').save(DOCS/'img/readme.webp', quality=88, method=6)
    o = ground(1200, 630); q = hero.resize((round(640*1900/1500), 640), Image.LANCZOS); o.alpha_composite(q, (450, 2)); d = ImageDraw.Draw(o); d.multiline_text((64, 176), 'ROOK', font=font(120, True), fill=(15, 23, 42), spacing=2); d.multiline_text((68, 392), 'Print and build\nyour own', font=font(35), fill=(71, 85, 105), spacing=6); o.convert('RGB').save(DOCS/'img/og.jpg', quality=90)
def missing():
    "the page for an address that does not exist"
    return f'''<!doctype html>
<html lang="en">
  <head>
    <base href="/" />
    {head('Page not found: ROOK headphones', 'This page does not exist.')}
  </head>
  <body>
    {header()}
    <main id="main"><section><div class="container"><h1 class="section-title">This page does not exist</h1><p class="section-lead">Maybe there is a typo in the address. <a href="/">Go to the start page</a> or to the <a href="build.html">build guide</a>.</p></div></section></main>
    {FOOTER}
  </body>
</html>
'''
def main():
    if '--pictures' in sys.argv: pictures()
    (DOCS/'img/favicon.svg').write_text(ICON); (ROOT/'BUILD.md').write_text(steps_md(), encoding='utf8', newline='\n'); (DOCS/'.nojekyll').touch()
    (DOCS/'index.html').write_text(fill((HERE/'index.html').read_text(encoding='utf8')), encoding='utf8', newline='\n')
    for f in PAGES: (DOCS/f).write_text(guide(f), encoding='utf8', newline='\n')
    (DOCS/'404.html').write_text(missing(), encoding='utf8', newline='\n'); print('index.html', *PAGES, '404.html')
if __name__ == '__main__': main()
