"""Checks the website before it goes online. wrangler runs it before every upload and stops if it finds something.   python site/check.py [rules] [pictures] [browser] [look] [--accept]
rules      colours, sizes and distances only by their names in docs/css/site.css, no class without a use, plain words, no leftover files
pictures   every picture, film and test shows the parts as they are now
browser    a real browser opens every page at three widths and does what a reader does: films, tabs, the 3D model, ticks, links
look       the pages against the screenshots in site/look. Only a person can accept a new look: --accept
Every message says what is wrong, where, and what to do about it."""
import subprocess, functools, hashlib, html.parser, http.server, io, json, pathlib, re, sys, threading
ROOT = pathlib.Path(__file__).resolve().parent.parent; DOCS = ROOT/'docs'; PAPER = ROOT/'paper/ROOK_paper.pdf'; sys.path[:0] = [str(ROOT/'render'), str(ROOT/'site')]
PAGES = ['index.html', 'build.html', 'parts.html', 'wiring.html', 'strength.html', 'fits.html', 'sound.html', '404.html']; WIDTHS = (390, 768, 1280)
found = []
def bad(where, what, fix): found.append(f'{where}: {what}\n    {fix}')
def names(*start): return ', '.join(t for t in TOKENS if t.startswith(start))

# ---- rules for the stylesheet
CSS = (DOCS/'css/site.css').read_text(encoding='utf8'); TOKENS = re.findall(r'^  (--[\w-]+):', CSS, re.M)
NEVER = {'box-shadow': 'A plain page has no shadows. Use a line: border: var(--thin) solid var(--line).', 'text-shadow': 'Take it out.', 'filter': 'Take it out.', 'backdrop-filter': 'Take it out.', 'letter-spacing': 'Take it out, the font is made for its own spacing.',
         'text-transform': 'Write the words the way they should be read.', 'animation': 'Only films move on these pages. Take it out.', 'transition': 'Only films move on these pages. Take it out.'}
SPACE = re.compile(r'(-?0|auto|var\(--(near|gap|far|thin|size-text)\)|calc\((?:[^()]|var\([^()]*\))*\)|\s)+')
def stylesheet():
    css = re.sub(r'/\*.*?\*/', lambda m: '\n'*m[0].count('\n'), CSS, flags=re.S)
    for n, line in enumerate(css.splitlines(), 1):
        at = f'docs/css/site.css:{n}'
        for prop, v in re.findall(r'(?<![\w-])([a-z-]+)\s*:\s*([^;{}]+);', line):
            if line.startswith('  --') or line.startswith(('@font-face', '  :root')): continue
            if m := re.search(r'#[0-9a-f]{3,8}\b|\b(?:rgba?|hsla?|oklch|color-mix)\(|\b(?:white|black|gr[ae]y|red|blue|green|orange)\b(?!\))', v, re.I): 
                if f'--{m[0]}' not in v: bad(at, f'{prop} uses the colour {m[0]}', f'Use one of the named colours: {names("--ink", "--text", "--link", "--pale", "--line", "--white", "--load")}.')
            if prop in NEVER: bad(at, prop, NEVER[prop])
            if 'gradient(' in v and '.bars' not in line: bad(at, 'a gradient', 'Use one plain colour, var(--white) or var(--pale).')
            if prop == 'font-size' and not re.fullmatch(r'var\(--size-\w+\)', v.strip()): bad(at, f'font-size {v}', f'Use one of {names("--size")}.')
            if prop == 'border-radius' and v.strip() not in ('0', 'var(--round)', '100vw'): bad(at, f'border-radius {v}', 'Use var(--round) for pictures, 100vw for the buttons, or 0.')
            if re.fullmatch(r'(padding|margin)(-\w+)?|(row-|column-)?gap', prop) and not SPACE.fullmatch(v): bad(at, f'{prop} {v}', 'Use a named distance: var(--near), var(--gap) or var(--far).')
            if prop.startswith('border') and re.search(r'\d+px', v): bad(at, f'{prop} {v}', 'Use var(--thin) or var(--thick).')
    for t in TOKENS:
        if CSS.count(f'var({t})') == 0: bad('docs/css/site.css', f'nothing uses {t}', 'Delete it.')
    rgb = lambda t: [int(re.search(rf'^  {t}: #(\w+);', CSS, re.M)[1][i:i+2], 16)/255 for i in (0, 2, 4)]; lum = lambda t: sum(k*(c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4) for k, c in zip((.2126, .7152, .0722), rgb(t)))
    for a in ('--ink', '--text', '--link'):
        for b in ('--white', '--pale'):
            c = (lum(b)+.05)/(lum(a)+.05)
            if c < 4.5: bad('docs/css/site.css', f'{a} on {b} has a contrast of {c:.1f}', f'Make {a} darker until it reaches 4.5.')

