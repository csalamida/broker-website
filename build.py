"""Turns site.json and photos/ into a finished website in website/.

    python3 -m pip install -r requirements.txt
    python3 build.py
"""
import json, re, shutil, sys
from pathlib import Path
from urllib.parse import urlparse
from jinja2 import Environment, FileSystemLoader
from markupsafe import Markup, escape
from PIL import Image, ImageOps

HERE = Path(__file__).resolve().parent
THEME, PHOTOS, OUT = HERE / 'theme', HERE / 'photos', HERE / 'website'
WIDTHS = (480, 960, 1600, 2400, 3200)


def stop(message):
    sys.exit('Stopped: ' + message)


def slug(text):
    return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')


try:
    s = json.loads((HERE / 'site.json').read_text(encoding='utf-8'))
except json.JSONDecodeError as e:
    stop(f'site.json has a typing mistake on line {e.lineno}: {e.msg}')

homes = s['homes']
if not homes:
    stop('site.json needs at least one home')
for h in homes:
    h['slug'] = slug(h['name'])
    if not h['slug'] or h['slug'] == 'index':
        stop(f'"{h["name"]}" cannot be used as a page name')
if len({h['slug'] for h in homes}) != len(homes):
    stop('two homes have the same name')

(OUT / 'img').mkdir(parents=True, exist_ok=True)
for old in OUT.glob('*.html'):
    old.unlink()
used, sizes = {}, {}


def prepare(name):
    """Make every size of one photo. Saving again also removes the location data phones add to photos."""
    if name in used:
        return used[name]
    source = PHOTOS / name
    if not name or not source.is_file():
        stop(f'photos/{name} is named in site.json but is not in the photos folder')
    try:
        im = ImageOps.exif_transpose(Image.open(source))
        im = im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'P') else 'RGB')
    except Exception:
        stop(f'photos/{name} cannot be opened. Save it as JPG, PNG or WebP (iPhone HEIC photos need converting)')
    made = []
    widths = [w for w in WIDTHS if w < im.width * .93] + [min(im.width, 3840)]
    for w in widths:
        f = OUT / 'img' / f'{slug(source.stem)}-{slug(source.suffix)}-{w}.webp'
        if not f.exists() or f.stat().st_mtime < source.stat().st_mtime:
            im.resize((w, round(im.height * w / im.width)), Image.LANCZOS).save(f, quality=84, method=4)
        made.append((f.name, w))
    used[name], sizes[name] = made, im.size
    return made


def pic(name, alt='', fit='100vw', tall='', early=False, focus=''):
    files = prepare(name)

    def painted(n):
        """The width the photo really covers, including the parts cropped off."""
        w, h = sizes[n]
        r = w / h
        if fit == 'hero':
            return f'max(100vw, {r * 100:.2f}svh)'
        if fit == 'next':
            return f'(max-width:760px) max(100vw, {r * 54:.2f}svh), max(100vw, {r * 65:.2f}svh)'
        if fit == 'folio':
            return f'(max-width:660px) max(100vw, {r * 105:.2f}vw), (max-width:920px) max(49vw, {r * 58:.2f}vw), max(62vw, {r * 44:.2f}vw)'
        return fit

    def srcset(n):
        return ', '.join(f'img/{f} {w}w' for f, w in prepare(n))

    source = ''
    if tall:
        prepare(tall)
        source = f'<source media="(max-aspect-ratio: 4/5)" srcset="{srcset(tall)}" sizes="{painted(tall)}">'
    main = next((f for f, w in files if w >= 960), files[-1][0])
    load = 'fetchpriority="high"' if early else 'loading="lazy" decoding="async"'
    style = f' style="object-position:{escape(focus)}"' if focus else ''
    w, h = sizes[name]
    return Markup(f'<picture>{source}<img {load} src="img/{main}" srcset="{srcset(name)}" sizes="{painted(name)}" alt="{escape(alt)}" width="{w}" height="{h}"{style}></picture>')


def fit(text, room):
    return round(min(1, room / max(1, len(text))), 3)


def fitword(text, room):
    """Phones put each word of the headline on its own line, so size it by the longest word and the number of lines."""
    words = text.split() or ['']
    return round(min(1, room / max(map(len, words)), 2.4 / len(words)), 3)


