"""Checks the built website. Run it after build.py.

    python3 check.py            is anything broken?
    python3 check.py --launch   is it also ready for the public?
"""
import hashlib, json, re, sys
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / 'website'
s = json.loads((HERE / 'site.json').read_text(encoding='utf-8'))
broken, todo = [], []


class Page(HTMLParser):
    def __init__(self):
        super().__init__(); self.ids, self.links, self.files, self.h1 = [], [], [], 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.h1 += tag == 'h1'
        if a.get('id'): self.ids.append(a['id'])
        if tag == 'a' and a.get('href'): self.links.append(a['href'])
        if a.get('src'): self.files.append(a['src'])
        if a.get('srcset'): self.files += [x.split()[0] for x in a['srcset'].split(',')]


pages = {}
for f in sorted(OUT.glob('*.html')):
    p = Page(); p.feed(f.read_text(encoding='utf-8')); pages[f.name] = p
if len(pages) != len(s['homes']) + 1:
    broken.append(f'expected {len(s["homes"]) + 1} pages and found {len(pages)}. Run build.py again')
for name, p in pages.items():
    if p.h1 != 1: broken.append(f'{name}: {p.h1} main headings')
    for i in {i for i in p.ids if p.ids.count(i) > 1}: broken.append(f'{name}: "{i}" is used twice')
    for x in set(p.files):
        if not (OUT / x).is_file(): broken.append(f'{name}: missing {x}')
    for x in set(p.links):
        if re.match(r'(https?|mailto|tel):', x): continue
        path, _, spot = x.partition('#')
        if (path or name) not in pages: broken.append(f'{name}: link to missing page {path}')
        elif spot and spot not in pages[path or name].ids: broken.append(f'{name}: link to missing section #{spot}')

sample = json.loads((HERE / 'theme/sample-content.json').read_text(encoding='utf-8'))
b = s['broker']
if s['demo']: todo.append('"demo" is still true, so the site says it is a concept and sends nothing')
if s['opening']['style'] == 'walkthrough':
    walk = s['opening'].get('walkthrough', {})
    if not all(walk.get(k) and not walk[k].startswith(('sample-', 'fuego-')) for k in ('day', 'dusk', 'doorway', 'view', 'last')):
        todo.append('the walk-through still shows sample pictures. Use your own five in opening.walkthrough, or set opening.style to "photo"')
    elif not (walk.get('door') and walk.get('inset')):
        todo.append('set opening.walkthrough.door and inset to match your own exterior photo')
if b.get('signature') == 'sample': todo.append("the signature is the sample broker's. Clear it or use a photo of the real one")
if s.get('logo') == 'sample': todo.append('the logo is the sample one. Clear it or add the real one')
if not b.get('prc_licence'): todo.append('broker.prc_licence is empty')
if re.search('test|sample|0000', b.get('prc_licence', ''), re.I): todo.append('broker.prc_licence looks like a placeholder')
if re.search(r'(\.example|@example\.\w+|\.invalid|\.test)$', b.get('email', '')): todo.append('broker.email is a placeholder, not a real inbox')
if not (b.get('phone') or b.get('email') or b.get('messenger')): todo.append('no phone, email or Messenger link')
if not (b.get('email') or s['inquiries'].get('form_address')): todo.append('viewing requests have nowhere to go. Add broker.email or inquiries.form_address')
for h in s['homes']:
    if str(h.get('floor_plan', '')).startswith('sample:'): todo.append(f'{h["name"]}: the floor plan is a sample. Use the real plan or clear it')

def names(v):
    if isinstance(v, dict): v = v.values()
    if isinstance(v, (dict, list)) or not isinstance(v, str) and hasattr(v, '__iter__'):
        for x in v: yield from names(x)
    elif isinstance(v, str): yield v


for n in sample['names']:
    if n in set(names(s)): todo.append(f'sample name still used: {n}')
credited = {c['photo'] for c in s.get('photo_credits', [])}
for n in sorted(set(names(s))):
    f = HERE / 'photos' / n
    if n and len(n) < 200 and f.is_file():
        if hashlib.sha256(f.read_bytes()).hexdigest() in sample['photos']: todo.append(f'sample photo still used: {n}')
        if n in ('fuego-point.webp', 'punta-fuego-cove.webp', 'punta-fuego-sunset.webp') and n not in credited: todo.append(f'{n} must keep its photographer credit')

for x in broken: print('BROKEN:', x)
if '--launch' in sys.argv:
    for x in todo: print('NOT READY:', x)
    if not broken and not todo: print('Ready to publish, once the broker has checked every fact on every page.')
    sys.exit(bool(broken or todo))
if not broken: print(f'{len(pages)} pages, nothing broken. {len(todo)} things left before launch' + (' (run with --launch to see them)' if todo else ''))
sys.exit(bool(broken))