# ---- rules for the pages
WORDS = {r'\bseamless|\beffortless|\belevat(?:e|es|ing) your|\bunleash|\bunlock|\bempower|\bsupercharg|\bgame.?chang|\bcutting.edge|\bstate.of.the.art|\bworld.class|\bnext.level|\brevolution|\breimagin|\bdelve|\bmeticulous|\bstunning|\bleverag|\bstreamlin|\bpeace of mind|\bsay goodbye|\blook no further|\bbest of both|\bwhether you': 'It sounds like an advert. Say what the thing does, with a number if there is one.',
         r"\bnot just\b|\bisn.t just\b|\bmore than just\b|\bnot only\b": 'Say what it is, not what it is not only.', '\u2014': 'No long dashes. Make two sentences, or use a comma.', r'(?<![\w<])!(?!\[)|\w!(?=\s|$)': 'No exclamation marks.',
         '[\u2600-\u27bf\U0001f300-\U0001faff]': 'No emoji. Use a word.', r'\bepoxy\b': 'The guide says superglue gel or two-part glue for the magnets. Use these words.'}
SECRET = ROOT/'site/private_words.txt'                                      # not in git: words that must not go public, one pattern per line. They would give something away if they stood here
class Page(html.parser.HTMLParser):
    "what is in a page: classes, names, links, files, headings and words"
    def __init__(s, f): super().__init__(); s.f, s.open, s.classes, s.ids, s.links, s.files, s.heads, s.words = f, [], set(), set(), [], [], [], []; s.feed((DOCS/f).read_text(encoding='utf8'))
    def handle_starttag(s, tag, attrs):
        a = dict(attrs); at = f'docs/{s.f}:{s.getpos()[0]}'
        if tag not in ('img', 'meta', 'link', 'input', 'br', 'hr', 'source', 'path', 'rect', 'base'): s.open.append(tag)
        s.classes |= set((a.get('class') or '').split()); s.ids |= {a['id']} if 'id' in a else set()
        if 'style' in a and not re.fullmatch(r'--share:\d+%', a['style']): bad(at, f'style="{a["style"]}"', 'Styles belong into docs/css/site.css. Only the length of a bar (--share) is written here.')
        if tag == 'a' and 'href' in a: s.links.append((at, a['href']))
        for k in ('src', 'poster') + (('href',) if tag == 'link' and a.get('rel') != 'canonical' else ()):
            if k in a: s.files.append((at, a[k]))
        if a.get('property') == 'og:image': s.files.append((at, a['content'].split('hronk.ca/')[-1]))
        if tag == 'img' and not a.get('alt'): bad(at, f'{a.get("src")} has no alt text', 'Say in one sentence what the picture shows.')
        if tag == 'img' and 'width' not in a and not a.get('src', '').endswith('.svg'): bad(at, f'{a.get("src")} has no width and height', 'Add them, or the page jumps while it loads.')
        if tag == 'video' and not (a.get('aria-label') and 'muted' in a and 'playsinline' in a): bad(at, 'a film without aria-label, muted or playsinline', 'Use film() in site/build.py.')
        if re.fullmatch('h[1-6]', tag): s.heads.append((at, int(tag[1])))
    def handle_startendtag(s, tag, attrs): s.handle_starttag(tag, attrs); s.open = s.open[:-1] if s.open and s.open[-1] == tag else s.open
    def handle_endtag(s, tag):
        if tag in s.open: del s.open[len(s.open)-1-s.open[::-1].index(tag):]
    def handle_data(s, d):
        if not {'script', 'style', 'code', 'pre'} & set(s.open): s.words.append((f'docs/{s.f}:{s.getpos()[0]}', d))