def rooms(n):
    return f'{n} bedroom' + ('' if str(n) == '1' else 's')


def plan(h):
    name = h.get('floor_plan', '')
    if not name.startswith(('sample:', 'plan:')):
        return None
    drawn = THEME / 'plans' / (name.partition(':')[2] + '.json')
    if not drawn.exists():
        stop(f'No drawn plan for "{name}". Run: python3 tools/plans.py')
    d = json.loads(drawn.read_text(encoding='utf-8'))
    row = sum(f['grow'] for f in d['floors'][:2])
    for f in d['floors']:
        f['share'] = round(100 * f['grow'] / row, 3) - .001
    return d


read = lambda f: (THEME / f).read_text(encoding='utf-8')
b, near = s['broker'], s['nearby']
walk = s['opening']['style'] == 'walkthrough'
if not walk and not s['opening']['photo']:
    stop('opening.photo is empty. Name the best wide photo of the area or a home')

route, art, origin = [], '', None
if near.get('map') == 'custom':
    if not (THEME / 'custom-map.json').exists():
        stop('Draw your map first: python3 tools/make_map.py')
    made = json.loads(read('custom-map.json'))
    if len(made['places']) != len(near['places']):
        stop('The list of places changed. Run tools/make_map.py again')
    route = [(f'p{n}', p['minutes'], p['name'], *xy) for n, (p, xy) in enumerate(zip(near['places'], made['places']))]
    ox, oy = made['start']
    origin = (round(ox / 12, 2), round(oy / 12, 2))
    marks = f'<circle class="club" cx="{ox}" cy="{oy}" r="12"/>'
    for n, (k, _, _, x, y) in enumerate(route):
        marks += f'<g data-point="{k}" class="{"picked" if not n else ""}" transform="translate({x} {y})"><circle class="halo" r="15"/><circle class="place" r="9"/></g>'
    art = read('custom-map.svg').replace('</svg>', marks + '</svg>')
elif near.get('map') == 'punta-fuego':
    points = json.loads(read('map-points.json'))
    if sorted(p.get('map_point', '') for p in near['places']) != sorted(points):
        stop('the Punta Fuego map needs its own six places. For any other list, set nearby.map to ""')
    route = [(p['map_point'], p['minutes'], p['name'], *points[p['map_point']]) for p in near['places']]
    marks = '<circle class="club" cx="302" cy="287.1" r="12"/>'
    for n, (k, _, _, x, y) in enumerate(route):
        marks += f'<g data-point="{k}" class="{"picked" if not n else ""}" transform="translate({x} {y})"><circle class="halo" r="15"/><circle class="place" r="9"/></g>'
    art = read('map.svg').replace('</svg>', marks + '</svg>')

signature = ''
if b.get('signature') == 'sample':
    signature = Markup(read('sample-signature.svg'))
elif b.get('signature'):
    signature = pic(b['signature'], '', '30vw')
logo = ''
if s.get('logo') == 'sample':
    logo = Markup(read('sample-mark.svg'))
elif s.get('logo'):
    logo = pic(s['logo'], '', '120px', early=True)

SAMPLE_WALK = {'day': 'sample-opening-day.webp', 'dusk': 'sample-opening-dusk.webp', 'doorway': 'sample-living-room.webp',
               'view': 'sample-sofa-view.webp', 'last': 'fuego-point.webp', 'last_label': 'Fuego Point',
               # where the walk goes in, as parts of the 16:9 exterior photo (0 to 1)
               'door': {'x': .6695, 'y': .694, 'width': .117, 'height': .178},
               # where the doorway photo sits on the exterior while approaching
               'inset': {'left': .52734, 'top': .57292, 'width': .27344, 'height': .27344}}


