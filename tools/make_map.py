"""Draw an illustrated map of your own area from OpenStreetMap: land, sea, lakes and main roads.

In site.json set, under "nearby":
    "map": "custom",
    "starting_at": [14.0713, 120.6265],          latitude, longitude of the place drive times start from
    "places": [{"name": "Public market", "minutes": 17, "at": [14.0700, 120.6300]}, ...]
(Right-click a spot in Google Maps or OpenStreetMap to copy its latitude and longitude.)

    python3 -m pip install shapely
    python3 tools/make_map.py          writes theme/custom-map.svg and theme/custom-map.json
    python3 build.py
Drive times are not calculated. Use ones you have checked yourself.
"""
import json, math, sys, time, urllib.parse, urllib.request
from pathlib import Path
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import linemerge, polygonize, unary_union

ROOT = Path(__file__).resolve().parent.parent
near = json.loads((ROOT / 'site.json').read_text(encoding='utf-8'))['nearby']
start, places = near.get('starting_at'), near.get('places', [])
if not start or not places or any('at' not in p for p in places):
    sys.exit('Add nearby.starting_at and an "at": [latitude, longitude] to every place in site.json.')

spots = [start] + [p['at'] for p in places]
lats, lons = [s[0] for s in spots], [s[1] for s in spots]
mid_lat, mid_lon = (min(lats) + max(lats)) / 2, (min(lons) + max(lons)) / 2
k = math.cos(math.radians(mid_lat))
span = max(max(lats) - min(lats), (max(lons) - min(lons)) * k, .02) * 1.5      # degrees of latitude across the map
scale = 1200 / span
xy = lambda lat, lon: (600 + (lon - mid_lon) * k * scale, 600 - (lat - mid_lat) * scale)

half_lat, half_lon = span * .75, span * .95 / k         # wide screens show land past the sides
area = f'{mid_lat - half_lat},{mid_lon - half_lon},{mid_lat + half_lat},{mid_lon + half_lon}'
kinds = 'motorway|trunk|primary|secondary' + ('|tertiary' if span < .25 else '')
query = f'[out:json][timeout:90];(way["natural"="coastline"]({area});way["natural"="water"]({area});way["highway"~"^({kinds})$"]({area});relation["natural"="water"]({area}););out geom;'
ways, problem = None, None
for server in ['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter', 'https://overpass-api.de/api/interpreter']:
    request = urllib.request.Request(server, urllib.parse.urlencode({'data': query}).encode(), {'User-Agent': 'broker-website-template/1.0'})
    try:
        ways = json.load(urllib.request.urlopen(request, timeout=100))['elements']
        break
    except Exception as e:
        problem = e
        time.sleep(5)
if ways is None:
    sys.exit(f'OpenStreetMap did not answer ({problem}). Wait a minute and run it again.')

frame = box(-500, -300, 1700, 1500)
coast, water, roads = [], [], []
for w in ways:
    if w.get('type') == 'relation':                      # big lakes are several ways joined into an outline
        rings = {role: [LineString([xy(p['lat'], p['lon']) for p in m['geometry']]) for m in w.get('members', [])
                        if m.get('role') == role and len(m.get('geometry', [])) > 1] for role in ('outer', 'inner')}
        lake = unary_union(list(polygonize(unary_union(rings['outer'])))) if rings['outer'] else Polygon()
        if rings['inner']:
            lake = lake.difference(unary_union(list(polygonize(unary_union(rings['inner'])))))
        water += list(getattr(lake, 'geoms', [lake]))
        continue
    pts = [xy(p['lat'], p['lon']) for p in w.get('geometry', [])]
    if len(pts) < 2: continue
    tags = w.get('tags', {})
    if tags.get('natural') == 'coastline': coast.append(LineString(pts))
    elif tags.get('natural') == 'water':
        if len(pts) > 3 and pts[0] == pts[-1]: water.append(Polygon(pts).buffer(0))
    else: roads.append(LineString(pts))

# OpenStreetMap draws coastlines with the land on the left. On screen (y down) that is the (dy, -dx) side.
land = [frame]
if coast:
    lines = linemerge(coast) if len(coast) > 1 else coast[0]
    lines = [l for l in getattr(lines, 'geoms', [lines])]
    cut = unary_union([frame.boundary] + [l.intersection(frame) for l in lines])
    land = []
    for piece in polygonize(cut):
        inside, votes = piece.buffer(-.05), 0
        for line in lines:
            c = list(line.coords)
            for (ax, ay), (bx, by) in zip(c, c[1:]):
                dx, dy = bx - ax, by - ay
                d = math.hypot(dx, dy)
                if not d: continue
                mx, my, nx, ny = (ax + bx) / 2, (ay + by) / 2, dy / d * .2, -dx / d * .2
                if inside.contains(Point(mx + nx, my + ny)): votes += 1
                elif inside.contains(Point(mx - nx, my - ny)): votes -= 1
        if votes > 0: land.append(piece)


def path(coords, close=False):
    return 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in coords) + ('Z' if close else '')


def shapes(geom, cls):
    out = []
    for g in getattr(geom, 'geoms', [geom]):
        g = g.simplify(1)
        if not g.is_empty:
            out.append(f'<path class="{cls}" fill-rule="evenodd" d="' + path(g.exterior.coords, True)
                       + ''.join(path(i.coords, True) for i in g.interiors) + '"/>')
    return ''.join(out)


art = ''.join(shapes(p, 'land') for p in land)
art += ''.join(shapes(w.intersection(frame), 'pond') for w in water if w.area > 40 and w.intersects(frame))
art += ''.join(f'<path class="way" d="{path(r.simplify(1).coords)}"/>' for r in roads if r.intersects(frame))
(ROOT / 'theme' / 'custom-map.svg').write_text(f'<svg viewBox="0 0 1200 1200" aria-hidden="true"><g>{art}</g></svg>', encoding='utf-8')
points = {'start': [round(v, 1) for v in xy(*start)], 'places': [[round(v, 1) for v in xy(*p['at'])] for p in places]}
(ROOT / 'theme' / 'custom-map.json').write_text(json.dumps(points), encoding='utf-8')
print(f'Map drawn: {len(land)} land area(s), {len(water)} lake(s), {len(roads)} road pieces. Run build.py, then look at it.')