def pages():
    P = {f: Page(f) for f in PAGES}; js = ''.join(f.read_text(encoding='utf8') for f in (DOCS/'js').glob('*.js')); css = re.sub(r'/\*.*?\*/|url\([^)]*\)', '', CSS, flags=re.S); styled = set(re.findall(r'\.([a-zA-Z][\w-]*)', re.sub(r'\{[^{}]*\}', '{}', css)))
    for f, p in P.items():
        for c in sorted(c for c in p.classes-styled if not re.search(rf'["\'. ]{re.escape(c)}["\'. ]', js)): bad(f'docs/{f}', f'neither the stylesheet nor a script knows the class "{c}"', 'Take it out of the page, or use a class that exists.')
        if [h for _, h in p.heads].count(1) != 1: bad(f'docs/{f}', 'needs exactly one h1', 'One title for each page.')
        for (at, a), (_, b) in zip(p.heads[1:], p.heads):
            if a > b+1: bad(at, f'h{a} comes after h{b}', f'Use h{b+1}.')
        for at, d in p.words:
            for w, fix in WORDS.items():
                if m := re.search(w, d, re.I if w[0] == '\\' else 0): bad(at, f'"{d[max(0, m.start()-30):m.end()+30].strip()}"', fix)
        for at, u in p.links:
            if re.match(r'https?:|mailto:', u):
                if 'olga' in u: bad(at, f'link to {u}', 'This site stands on its own. Take the link out.')
                continue
            q, _, h = u.partition('#'); q = {'': f, './': 'index.html'}.get(q, q)
            if not (DOCS/q).exists(): bad(at, f'link to {u}, which does not exist', 'Correct the link.')
            elif h and q in P and h not in P[q].ids: bad(at, f'link to {u}, but {q} has no such heading', 'Correct the part after the #.')
        for at, u in p.files:
            if re.match('https?:', u): bad(at, f'loads {u} from another server', 'Put a copy into docs/, or do without it.')
            elif not (DOCS/u).exists(): bad(at, f'{u} is missing', 'Make it, or take it out of the page.')
    for c in sorted(styled-set().union(*(p.classes for p in P.values()))):
        if not re.search(rf'(?<![\w-]){re.escape(c)}(?![\w-])', js): bad('docs/css/site.css', f'nothing uses .{c}', 'Delete the rule.')
    if not SECRET.exists(): print('site/private_words.txt is missing, so nobody looks for private words')
    else:
        never = re.compile('|'.join(f'(?:{q})' for q in SECRET.read_text(encoding='utf8').split('\n') if q.strip()), re.I); git = lambda *a: subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True, encoding='utf8').stdout.split('\n')
        for u in sorted({*git('ls-files'), *git('ls-files', '-o', '--exclude-standard')}):
            if pathlib.Path(u).suffix in ('.md', '.html', '.css', '.js', '.py', '.json', '.svg', '.txt', '.csv', '.jsonc', '.scad', '.sh', '.toml', '.tex', '.bib', '') and (ROOT/u).is_file() and (m := never.search((ROOT/u).read_text(encoding='utf8', errors='ignore'))): bad(u, f'the private word "{m[0]}"', 'Take it out before anybody sees it.')
        from pypdf import PdfReader
        for i, q in enumerate(PdfReader(PAPER).pages, 1):
            if m := never.search(q.extract_text()): bad(f'paper/{PAPER.name}, page {i}', f'the private word "{m[0]}"', 'Take it out before anybody sees it.')
    if (DOCS/PAPER.name).read_bytes() != PAPER.read_bytes(): bad(f'docs/{PAPER.name}', 'is another version than the one in paper/', 'Run site/build.py.')
    text = js+CSS+(DOCS/'css/plain.css').read_text(encoding='utf8')+''.join(f.read_text(encoding='utf8') for f in [*ROOT.glob('*.md'), *DOCS.glob('*.html'), *(DOCS/'vendor').rglob('*.js')]); same = {}
    for f in sorted(q for q in DOCS.rglob('*') if q.is_file() and q.name != 'OFL.txt' and q.parent.name in ('img', 'video', 'drawings', 'models', 'fonts', 'js', 'css')):
        if not re.search(rf'(?<![\w-]){re.escape(f.name)}', text): bad(str(f.relative_to(ROOT)), 'no page uses it', 'Delete it.')
        k = hashlib.sha1(f.read_bytes()).hexdigest()
        if k in same: bad(str(f.relative_to(ROOT)), f'is the same file as {same[k]}', 'One of them stands in for a picture that was never made. Make it.')
        same[k] = f.name