def sky(im):
    """The walk needs sky above the exterior (a frame twice as tall as 16:9). Add it from the top of the photo."""
    w = im.width
    view = round(w * 9 / 16)
    if im.height < view:
        stop('The walk-through exterior photos must be 16:9 or taller')
    if im.height >= 2 * view:
        return im.crop((0, im.height - 2 * view, w, im.height))
    out = Image.new('RGB', (w, 2 * view))
    top = 2 * view - im.height
    edge = im.crop((0, 0, w, max(2, im.height // 50))).resize((6, 1), Image.BOX).resize((w, 1), Image.BICUBIC)
    out.paste(edge.resize((w, top)), (0, 0))
    out.paste(im, (0, top))
    fade = min(top, im.height // 8)
    mask = Image.linear_gradient('L').resize((w, fade))
    out.paste(Image.composite(im.crop((0, 0, w, fade)), edge.resize((w, fade)), mask), (0, top))
    return out


scenes, walking = [], None
if walk:
    walking = {**SAMPLE_WALK, **{k: v for k, v in s['opening'].get('walkthrough', {}).items() if v}}
    for key in ['day', 'dusk', 'doorway', 'view', 'last']:
        name = walking[key]
        source = PHOTOS / name
        if not source.is_file():
            stop(f'opening.walkthrough.{key}: there is no photos/{name}')
        outer = key in ('day', 'dusk')
        made = f'walk-{key}.webp'
        full, light = OUT / 'img' / made, OUT / 'img' / made.replace('.webp', '-light.webp')
        im = ImageOps.exif_transpose(Image.open(source)).convert('RGB')
        if outer:
            im = sky(im)
        im.thumbnail((3840, 4320), Image.LANCZOS)
        im.save(full, quality=90, method=4)
        if im.width > 2560:
            im.resize((2560, round(im.height * 2560 / im.width)), Image.LANCZOS).save(light, quality=84, method=4)
        else:
            im.save(light, quality=84, method=4)
        scenes.append('img/' + made)

send = s['inquiries']
address = send.get('form_address', '')
if address and urlparse(address).scheme != 'https':
    stop('inquiries.form_address must start with https://')
if not s['demo'] and not address and not b.get('email'):
    stop('nobody would receive viewing requests. Add broker.email or inquiries.form_address')
setup = dict(walk=walking and {'door': walking['door'], 'inset': walking['inset']}, demo=s['demo'], address=address, extra=send.get('extra_fields', {}), email=b.get('email', ''), first=b['first_name'],
             reach=' or '.join(x for x in (b.get('phone'), b.get('email')) if x))
connect = 'https://' + urlparse(address).netloc if address and not s['demo'] else "'none'"

env = Environment(loader=FileSystemLoader(THEME), autoescape=True)
kinds = list(dict.fromkeys(h['kind'] for h in homes))


def page(home):
    after = homes[(homes.index(home) + 1) % len(homes)] if home and len(homes) > 1 else None
    shared = dict(s=s, homes=homes, kinds=kinds, pic=pic, fit=fit, fitword=fitword, rooms=rooms, route=route, mapart=Markup(art), origin=origin, walking=walking, signature=signature, logo=logo,
                  contacts=any(b.get(k) for k in ('prc_licence', 'phone', 'email', 'messenger')))
    # Credit a photo wherever it appears. Sample photos from Wikimedia must keep theirs.
    before = lambda text: [c for c in s.get('photo_credits', []) if slug(Path(c['photo']).stem) + '-' in text or c['photo'] in text]
    name = 'home.html' if home else 'index.html'
    data = dict(shared, h=home, after=after, plan=plan(home) if home else None)
    first = env.get_template(name).render(credits=[], **data)
    body = env.get_template(name).render(credits=before(first + (' '.join(scenes) if not home else '')), **data)
    share = 'img/' + prepare((home or homes[0])['photo'])[-1][0]
    return env.get_template('page.html').render(s=s, homes=homes, home=home, body=Markup(body), style=Markup(read('style.css')),
                                                script=Markup(read('site.js') + '\n' + read('opening.js')), scenes=scenes, setup=setup, connect=Markup(connect), share=share)


for home in [None] + homes:
    f = OUT / ((home['slug'] if home else 'index') + '.html')
    f.write_text(page(home), encoding='utf-8')
keep = {f for made in used.values() for f, _ in made} | {Path(x).name for x in scenes} | {Path(x).name.replace('.webp', '-light.webp') for x in scenes}
for f in (OUT / 'img').iterdir():
    if f.name not in keep:
        f.unlink()
print(f'Built {len(homes) + 1} pages. Open {OUT / "index.html"}')
