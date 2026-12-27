# The website

[rook.hronk.ca](https://rook.hronk.ca). Plain HTML, CSS and JavaScript. No cookies, no visitor counter, and nothing is loaded from other servers.

| To change | Edit |
| --- | --- |
| Front page | `index.html` |
| Build guide | `steps.py`. It makes the web page and `BUILD.md` |
| Parts, wiring, sound, strength, fits | the `.md` files in the main folder |
| Look, 3D view | `docs/css`, `docs/js` |
| Address, server settings | `wrangler.jsonc`, and `SITE` in `build.py` |

```
python site/build.py                                # writes the pages into docs/
python -m http.server 8010 --directory docs         # look at them: http://localhost:8010
cd site
npx wrangler deploy                                 # publish. Only the owner of the address can do this
```

Do not edit the pages in `docs/` by hand, `build.py` writes them again.