def rules(): stylesheet(); pages()

# ---- old pictures
HOW = {'step_': 'render/steps.py {}', 'film_': 'render/pictures.py film_{}', 'clip_': 'render/pictures.py clips', 'test_': 'fea/film.py {}   (with .venv-fea)', 'hero_': 'render/pictures.py hero'}
def pictures():
    from shoot import model; now, made = model(), json.loads((ROOT/'render/made.json').read_text()); own = ('wiring.svg', 'favicon.svg', 'bass.png')          # drawn by hand or a chart
    for f in sorted([*(DOCS/'img').iterdir(), *(DOCS/'video').iterdir(), *(DOCS/'drawings').iterdir(), *(DOCS/'models').glob('*.glb')]):
        if f.name in own or made.get(f.name) == now: continue
        how = next((v.format(f.stem[len(k):]) for k, v in HOW.items() if f.stem.startswith(k)), {'drawings': f'cad/drawings.py {f.stem}', 'models': 'cad/web.py', 'video': f'render/pictures.py film_{f.stem}'}.get(f.parent.name, f'render/pictures.py {f.stem}, render/table.py {f.stem} or site/build.py --pictures'))
        bad(str(f.relative_to(ROOT)), f'shows the parts as they were in state {made.get(f.name, "unknown")}, now they are in state {now}', f'Make it again: python {how}')
    for f in sorted((ROOT/'fea/results').glob('*.json')):
        if f.name == 'bench.json': continue                                                # simple bars, not the parts
        if (r := json.loads(f.read_text(encoding='utf8'))) and r.get('model') != now: bad(f'fea/results/{f.name}', 'is a test of older parts', 'Run it again, fea/README.md has the command.')

