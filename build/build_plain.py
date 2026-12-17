"""Take the guide (alga-psa-demo/demo/guide), inline the logo and every screenshot as data URIs, and
write build/index.plain.html. That file is encrypted into index.html and is git-ignored, so the
encrypted payload is the only place the guide exists on the public site."""
import base64, json, pathlib, re
B = pathlib.Path(__file__).parent
SRC = pathlib.Path.home() / 'Work/SaaScend/Xypher/alga-psa-demo/demo/guide'
html = (SRC / 'index.html').read_text()
def uri(p):
    mime = 'image/png' if p.suffix == '.png' else 'image/jpeg'
    return f'data:{mime};base64,' + base64.b64encode(p.read_bytes()).decode()
# static <img src="img/...">
html, n_static = re.subn(r'src="img/([^"$]+)"', lambda m: f'src="{uri(SRC / "img" / m.group(1))}"', html)
# screenshots the script loads by name -> window.IMG map
names = sorted(set(re.findall(r'S\([^\n]*?,"([a-z0-9-]+)","[^"]*"\)', html)) | set(re.findall(r'\]\],"([a-z0-9-]+)"', html)))
imgs = {n: uri(SRC / 'img' / f'{n}.jpg') for n in names if (SRC / 'img' / f'{n}.jpg').exists()}
missing = [n for n in names if n not in imgs]
if missing: raise SystemExit(f'missing screenshots: {missing}')
# Postman collection link -> data URI download
pm = SRC / 'postman' / 'dxr-q2c.postman_collection.json'
if 'href="postman/dxr-q2c.postman_collection.json"' in html:
    html = html.replace('href="postman/dxr-q2c.postman_collection.json"', 'href="data:application/json;base64,' + base64.b64encode(pm.read_bytes()).decode() + '"')
html = html.replace('<script>', '<script>window.IMG=' + json.dumps(imgs) + ';</script>\n<script>', 1)
html = html.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<meta name="robots" content="noindex,nofollow,noarchive,nosnippet">', 1)
(B / 'index.plain.html').write_text(html)
print(f'inlined {n_static} static image(s) + {len(imgs)} screenshots -> build/index.plain.html ({len(html):,} bytes)')
