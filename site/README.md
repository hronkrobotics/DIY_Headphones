# The website

[rook.hronk.ca](https://rook.hronk.ca). Plain HTML, CSS and JavaScript. No cookies, no visitor counter, and nothing is loaded from other servers.

| To change | Edit |
| --- | --- |
| Front page | `index.html` |
| Build guide | `steps.py`. It makes the web page and `BUILD.md` |
| Parts, wiring, sound, strength, fits | the `.md` files in the main folder |
| Look, 3D view | `docs/css`, `docs/js` |
| Address, server settings | `wrangler.jsonc`, and `SITE` in `build.py` |
| Rules for the look and the words | `check.py` |

```
python site/build.py                                # writes the pages into docs/
python -m http.server 8010 --directory docs         # look at them: http://localhost:8010
cd site
npx wrangler deploy                                 # publish. Only the owner of the address can do this
```

Do not edit the pages in `docs/` by hand, `build.py` writes them again.

## How it stays simple

The layout follows the project pages of research papers, such as [GELLO](https://wuphilipp.github.io/gello_site/): one white column, short text beside films. The rules for it are not written here, they are in `check.py`, and every message says how to put a mistake right.

```
python site/check.py             # all of it, about three minutes
python site/check.py rules       # colours, sizes, distances, words, links, files that nobody uses
python site/check.py pictures    # does every picture, film and test show the parts as they are now?
python site/check.py browser     # opens every page at three widths and uses it: films, tabs, 3D model, ticks, links
python site/check.py look        # compares the pages with the screenshots in site/look
```

`wrangler deploy` runs the first two before every upload and stops if they find something. If a page is meant to look different, a person looks at the pictures in `cad/out/site` and runs `python site/check.py look --accept`.