# ---- a real browser
SHOTS = ROOT/'cad/out/site'; LOOK = ROOT/'site/look'
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
class Browser:
    "Edge or Chrome on a small server that shows docs/"
    def __enter__(s):
        from playwright.sync_api import sync_playwright
        s.srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(DOCS))); threading.Thread(target=s.srv.serve_forever, daemon=True).start(); s.base = f'http://127.0.0.1:{s.srv.server_port}/'; SHOTS.mkdir(parents=True, exist_ok=True)
        s.p = sync_playwright().start(); s.b = s.p.chromium.launch(channel='msedge', args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required']); return s
    def __exit__(s, *a): s.b.close(); s.p.stop(); s.srv.shutdown()
    def open(s, f, w, h=900, **k):
        pg = s.b.new_context(viewport=dict(width=w, height=h), **k).new_page(); at = f'{f} at {w} px'
        pg.on('console', lambda m: bad(at, f'the browser says: {m.text}', 'Correct the script or the file it names.') if m.type in ('error', 'warning') and 'GPU stall' not in m.text and 'GL Driver' not in m.text else None); pg.on('pageerror', lambda e: bad(at, f'script error: {e}', 'Correct the script.'))
        pg.on('response', lambda r: bad(at, f'{r.url.split("/", 3)[-1]} answers {r.status}', 'Make the file, or correct its name.') if r.status >= 400 else None); pg.goto(s.base+f); pg.wait_for_timeout(300); return pg
def close(pg): pg.context.close()
WIDE = '''() => document.documentElement.scrollWidth <= innerWidth ? [] : [...document.querySelectorAll("body *")].filter(e => e.getBoundingClientRect().right > innerWidth + 1 && !e.closest(".scroll, .strip, .tab-list, pre, .stage")).slice(0, 3).map(e => e.tagName.toLowerCase() + (e.className ? "." + e.className : ""))'''
SMALL = '''() => [...document.querySelectorAll("button, .buttons a, .tick, input")].filter(e => e.offsetParent && e.getBoundingClientRect().height < 13).map(e => e.outerHTML.slice(0, 60))'''
CROSSED = '''() => { // names in the 3D view that lie on each other, or that the line of another name runs through
  const o = document.querySelector('.stage .names').getBoundingClientRect(), S = [...document.querySelectorAll('.stage .names span')], R = S.map(s => s.getBoundingClientRect()), name = i => `"${S[i].textContent}"`, out = []
  document.querySelectorAll('.stage .names i').forEach((e, k) => { const m = new DOMMatrix(getComputedStyle(e).transform), L = parseFloat(e.style.height); R.forEach((r, j) => { for (let t = 0; j !== k && t <= 1; t += .02) { const x = o.x + m.e + m.c * L * t, y = o.y + m.f + m.d * L * t; if (x > r.left + 1 && x < r.right - 1 && y > r.top + 4 && y < r.bottom - 4) { out.push(`the line of ${name(k)} runs through ${name(j)}`); break } } }) })
  R.forEach((a, i) => R.forEach((b, j) => { if (j > i && a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 4 && b.top < a.bottom - 4) out.push(`${name(i)} lies on ${name(j)}`) }))
  return out }'''
def browser():
    def expect(ok, at, what, fix): return ok or bad(at, what, fix)
    with Browser() as B:
        for f in PAGES:
            for w in WIDTHS:
                pg = B.open(f, w); at = f'{f} at {w} px'; h = pg.evaluate('document.documentElement.scrollHeight')
                for y in range(0, h, 800): pg.evaluate(f'scrollTo({{top: {y}, behavior: "instant"}})'); pg.wait_for_timeout(60)
                wide = pg.evaluate(WIDE); expect(not wide, at, f'wider than the screen because of {", ".join(wide)}', 'Let it wrap, or put it into a <div class="scroll">.')
                for e in pg.evaluate(SMALL): bad(at, f'too small to hit: {e}', 'Make it at least 24 px high.')
                for i in pg.evaluate('[...document.images].filter(i => i.complete && !i.naturalWidth).map(i => i.src)'): bad(at, f'{i} does not show', 'Make the picture again.')
                close(pg)
        for w in (1920, 2560): pg = B.open('index.html', w); expect(pg.evaluate('document.querySelector(".strip video:last-child").getBoundingClientRect().right >= document.documentElement.clientWidth - 1'), f'index.html at {w} px', 'the row of clips ends before the edge of the screen', 'The clips have to grow: flex in .strip video, docs/css/site.css.'); close(pg)
        for w in (390, 1280):                                                    # the front page, the way a reader uses it
            pg = B.open('index.html', w); at = f'index.html at {w} px'; plays = lambda: pg.evaluate('[...document.querySelectorAll(".strip video")].filter(v => !v.paused).length'); stop = pg.locator('.strip-stop')
            pg.wait_for_timeout(1500); expect(plays() > 0, at, 'no film in the strip plays', 'See page.js, "A film plays while it is on the screen".'); stop.click(); pg.wait_for_timeout(200); expect(plays() == 0 and stop.inner_text() == 'Play', at, 'the Pause button does not stop the films', 'See page.js, "The row of clips".'); stop.click(); pg.wait_for_timeout(600); expect(plays() > 0, at, 'the films do not go on after Play', 'See page.js, "The row of clips".')
            for tabs in pg.locator('.tabs').all():
                T = tabs.locator('[role=tab]').all()
                for i, t in enumerate(T):
                    t.click(); pg.wait_for_timeout(80); seen = [q.is_visible() for q in tabs.locator('.panel').all()]; expect(seen == [k == i for k in range(len(T))], at, f'the tab "{t.inner_text()}" does not show its own panel alone', 'See page.js, "Tabs".')
                    media = tabs.locator('.panel').nth(i).locator('img, video').first; q = media.bounding_box(); expect(q and q['height'] > 80, at, f'nothing to see behind the tab "{t.inner_text()}"', 'See films() and inside() in site/build.py.')
                T[0].click(); T[0].press('ArrowRight'); expect(T[1].get_attribute('aria-selected') == 'true', at, 'the arrow keys do not move between the tabs', 'See page.js, "Tabs".')
            stage = pg.locator('#stage'); stage.scroll_into_view_if_needed()
            try: pg.wait_for_selector('.stage.is-live', timeout=90000)
            except Exception: bad(at, 'the 3D model does not start', 'Open the page in a browser and read its console.')
            else:
                bar = pg.locator('.view-tools input'); bar.fill('0'); pg.wait_for_timeout(2500); one = stage.screenshot(); bar.fill('100'); pg.wait_for_timeout(2500); two = stage.screenshot(); (SHOTS/f'model_{w}.png').write_bytes(two); expect(share(one, two) > .05, at, 'the slider does not take the model apart', 'See view.js, "Together" and "Apart".')
                q = stage.bounding_box(); seen = False
                for x, y in ((.5, .5), (.4, .5), (.6, .5), (.5, .4), (.5, .6), (.3, .5), (.7, .5)):
                    pg.mouse.move(q['x']+x*q['width'], q['y']+y*q['height']); pg.wait_for_timeout(250); seen = seen or pg.locator('.part-tip').is_visible()
                expect(seen or w < 768, at, 'pointing at a part does not say what it is', 'See view.js, "part-tip".')
            close(pg)
        for w in (390, 768, 1280):                                               # the names in the 3D view, also while the model swings
            pg = B.open('index.html', w); pg.locator('#stage').scroll_into_view_if_needed()
            try: pg.wait_for_selector('.stage.is-live', timeout=90000)
            except Exception: bad(f'index.html at {w} px', 'the 3D model does not start', 'Open the page in a browser and read its console.'); close(pg); continue
            for tab in pg.locator('.tab-list [data-mode]').all():
                tab.click(); az = pg.evaluate('document.querySelector("#stage").view.state.az'); found = set()
                for d in (-9, 0, 9):
                    pg.evaluate(f'document.querySelectorAll(".stage .names span").forEach(e => e.style.transform = ""); document.querySelector("#stage").view.set({{k: 1, az: {az+d}}})')
                    try: pg.wait_for_function('[...document.querySelectorAll(".stage .names span")].every(e => e.style.transform)', timeout=20000)     # a busy computer draws late, and before the first drawing all names lie in one corner
                    except Exception: found.add('some names never get a place'); continue
                    pg.wait_for_timeout(250); found |= set(pg.evaluate(CROSSED))
                for q in sorted(found): bad(f'index.html at {w} px, 3D view "{tab.inner_text()}"', q, 'Give one of them another side or distance in NAMES, docs/js/view.js.')
            close(pg)
        pg = B.open('build.html', 1280); at = 'build.html'; line = pg.locator('.progress strong'); n = pg.locator('[data-step]').count(); pg.on('dialog', lambda d: d.accept())
        pg.locator('.tick input').nth(0).check(); expect(line.inner_text() == f'1 of {n} steps done.', at, f'a tick counts as "{line.inner_text()}"', 'See build.js.'); pg.reload(); pg.wait_for_timeout(300); expect(pg.locator('.tick input').nth(0).is_checked(), at, 'the ticks are gone after a reload', 'See keep() in build.js.')
        pg.locator('.progress a').click(); pg.wait_for_timeout(900); expect(pg.locator('[data-step]').nth(1).evaluate('e => Math.abs(e.getBoundingClientRect().top) < 200'), at, '"Go on with step 2" does not lead to step 2', 'See build.js.'); pg.locator('.progress button').click(); pg.wait_for_timeout(200); expect(line.inner_text() == f'0 of {n} steps done.', at, '"Start again" keeps the ticks', 'See build.js.'); close(pg)
        pg = B.open('index.html', 1280); go = [a.get_attribute('href') for a in pg.locator('.buttons a').all() if not re.match(r'http|.*\.pdf$', a.get_attribute('href'))]; close(pg)
        for u in go+[q for q in PAGES[1:-1]]:
            pg = B.open(u, 1280); t = pg.locator('h1').inner_text(); pg.locator('nav a').first.click(); pg.wait_for_timeout(200); expect(pg.locator('h1').inner_text().startswith('ROOK'), u, 'the link ROOK does not lead back to the front page', 'See nav() in site/build.py.'); close(pg)
        pg = B.b.new_context(java_script_enabled=False, viewport=dict(width=1280, height=900)).new_page(); pg.goto(B.base+'index.html'); hidden = [i for i, q in enumerate(pg.locator('.panel').all()) if not q.is_visible()]; expect(not hidden, 'index.html without scripts', f'{len(hidden)} panels stay hidden', 'See docs/css/plain.css.'); close(pg)

# ---- the look
def share(a, b, mark=None):
    "how much of two pictures differs. mark: file for a picture that shows where"
    import numpy as np; from PIL import Image
    A, C = (np.asarray(Image.open(io.BytesIO(q)).convert('RGB'), int) for q in (a, b)); h, w = min(A.shape[0], C.shape[0]), min(A.shape[1], C.shape[1]); d = np.abs(A[:h, :w]-C[:h, :w]).max(2) > 40
    if mark: e = C[:h, :w].copy(); e[d] = [207, 74, 20]; Image.fromarray(e.astype('u1')).save(mark)
    return float(d.mean())+abs(A.shape[0]-C.shape[0])/max(A.shape[0], C.shape[0])
def look(accept=False):
    from PIL import Image; LOOK.mkdir(exist_ok=True)
    if accept:
        if not sys.stdin.isatty(): raise SystemExit('Only a person can accept a new look, in a terminal of their own.')
        if input('Did you look at the pictures in cad/out/site, and are they right? Type yes: ') != 'yes': raise SystemExit('Nothing changed.')
    with Browser() as B:
        for f in PAGES:
            for w in (390, 1280):
                pg = B.open(f, w, 1500, reduced_motion='reduce'); pg.wait_for_timeout(500); im = Image.open(io.BytesIO(pg.screenshot())).convert('RGB'); close(pg); im = im.resize((w//2, 750), Image.LANCZOS); q = io.BytesIO(); im.save(q, 'webp', quality=80, method=6); name = f'{f[:-5]}_{w}'; old = LOOK/f'{name}.webp'; (SHOTS/f'{name}.webp').write_bytes(q.getvalue())
                if accept or not old.exists(): old.write_bytes(q.getvalue()); print(f'site/look/{name}.webp is new'); continue
                s = share(old.read_bytes(), q.getvalue(), SHOTS/f'{name}_changed.png')
                if s > .004: bad(name, f'{100*s:.1f} % of it looks different', f'Look at cad/out/site/{name}_changed.png. If you did not mean it, correct the page. If you did, a person runs: python site/check.py look --accept')
if __name__ == '__main__':
    todo = [a for a in sys.argv[1:] if not a.startswith('--')] or ['rules', 'pictures', 'browser', 'look']
    for t in todo: n = len(found); look('--accept' in sys.argv) if t == 'look' else globals()[t](); print(f'{t}: {"fine" if len(found) == n else f"{len(found)-n} to correct"}', flush=True)
    print('\n'.join(dict.fromkeys(found))); sys.exit(bool(found))
