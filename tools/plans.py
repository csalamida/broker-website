"""Floor plans for this website, drawn to scale in metres.

The six homes below are the made-up samples. Add your own with real measured sizes:
copy one entry, rename the key (HOMES['my-house']), and set "floor_plan": "plan:my-house" for that home in site.json.

Rooms are rectangles that share walls. Walls, door swings, fixtures and labels are derived from them,
and every plan is checked before it is written: no overlapping rooms, every room reachable from the
front door, a window in every bedroom, nothing standing in a door swing.

    python3 -m pip install shapely
    python3 tools/plans.py            draws the plans that site.json names with "plan:"
    python3 tools/plans.py --all      redraws every plan here
(y runs down the page, the view is at the bottom)
"""
import json, math
from pathlib import Path
from shapely.geometry import box, LineString, Point
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'theme' / 'plans'
EXT, INT = .26, .13            # wall thickness
f = lambda v: f'{v:.3f}'.rstrip('0').rstrip('.') or '0'


def door(axis, at, a, w=.85, hinge='a', swing=1, kind='door'):
    return dict(axis=axis, at=at, a=a, b=a + w, hinge=hinge, swing=swing, kind=kind)


def rooms(text):
    """name | x y w h | kind, one per line"""
    out = []
    for line in text.strip().splitlines():
        name, r, kind = [s.strip() for s in line.split('|')]
        x, y, w, h = map(float, r.split())
        out.append(dict(name=name, x=x, y=y, w=w, h=h, kind=kind, box=box(x, y, round(x + w, 3), round(y + h, 3))))
    return out


def spans(text):
    """axis at from to, separated by commas"""
    return [(p.split()[0], *map(float, p.split()[1:])) for p in text.split(',') if p.strip()]


HOMES = {}
HOMES['alon'] = [dict(
    title='Ground floor',
    rooms=rooms('''
        Bath          | 0 0 3.6 3.6      | mbath
        Dressing      | 0 3.6 3.6 2.6    | dress
        Main bedroom  | 0 6.2 6 5.8      | main
        Bath          | 3.6 0 2.6 4.8    | bath
        Bedroom 3     | 6.2 0 5.2 4.8    | bed
        Hall          | 3.6 4.8 7.8 1.4  | hall
        Bedroom 2     | 6 6.2 5.4 5.8    | bed
        Entry         | 11.4 0 3.4 4.8   | entry
        Kitchen       | 14.8 0 6.8 4.8   | kitchen
        Living        | 11.4 4.8 5.6 7.2 | living
        Dining        | 17 4.8 4.6 7.2   | dining
        Laundry       | 21.6 0 4.6 2.6   | laundry
        Store         | 21.6 2.6 3 2.2   | store
        WC            | 24.6 2.6 1.6 2.2 | wc
        Bath          | 26.2 0 2.6 4.8   | bath
        Bath          | 28.8 0 3.2 3.6   | mbath
        Dressing      | 28.8 3.6 3.2 2.6 | dress
        Hall          | 21.6 4.8 7.2 1.4 | hall
        Bedroom 4     | 21.6 6.2 5.2 5.8 | bed
        Bedroom 5     | 26.8 6.2 5.2 5.8 | main'''),
    opens=spans('v 11.4 4.8 6.2, v 21.6 4.8 6.2, h 4.8 11.4 14.8, h 4.8 14.8 21.6, v 17 4.8 12'),
    doors=[door('h', 0, 12.5, 1.2, kind='entry'), door('h', 3.6, 1.4, swing=-1), door('h', 6.2, 1.4, .9, swing=-1), door('h', 6.2, 4.6, .95, 'b'),
           door('h', 6.2, 6.4, .9), door('h', 4.8, 4.0, .8, swing=-1), door('h', 4.8, 6.6, .9, swing=-1), door('v', 21.6, .9, .85),
           door('h', 4.8, 22.6, .85, swing=-1), door('h', 4.8, 24.95, .75, swing=-1), door('h', 4.8, 27.6, .8, 'b', swing=-1), door('h', 6.2, 22.0, .9),
           door('h', 6.2, 27.2, .95), door('h', 3.6, 30, swing=-1), door('h', 6.2, 30.2, .9, swing=-1)],
    windows=spans('v 0 .9 2.5, v 0 7.6 10.2, h 0 4.2 5.6, h 0 7.2 10.4, h 0 15.8 20.6, h 0 22.8 25, h 0 26.9 28.1, v 32 .9 2.5, v 32 7.6 10.2'),
    glass=spans('h 12 .9 5.1, h 12 6.9 10.6, h 12 12 21, h 12 22.4 26, h 12 27.7 31.2'),
    kitchen=dict(runs=spans('h 0.13 15.4 21.4'), side=1, island=(16.4, 2.35, 3.2, 1.0), stools='S'),
    sofa=[(14.0, 8.9, 0)], table=[(19.3, 8.7, 90, 8)],
    deck=[(0, 12, 32, 3.4)], pool=[(7, 17.2, 19, 4)], lawn=(0, 15.4, 32, 1.8), trees=[(29.6, 18.7, 1.7), (3.2, 18.6, 1.9)],
    notes=[('Terrace', 16, 13.7), ('Pool', 16.5, 19.2)])]

HOMES['timber'] = [dict(
    title='Ground floor',
    rooms=rooms('''
        Dining        | 0 0 5.6 5        | dining
        Living        | 5.6 0 10.2 5     | living
        Kitchen       | 0 5 5.2 4        | kitchen
        Stair         | 5.2 5 2.6 4      | stair
        Entry         | 7.8 5 3 4        | entry
        WC            | 10.8 5 1.7 2.1   | wc
        Coats         | 10.8 7.1 1.7 1.9 | store
        Study         | 12.5 5 3.3 4     | study'''),
    opens=spans('v 5.6 0 5, h 5 .2 4.6, h 5 5.2 7.8, h 5 7.8 10.8'),
    doors=[door('h', 9, 8.7, 1.2, 'b', -1, 'entry'), door('v', 10.8, 5.7, .75), door('v', 10.8, 7.6, .75, 'b'), door('h', 5, 14.6, .85, 'b')],
    windows=spans('v 0 1 4, v 0 6 8, h 9 1 4.2, h 9 13.2 15.1, h 9 5.9 7.1'),
    glass=spans('h 0 .8 4.8, h 0 6.4 15'),
    kitchen=dict(runs=spans('h 8.87 .13 5.05'), side=-1, island=(.9, 6.2, 2.8, .95), stools='N'),
    sofa=[(10.7, 2.7, 0)], table=[(2.8, 2.4, 0, 6)], stair=dict(at=(5.2, 5, 2.6, 4), run='v', land='b', up=True, down=False),
    deck=[(0, -2.8, 15.8, 2.8)], trees=[(-1.6, 10.7, 1.6), (13.6, 11.6, 1.9)], path=(8.5, 9.2, 1.6, 4), notes=[('Terrace', 7.9, -1.4)]), dict(
    title='Upper floor',
    rooms=rooms('''
        Bedroom 2     | 0 0 4 5          | bed
        Bedroom 3     | 0 5 5.2 4        | bed
        Bath          | 4 0 3.4 3.7      | bath
        Bath          | 7.4 0 2.2 3.7    | bath
        Laundry       | 9.6 0 2 3.7      | laundry
        Landing       | 4 3.7 7.6 1.3    | hall
        Stair         | 5.2 5 2.6 4      | stair
        Landing       | 7.8 5 1.4 4      | void
        Bath          | 11.6 0 4.2 2.9   | mbath
        Dressing      | 11.6 2.9 4.2 2.1 | dress
        Main bedroom  | 9.2 5 6.6 5.2    | main'''),
    opens=spans('h 5 5.2 7.8, h 5 7.8 9.2'),
    doors=[door('v', 4, 4.05, .8, 'b', -1), door('h', 5, 4.25, .8, 'b'), door('h', 3.7, 5.6, .8, swing=-1), door('h', 3.7, 8.5, .8, 'b', swing=-1), door('h', 3.7, 10.2, .8, swing=-1),
           door('h', 5, 9.7, .9), door('h', 5, 14.5, .85, swing=-1), door('h', 2.9, 14.4, .8, swing=-1)],
    windows=spans('h 0 1 3, v 0 6 8, h 9 1 4.2, h 0 5 6.4, h 0 8.1 9, h 0 12.4 14.4, v 15.8 3.3 4.4, v 15.8 6.4 9, h 9 8.1 8.9'),
    glass=spans('h 10.2 10.2 14.8'),
    stair=dict(at=(5.2, 5, 2.6, 4), run='v', land='b', up=False, down=True))]

HOMES['tanaw'] = [dict(
    title='Living level',
    rooms=rooms('''
        Kitchen       | 0 0 5.8 3.6      | kitchen
        Pantry        | 5.8 0 2.2 3.6    | store
        WC            | 8 0 2 3.6        | wc
        Stair         | 10 0 4 2.4       | stair
        Hall          | 10 2.4 4 1.2     | void
        Entry         | 14 0 2.6 3.6     | entry
        Dining        | 0 3.6 5.8 4.8    | dining
        Living        | 5.8 3.6 10.8 4.8 | living'''),
    opens=spans('h 3.6 0 5.8, v 5.8 3.6 8.4, h 3.6 10 14, h 3.6 14 16.6, v 14 2.4 3.6, v 14 0 2.4'),
    doors=[door('v', 16.6, 1.5, 1.2, 'b', -1, 'entry'), door('v', 5.8, 2.4, .8), door('v', 10, 2.55, .8, 'b', -1)],
    windows=spans('v 0 .8 2.8, v 0 4.6 7.2, v 16.6 4.6 7.2'),
    glass=spans('h 8.4 .6 5.2, h 8.4 6.6 15.8'),
    kitchen=dict(runs=spans('h .13 .13 5.5'), side=1, island=(1.3, 2.1, 3.0, .95), stools='S'),
    sofa=[(11.0, 5.9, 0)], table=[(2.9, 6.3, 0, 8)], stair=dict(at=(10, 0, 4, 2.4), run='h', land='a', up=True, down=False),
    deck=[(0, 8.4, 16.6, 3.2)], trees=[(18.3, 9.6, 1.5)], steps=(16.75, 1.5, 3.2, 1.3), notes=[('Terrace', 8.3, 10)]), dict(
    title='Bedroom level',
    rooms=rooms('''
        Bath          | 1 -4 2.6 4       | bath
        Bath          | 3.6 -4 3.2 2.7   | bath
        Laundry       | 6.8 -4 3 2.7     | laundry
        Store         | 9.8 -4 3.2 2.7   | store
        Bath          | 13 -4 3.6 2.7    | bath
        Hall          | 3.6 -1.3 13 1.3  | hall
        Bedroom 2     | 1 0 4.5 5.6      | bed
        Bedroom 3     | 5.5 0 4.5 5.6    | bed
        Stair         | 10 0 4 2.4       | stair
        Landing       | 14 0 2.6 2.4     | void
        Bedroom 4     | 10 2.4 6.6 3.2   | bed'''),
    opens=spans('h 0 14 16.6, v 14 0 2.4'),
    doors=[door('h', 0, 1.9, .8, swing=-1), door('h', 0, 4.35, .9, 'b'), door('h', 0, 5.8, .9), door('h', 2.4, 15.4, .9, 'b'),
           door('h', -1.3, 5.6, .8, 'b', swing=-1), door('h', -1.3, 7.9, .8, swing=-1), door('h', -1.3, 11, .8, swing=-1), door('h', -1.3, 13.4, .8, swing=-1)],
    windows=spans('v 1 -3 -1.6, v 1 1.4 3.6, v 16.6 -3.2 -2, v 16.6 .5 1.9, v 16.6 3.4 4.8'),
    glass=spans('h 5.6 1.7 4.8, h 5.6 6.2 9.3, h 5.6 10.8 15.6'),
    stair=dict(at=(10, 0, 4, 2.4), run='h', land='a', up=True, down=True),
    deck=[(1, 5.6, 15.6, 2.2)], notes=[('Balcony', 8.8, 6.7)]), dict(
    title='Top level',
    rooms=rooms('''
        Bath          | 3.6 -4.6 3.4 2.6 | mbath
        Dressing      | 7 -4.6 3 2.6     | dress
        Main bedroom  | 3.6 -2 6.4 4.4   | main
        Study         | 10 -4.6 6.6 3.3  | study
        Landing       | 10 -1.3 6.6 1.3  | hall
        Stair         | 10 0 4 2.4       | stair
        Landing       | 14 0 2.6 2.4     | void'''),
    opens=spans('h 0 14 16.6, v 14 0 2.4'),
    doors=[door('v', 10, -1.1, .9, swing=-1), door('h', -2, 7.5, .85, swing=-1), door('v', 7, -3.6, .8, swing=-1), door('h', -1.3, 14.6, .85, swing=-1)],
    windows=spans('v 3.6 -4 -2.7, v 3.6 -.9 1.4, v 16.6 -4 -2, v 16.6 .5 1.9, h 2.4 14.6 16'),
    glass=spans('h 2.4 4.4 9.2'),
    stair=dict(at=(10, 0, 4, 2.4), run='h', land='a', up=False, down=True),
    deck=[(3.6, 2.4, 6.4, 3.2)], notes=[('Terrace', 6.8, 4)])]

HOMES['blanca'] = [dict(
    title='Ground floor',
    rooms=rooms('''
        Bath          | 0 0 2.8 3.8      | bath
        Bath          | 2.8 0 3.2 2.5    | bath
        Laundry       | 6 0 3.4 2.5      | laundry
        Hall          | 2.8 2.5 6.6 1.3  | hall
        Bedroom 2     | 0 3.8 4.7 4.8    | bed
        Bedroom 3     | 4.7 3.8 4.7 4.8  | bed
        Entry         | 9.4 0 2.6 3.2    | entry
        Kitchen       | 12 0 5.4 3.2     | kitchen
        Living        | 9.4 3.2 4.4 5.4  | living
        Dining        | 13.8 3.2 3.6 5.4 | dining
        Hall          | 17.4 0 1.2 4.6   | hall
        Stair         | 18.6 0 4 2.4     | stair
        WC            | 18.6 2.4 2.2 2.2 | wc
        Store         | 20.8 2.4 1.8 2.2 | store
        Media room    | 17.4 4.6 5.2 4   | media'''),
    opens=spans('v 9.4 2.55 3.75, h 3.2 9.4 12, h 3.2 12 17.4, v 13.8 3.2 8.6, v 18.6 0 2.4, v 17.4 3.35 4.5'),
    doors=[door('h', 0, 10.1, 1.2, kind='entry'), door('h', 3.8, 1.5, .8, swing=-1), door('h', 3.8, 3.6, .9, 'b'), door('h', 3.8, 5, .9), door('h', 2.5, 4.9, .8, 'b', swing=-1),
           door('h', 2.5, 7.3, .8, swing=-1), door('v', 18.6, 3.6, .75, 'b'), door('h', 4.6, 17.55, .9), door('h', 4.6, 21.4, .75, 'b', swing=-1)],
    windows=spans('v 0 1 2.4, v 0 5.2 7.2, h 0 3.8 5, h 0 7 8.4, h 0 13 16.4, v 22.6 5.4 7.6'),
    glass=spans('h 8.6 .9 3.8, h 8.6 5.6 8.5, h 8.6 9.9 16.9, h 8.6 18.4 21.6'),
    kitchen=dict(runs=spans('h .13 12.2 17.2'), side=1, island=(13.0, 1.95, 2.9, .9), stools='S'),
    sofa=[(11.5, 6.1, 0)], table=[(15.6, 6.0, 90, 6)], stair=dict(at=(18.6, 0, 4, 2.4), run='h', land='b', up=True, down=False),
    deck=[(0, 8.6, 22.6, 5)], pool=[(1.4, 9.9, 7.2, 3)], posts=[(9.6 + i * 2.6, 12) for i in range(4)], notes=[('Veranda', 13.5, 10.4), ('Pool', 5, 11.4)]), dict(
    title='Upper floor',
    rooms=rooms('''
        Bedroom 4     | 9.4 0 5 5        | bed
        Bath          | 14.4 0 3 2.2     | bath
        Hall          | 14.4 2.2 3 1.4   | hall
        Bath          | 14.4 3.6 3 5     | mbath
        Landing       | 17.4 0 1.2 3.6   | void
        Stair         | 18.6 0 4 2.4     | stair
        Closet        | 18.6 2.4 4 1.2   | closet
        Main bedroom  | 17.4 3.6 5.2 5   | main'''),
    opens=spans('v 17.4 2.3 3.5, v 18.6 0 2.4'),
    doors=[door('v', 14.4, 2.5, .9, swing=-1), door('h', 2.2, 16.4, .8, 'b', swing=-1), door('v', 17.4, 7.5, .85, 'b', -1), door('h', 3.6, 17.55, .9), door('h', 3.6, 20.2, 1.6, kind='slide')],
    windows=spans('h 0 10.6 13.2, v 9.4 1.4 3.6, h 0 15.2 16.4, h 8.6 15.1 16.7, v 22.6 5 7.4'),
    glass=spans('h 8.6 18.3 21.7'),
    stair=dict(at=(18.6, 0, 4, 2.4), run='h', land='b', up=False, down=True))]

HOMES['acacia'] = [dict(
    title='Ground floor',
    rooms=rooms('''
        Bath          | 0 0 3.2 4.8      | mbath
        Dressing      | 3.2 0 2.4 3.4    | dress
        Hall          | 3.2 3.4 2.4 1.4  | void
        Main bedroom  | 0 4.8 5.6 5.6    | main
        Entry         | 5.6 0 3 4.8      | entry
        Kitchen       | 8.6 0 6 4.8      | kitchen
        Living        | 5.6 4.8 5 5.6    | living
        Dining        | 10.6 4.8 4 5.6   | dining
        Pantry        | 14.6 0 2.4 3.4   | store
        Laundry       | 17 0 2.6 3.4     | laundry
        Bath          | 19.6 0 2.4 3.4   | bath
        Bath          | 22 0 2.4 3.4     | bath
        Bath          | 24.4 0 3.2 4.8   | bath
        Hall          | 14.6 3.4 9.8 1.4 | hall
        Bedroom 2     | 14.6 4.8 4.3 5.6 | bed
        Bedroom 3     | 18.9 4.8 4.3 5.6 | bed
        Bedroom 4     | 23.2 4.8 4.4 5.6 | bed'''),
    opens=spans('v 5.6 3.5 4.7, h 4.8 5.6 8.6, h 4.8 8.6 14.6, v 10.6 4.8 10.4, v 14.6 3.5 4.7'),
    doors=[door('h', 0, 6.5, 1.2, kind='entry'), door('h', 4.8, 4.2, .95, 'b'), door('v', 3.2, 2.2, .8, 'b'), door('h', 4.8, 1.1, .85, swing=-1), door('v', 14.6, 2.3, .8, 'b'),
           door('h', 3.4, 18.4, .8, 'b', swing=-1), door('h', 3.4, 20.9, .8, 'b', swing=-1), door('h', 3.4, 23.3, .8, 'b', swing=-1), door('h', 4.8, 15, .9), door('h', 4.8, 19.3, .9), door('h', 4.8, 23.4, .9),
           door('h', 4.8, 26.4, .8, 'b', swing=-1)],
    windows=spans('v 0 1.2 3, v 0 6.2 8.8, h 0 9.8 13.6, h 0 17.7 19, h 0 20.2 21.3, h 0 22.6 23.8, v 27.6 1.2 3, v 27.6 6.2 8.8'),
    glass=spans('h 10.4 .9 4.8, h 10.4 6.2 14, h 10.4 15.4 18.2, h 10.4 19.7 22.4, h 10.4 24 26.9'),
    kitchen=dict(runs=spans('h .13 8.9 14.4'), side=1, island=(9.8, 2.35, 3, 1), stools='S'),
    sofa=[(8.1, 7.8, 0)], table=[(12.7, 7.6, 90, 8)],
    deck=[(5.6, 10.4, 9, 3.2)], posts=[(5.9, 13.4), (8.7, 13.4), (11.5, 13.4), (14.3, 13.4)], trees=[(1.6, 14.4, 3.1), (24.6, 13.4, 1.6)], notes=[('Veranda', 10.1, 11.9)])]

HOMES['ridge'] = [dict(
    title='Ground floor',
    rooms=rooms('''
        Kitchen       | 0 0 5 4.2         | kitchen
        Dining        | 0 4.2 5 5.4       | dining
        Living        | 5 4.2 6.4 5.4     | living
        Entry         | 5 0 3 4.2         | entry
        WC            | 8 0 1.8 2.8       | wc
        Laundry       | 9.8 0 2.4 2.8     | laundry
        Bath          | 12.2 0 2.8 2.8    | bath
        Bath          | 15 0 2.8 2.8      | bath
        Linen         | 17.8 0 2.8 2.8    | store
        Hall          | 8 2.8 12.6 1.4    | hall
        Dressing      | 20.6 0 2.4 4.2    | dress
        Bath          | 23 0 2.6 4.2      | mbath
        Bedroom 2     | 11.4 4.2 4 5.4    | bed
        Bedroom 3     | 15.4 4.2 4 5.4    | bed
        Main bedroom  | 19.4 4.2 6.2 5.4  | main'''),
    opens=spans('h 4.2 0 5, v 5 4.2 9.6, h 4.2 5 8, v 8 2.9 4.1'),
    doors=[door('h', 0, 5.9, 1.2, kind='entry'), door('h', 2.8, 8.5, .75, swing=-1), door('h', 2.8, 11.1, .8, 'b', swing=-1), door('h', 2.8, 13.9, .8, 'b', swing=-1), door('h', 2.8, 16.7, .8, 'b', swing=-1),
           door('h', 2.8, 18.8, .8, swing=-1), door('h', 4.2, 11.8, .9), door('h', 4.2, 15.8, .9), door('h', 4.2, 19.6, .9), door('h', 4.2, 21.6, .85, swing=-1), door('v', 23, .9, .8)],
    windows=spans('h 0 1 4.2, v 0 5.4 8.4, h 0 8.5 9.3, h 0 10.4 11.6, h 0 13 14.2, h 0 15.8 17, v 25.6 1.2 3, v 25.6 5.8 8.2'),
    glass=spans('h 9.6 .7 4.4, h 9.6 5.7 10.8, h 9.6 12.1 14.8, h 9.6 16.1 18.8, h 9.6 20.2 24.8'),
    kitchen=dict(runs=spans('h .13 .13 4.8'), side=1, island=(1.1, 2.2, 2.8, .95), stools='S'),
    sofa=[(8.2, 7.0, 0)], table=[(2.4, 7.0, 90, 6)],
    deck=[(0, 9.6, 25.6, 2.8)], pool=[(5, 12.7, 17, 3)], posts=[(.4 + i * 4.96, 12) for i in range(6)], notes=[('Terrace', 12.8, 10.9), ('Pool', 13.5, 14.2)])]


# ---------------------------------------------------------------- geometry
def line(axis, at, a, b):
    return LineString([(a, at), (b, at)] if axis == 'h' else [(at, a), (at, b)])


def cut(axis, at, a, b, t=.4):
    return box(a, at - t, b, at + t) if axis == 'h' else box(at - t, a, at + t, b)


def across(plan, axis, at, a, b):
    m = (a + b) / 2
    pts = [(m, at - .06), (m, at + .06)] if axis == 'h' else [(at - .06, m), (at + .06, m)]
    return [next((r for r in plan['rooms'] if r['box'].contains(Point(p))), None) for p in pts]


def swing_box(d):
    w = d['b'] - d['a']
    lo, hi = (d['at'], d['at'] + w) if d['swing'] > 0 else (d['at'] - w, d['at'])
    return box(d['a'], lo, d['b'], hi) if d['axis'] == 'h' else box(lo, d['a'], hi, d['b'])


def check(key, plan):
    R = plan['rooms']
    faults = []
    say = lambda *m: faults.append(' '.join(map(str, (key, plan['title'], *m))))
    for i, a in enumerate(R):
        for b in R[i + 1:]:
            if a['box'].intersection(b['box']).area > 1e-6: say('rooms overlap', a['name'], b['name'])
    shell = unary_union([r['box'] for r in R])
    if shell.geom_type != 'Polygon' or shell.interiors: say('footprint has gaps')
    links = {i: set() for i in range(len(R))}
    index = {id(r): i for i, r in enumerate(R)}
    start = None
    for d in plan['doors']:
        p, q = across(plan, d['axis'], d['at'], d['a'], d['b'])
        if d['kind'] == 'entry':
            if (p is None) == (q is None): say('front door is not on an outside wall')
            start = index[id(p or q)]; continue
        if not p or not q: say('door leads outside', d); continue
        room = q if d['swing'] > 0 else p
        run = (room['x'], room['x'] + room['w']) if d['axis'] == 'h' else (room['y'], room['y'] + room['h'])
        other = p if room is q else q
        run2 = (other['x'], other['x'] + other['w']) if d['axis'] == 'h' else (other['y'], other['y'] + other['h'])
        if d['a'] < max(run[0], run2[0]) + .06 or d['b'] > min(run[1], run2[1]) - .06: say('door overruns the wall', p['name'], q['name'], d)
        if d['kind'] == 'door' and not room['box'].buffer(1e-6).contains(swing_box(d)): say('door cannot open', room['name'], d)
        links[index[id(p)]].add(index[id(q)]); links[index[id(q)]].add(index[id(p)])
    for o in plan['opens']:
        p, q = across(plan, *o)
        if not p or not q or p is q: say('opening is not between two rooms', o); continue
        links[index[id(p)]].add(index[id(q)]); links[index[id(q)]].add(index[id(p)])
    if start is None: start = next(i for i, r in enumerate(R) if r['kind'] == 'stair')
    seen, todo = {start}, [start]
    while todo:
        for j in links[todo.pop()] - seen: seen.add(j); todo.append(j)
    if len(seen) != len(R): say('no way into', [r['name'] for i, r in enumerate(R) if i not in seen])
    lit = set()
    for w in plan['windows'] + plan['glass']:
        p, q = across(plan, *w)
        if (p is None) == (q is None): say('window is not on an outside wall', w); continue
        r = p or q; lit.add(id(r)); run = (r['x'], r['x'] + r['w']) if w[0] == 'h' else (r['y'], r['y'] + r['h'])
        if r['kind'] not in ('living', 'dining') and (w[2] < run[0] + .15 or w[3] > run[1] - .15): say('window overruns', r['name'], w)
    for r in R:
        if r['kind'] in ('bed', 'main') and id(r) not in lit: say(r['name'], 'has no window')
        if r['kind'] in ('bed', 'main') and r['w'] * r['h'] < 12: say(r['name'], 'too small')
    assert not faults, '\n' + '\n'.join(faults)
    return shell


# ---------------------------------------------------------------- furniture, in wall coordinates (u along, v out)
rect = lambda x, y, w, h, r=0: f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}"' + (f' rx="{f(r)}"' if r else '') + '/>'
circ = lambda x, y, r: f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}"/>'
path = lambda d: f'<path d="{d}"/>'


def bed(w):
    s = .5
    return rect(0, .02, s - .05, .42) + rect(s, 0, w, 2.05, .05) + rect(s + .09, .1, w / 2 - .14, .4, .08) + rect(s + w / 2 + .05, .1, w / 2 - .14, .4, .08) \
        + path(f'M{f(s)} .72H{f(s + w)}M{f(s)} .95 {f(s + .5)} .72') + rect(s + w + .05, .02, s - .05, .42) + circ(.22, .23, .11) + circ(2 * s + w - .22, .23, .11)


def wardrobe(w):
    n = max(3, int(w / .14))
    return rect(0, 0, w, .6) + path('M0 .3H' + f(w)) + path(''.join(f'M{f((i + .5) * w / n)} .08l{f(.03 if i % 3 else -.04)} .44' for i in range(n)))


ITEMS = {
    'wc': (.42, .7, .5, lambda w: rect(.02, 0, .38, .19, .03) + f'<ellipse cx=".21" cy=".44" rx=".18" ry=".25"/>' + f'<ellipse cx=".21" cy=".45" rx=".12" ry=".18"/>'),
    'basin': (.6, .46, .6, lambda w: rect(0, 0, .6, .46, .03) + '<ellipse cx=".3" cy=".25" rx=".2" ry=".14"/>' + circ(.3, .08, .025)),
    'vanity': (1.1, .52, .65, lambda w: rect(0, 0, 1.1, .52) + '<ellipse cx=".55" cy=".28" rx=".24" ry=".16"/>' + circ(.55, .08, .025)),
    'double': (1.7, .54, .7, lambda w: rect(0, 0, 1.7, .54) + ''.join(f'<ellipse cx="{x}" cy=".29" rx=".24" ry=".16"/>' + circ(x, .08, .025) for x in (.45, 1.25))),
    'shower': (.95, 1.25, .45, lambda w: rect(0, 0, .95, 1.25) + path('M0 0 .95 1.25M.95 0 0 1.25') + circ(.475, .625, .06)),
    'tub': (1.75, .82, .5, lambda w: rect(0, 0, 1.75, .82) + rect(.09, .09, 1.57, .64, .28) + circ(.28, .41, .04)),
    'washer': (.62, .64, .6, lambda w: rect(0, 0, .62, .64) + circ(.31, .34, .2)),
    'dryer': (.62, .64, .6, lambda w: rect(0, 0, .62, .64) + circ(.31, .34, .2) + circ(.31, .34, .07)),
    'sink': (1.2, .6, .6, lambda w: rect(0, 0, 1.2, .6) + rect(.32, .12, .56, .36, .05) + circ(.6, .08, .025)),
    'desk': (1.6, 1.05, .5, lambda w: rect(0, 0, 1.6, .7) + rect(.55, .52, .5, .5, .12)),
    'shelves': (1.4, .38, .5, lambda w: rect(0, 0, 1.4, .38) + path('M.35 0V.38M.7 0V.38M1.05 0V.38')),
    'lounge': (2.4, .95, .8, lambda w: rect(0, 0, 2.4, .95, .1) + rect(.16, .24, 1.02, .66, .06) + rect(1.22, .24, 1.02, .66, .06)),
    'bed16': (2.6, 2.05, .55, lambda w: bed(1.6)), 'bed18': (2.8, 2.05, .6, lambda w: bed(1.8)), 'bed20': (3.0, 2.05, .6, lambda w: bed(2.0)),
    **{f'robe{int(n * 10)}': (n, .6, .6, wardrobe) for n in (3.2, 2.8, 2.4, 2.0, 1.8, 1.5, 1.2, 1.0)},
}
WANT = {
    'mbath': [['tub'], ['double', 'vanity'], ['shower'], ['wc']], 'bath': [['shower'], ['wc'], ['vanity', 'basin']], 'wc': [['wc'], ['basin']],
    'dress': [['robe28', 'robe24', 'robe20', 'robe18', 'robe15'], ['robe20', 'robe18', 'robe15', 'robe12', 'robe10', None]],
    'main': [['bed20', 'bed18']], 'bed': [['bed18', 'bed16'], ['robe24', 'robe20', 'robe18', 'robe15', 'robe12']],
    'laundry': [['washer'], ['dryer'], ['sink']], 'store': [['shelves', None]], 'study': [['desk'], ['shelves', None]], 'media': [['lounge']], 'closet': [],
}
TALL = lambda n: n.startswith(('robe', 'shelves', 'shower'))


def furnish(plan, room):
    """Stand each item against a wall, clear of doors, openings, glass and each other."""
    if room['kind'] not in WANT: return []
    x0, y0, x1, y1 = room['box'].buffer(-.09, join_style=2).bounds
    block, glazed = [], []
    for d in plan['doors']:
        if room['box'].buffer(.05).intersects(line(d['axis'], d['at'], d['a'], d['b'])) and room in across(plan, d['axis'], d['at'], d['a'], d['b']):
            inside = room is across(plan, d['axis'], d['at'], d['a'], d['b'])[1 if d['swing'] > 0 else 0]
            block.append(swing_box(d).buffer(.04) if inside and d['kind'] == 'door' else cut(d['axis'], d['at'], d['a'], d['b'], .75))
    for o in plan['opens']: block.append(cut(*o, .7))
    for w in plan['windows'] + plan['glass']: glazed.append((w, cut(*w, .3)))
    full = [cut(*w, .7) for w in plan['glass']]
    ideal = {'bed': 'WENS', 'main': 'WENS'}.get(room['kind'], 'NWES')

    def options(name):
        w, d, front, _ = ITEMS[name]
        out = []
        for side in ideal:
            lo, hi = (x0, x1) if side in 'NS' else (y0, y1)
            if hi - lo < w: continue
            n = max(1, int((hi - lo - w) / .1))
            for i in range(n + 1):
                a = lo + (hi - lo - w) * i / n
                def rr(v0, v1):
                    if side == 'N': return box(a, y0 + v0, a + w, y0 + v1)
                    if side == 'S': return box(a, y1 - v1, a + w, y1 - v0)
                    if side == 'W': return box(x0 + v0, a, x0 + v1, a + w)
                    return box(x1 - v1, a, x1 - v0, a + w)
                body, clear = rr(0, d), rr(d, d + front)
                if not room['box'].contains(clear) or any(body.intersects(b) for b in block + full): continue
                if (TALL(name) or name.startswith('bed')) and any(body.intersects(g) for _, g in glazed) : continue
                slack = abs(a + w / 2 - (lo + hi) / 2)
                rank = slack if name.startswith(('bed', 'desk', 'lounge', 'double', 'vanity')) else min(a - lo, hi - a - w)
                pos = {'N': (a, y0, 0), 'S': (a + w, y1, 180), 'W': (x0, a + w, -90), 'E': (x1, a, 90)}[side]
                out.append((round(rank, 2) + ideal.index(side) * .35, body, clear, name, pos))
        return sorted(out, key=lambda o: o[0])

    def place(k, done):
        if k == len(WANT[room['kind']]): return done
        for name in WANT[room['kind']][k]:
            if name is None: return place(k + 1, done)
            near = next((p[1].centroid for p in done if p[3] == 'washer'), None) if name == 'dryer' else None
            for o in sorted(options(name), key=lambda o: o[1].centroid.distance(near)) if near else options(name):
                if any(o[1].buffer(.03).intersects(p[1]) or o[2].intersects(p[1]) or o[1].intersects(p[2]) for p in done): continue
                r = place(k + 1, done + [o])
                if r is not None: return r
        return None
    got = place(0, [])
    assert got is not None, (plan['title'], room['name'], room['x'], 'cannot be furnished')
    return got


def sofa():      # 3.4 x 2.6, back to the north
    return rect(-1.7, -1.3, 2.6, .92, .08) + rect(-1.7, -1.3, .92, 2.3, .08) + path('M-1.7-1.08H.9M-1.48-1.3V1') + rect(-.72, -1.06, .78, .64, .06) + rect(.08, -1.06, .78, .64, .06) + rect(-1.46, -.36, .64, .62, .06) + rect(-1.46, .3, .64, .62, .06) \
        + rect(-.45, -.1, 1.2, .7, .04) + f'<g transform="translate(1.35 .35) rotate(82)">{rect(-.38, -.38, .76, .76, .1)}{rect(-.26, -.2, .52, .54, .05)}</g>'


def table(n):
    long = n // 2 - 1; L = .72 * long + .5
    s = rect(-L / 2, -.5, L, 1, .03)
    for i in range(long):
        x = -L / 2 + .25 + .72 * (i + .5)
        for y in (-.86, .44): s += rect(x - .22, y, .44, .42, .07)
    return s + rect(-L / 2 - .36, -.22, .42, .44, .07) + rect(L / 2 - .06, -.22, .42, .44, .07), L


def stairs(s):
    x, y, w, h = s['at']; run = s['run']; L, W = (w, h) if run == 'h' else (h, w)
    # local: flights run along u from the open end (0) to the half landing (L)
    m, land = .08, 1.15; mid = W / 2; n = 9; a0, a1 = .35, L - land
    g = ''.join(f'M{f(a0 + (a1 - a0) * i / n)} {f(m)}V{f(W - m)}' for i in range(n + 1)) + f'M{f(a0)} {f(mid - .05)}H{f(a1)}M{f(a0)} {f(mid + .05)}H{f(a1)}'
    first, last = (W * .75, W * .25) if s['up'] else (W * .25, W * .75)
    arrow = f'M{f(a0 + .15)} {f(first)}H{f(L - land / 2)}V{f(last)}H{f(a0 + .1)}m.24-.12-.24 .12 .24 .12'
    body = path(g) + f'<g class="way-up">{path(arrow)}{circ(a0 + .15, first, .06)}</g>'
    # open end: land 'b' means the half landing is at the far (max) end
    if run == 'h': t = f'translate({f(x)} {f(y)})' if s['land'] == 'b' else f'translate({f(x + w)} {f(y + h)}) rotate(180)'
    else: t = f'translate({f(x + w)} {f(y)}) rotate(90)' if s['land'] == 'b' else f'translate({f(x)} {f(y + h)}) rotate(-90)'
    place = {('h', 'b'): lambda u, v: (x - u, y + v), ('h', 'a'): lambda u, v: (x + w + u, y + h - v), ('v', 'b'): lambda u, v: (x + w - v, y - u), ('v', 'a'): lambda u, v: (x + v, y + h + u)}[run, s['land']]
    words = [(t2, *place(.42, W * k)) for t2, on, k in (('Up', s['up'], .75), ('Down', s['down'], .25)) if on]
    return f'<g transform="{t}">{body}</g>', words


def canopy(cx, cy, r, seed):
    n, pts = 13, []
    for i in range(n):
        a = i / n * math.tau; k = r * (.93 + .07 * math.sin(3 * a + seed) + .04 * math.sin(7 * a + 2 * seed))
        pts.append((cx + k * math.cos(a), cy + k * math.sin(a)))
    ring = f'M{f(pts[0][0])} {f(pts[0][1])}' + ''.join(f'A{f(r * .3)} {f(r * .3)} 0 0 1 {f(x)} {f(y)}' for x, y in pts[1:] + pts[:1])
    limbs = ''.join(f'M{f(cx)} {f(cy)}L{f(cx + r * .62 * math.cos(a))} {f(cy + r * .62 * math.sin(a))}' for a in [seed + i * math.tau / 7 for i in range(7)])
    return f'<g class="tree">{path(ring)}{path(limbs)}{circ(cx, cy, .13)}</g>'


def poly(geom):
    d = ''
    for g in (geom.geoms if hasattr(geom, 'geoms') else [geom]):
        if g.is_empty or g.geom_type != 'Polygon': continue
        for ring in [g.exterior, *g.interiors]: d += 'M' + 'L'.join(f'{f(x)} {f(y)}' for x, y in list(ring.coords)[:-1]) + 'Z'
    return d


def draw(key, plan, shell, size, offset):
    R = plan['rooms']; taken = {id(r): [] for r in R}
    outer = shell.boundary.buffer(EXT / 2, join_style=2)
    inner = unary_union([r['box'].boundary.buffer(INT / 2, join_style=2) for r in R])
    gaps = [cut(d['axis'], d['at'], d['a'], d['b'], .3) for d in plan['doors']] + [cut(*w, .3) for w in plan['windows'] + plan['glass']]
    lanes = []
    for axis, at, a, b in plan['opens']:
        # keep full wall ends where an opening stops short of a corner
        lanes.append(cut(axis, at, a + .065, b - .065, .09))
    walls = unary_union([outer, inner.difference(unary_union(lanes)) if lanes else inner]).difference(unary_union(gaps))
    walls = unary_union([g for g in (walls.geoms if hasattr(walls, 'geoms') else [walls]) if g.area > .02])
    out = []
    ground = ''
    for x, y, w, h in plan.get('deck', []):
        lines = ''
        for i in range(1, int(h / .6) + 1):
            v = y + i * .6
            if v >= y + h - .05: continue
            gap = next(((nx, len(n) * size * .3 + .25) for n, nx, ny in plan.get('notes', []) if x < nx < x + w and abs(ny - v) < size * .62), None)
            lines += f'M{f(x)} {f(v)}H{f(gap[0] - gap[1])}M{f(gap[0] + gap[1])} {f(v)}H{f(x + w)}' if gap else f'M{f(x)} {f(v)}h{f(w)}'
        ground += f'<g class="deck">{rect(x, y, w, h)}{path(lines)}</g>'
    for x, y, w, h in plan.get('pool', []):
        ground += f'<g class="water">{rect(x - .35, y - .35, w + .7, h + .7)}<rect class="fill" x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}"/>{path("".join(f"M{f(x + w - .35 * (i + 1))} {f(y)}v1.6" for i in range(4)) + f"M{f(x + w - 1.4)} {f(y + 1.6)}h1.4")}</g>'
    if 'path' in plan:
        x, y, w, h = plan['path']; ground += '<g class="deck">' + ''.join(rect(x, y + i * .7, w, .55) for i in range(int(h / .7))) + '</g>'
    if 'steps' in plan:
        x, y, w, h = plan['steps']; ground += '<g class="deck">' + ''.join(rect(x + i * .4, y, .4, h) for i in range(int(w / .4))) + '</g>'
    ground += ''.join(canopy(*t, i * 1.7 + len(key)) for i, t in enumerate(plan.get('trees', [])))
    ground += '<g class="post">' + ''.join(rect(x - .17, y - .17, .34, .34) for x, y in plan.get('posts', [])) + '</g>' if plan.get('posts') else ''
    out.append(ground)
    fit = ''
    for r in R:
        for _, body, clear, name, (x, y, a) in furnish(plan, r):
            fit += f'<g transform="translate({f(x)} {f(y)})' + (f' rotate({a})' if a else '') + f'">{ITEMS[name][3](ITEMS[name][0])}</g>'
            taken[id(r)].append(body)
        if r['kind'] == 'closet': fit += f'<g transform="translate({f(r["x"] + .1)} {f(r["y"] + .1)})">{wardrobe(r["w"] - .2)}</g>'; taken[id(r)].append(r['box'])
    room_at = lambda x, y: next(r for r in R if r['box'].contains(Point(x, y)))
    if 'kitchen' in plan:
        k = plan['kitchen']
        for _, at, a, b in k['runs']:
            s = k['side']; y = at if s > 0 else at - .62; mid = (a + b) / 2
            fit += rect(a, y, b - a, .62) + rect(a, y, .72, .62) + path(f'M{f(a)} {f(y)}l.72 .62') + rect(mid - .4, y + .12, .8, .4, .05) + circ(mid, y + (.07 if s > 0 else .55), .025)
            hx = b - 1.5; fit += rect(hx, y + .05, .76, .52) + ''.join(circ(hx + dx, y + dy, .09) for dx in (.2, .56) for dy in (.19, .43))
            taken[id(room_at(mid, y + .3))].append(box(a, y, b, y + .62))
        x, y, w, h = k['island']; fit += rect(x, y, w, h)
        for i in range(4): fit += circ(x + w * (i + .5) / 4, y + h + .27 if k['stools'] == 'S' else y - .27, .17)
        taken[id(room_at(x + w / 2, y + h / 2))].append(box(x, y - (.5 if k['stools'] == 'N' else 0), x + w, y + h + (.5 if k['stools'] == 'S' else 0)))
    for x, y, a in plan.get('sofa', []):
        fit += f'<g transform="translate({f(x)} {f(y)})">{sofa()}</g>'; b = box(x - 1.7, y - 1.3, x + 1.75, y + 1.0); r = room_at(x, y)
        assert r['box'].contains(b), (key, 'sofa leaves the living room'); taken[id(r)].append(b)
    for x, y, a, n in plan.get('table', []):
        s, L = table(n); fit += f'<g transform="translate({f(x)} {f(y)}) rotate({a})">{s}</g>'
        hw, hh = (L / 2 + .36, .86) if a == 0 else (.86, L / 2 + .36); b = box(x - hw, y - hh, x + hw, y + hh); r = room_at(x, y)
        assert r['box'].contains(b), (key, 'table leaves the dining room'); taken[id(r)].append(b)
    words = []
    if 'stair' in plan:
        s, words = stairs(plan['stair']); fit += s
        for _, x, y in words: taken[id(room_at(x, y))].append(box(x - .45, y - .25, x + .45, y + .25))
    out.append(f'<g class="fit">{fit}</g>')
    out.append(f'<path class="wall" d="{poly(walls)}"/>')
    leaf = ''
    for d in plan['doors']:
        w = d['b'] - d['a']; h = d['a'] if d['hinge'] == 'a' else d['b']; o = d['b'] if d['hinge'] == 'a' else d['a']; s = d['swing']
        if d['kind'] == 'slide':
            leaf += path(f'M{f(d["a"])} {f(d["at"] - .03)}h{f(w * .54)}M{f(d["b"])} {f(d["at"] + .03)}h{f(-w * .54)}'); continue
        P = (lambda u, v: f'{f(u)} {f(v)}') if d['axis'] == 'h' else (lambda u, v: f'{f(v)} {f(u)}')
        sweep = int((d['hinge'] == 'a') != (s > 0)) if d['axis'] == 'h' else int((d['hinge'] == 'a') == (s > 0))
        leaf += path(f'M{P(h, d["at"])}L{P(h, d["at"] + s * w)}A{f(w)} {f(w)} 0 0 {sweep} {P(o, d["at"])}')
    for axis, at, a, b in plan['windows']:
        P = (lambda u, v: f'{f(u)} {f(v)}') if axis == 'h' else (lambda u, v: f'{f(v)} {f(u)}'); t = EXT / 2
        leaf += path(f'M{P(a, at - t)}L{P(b, at - t)}M{P(a, at)}L{P(b, at)}M{P(a, at + t)}L{P(b, at + t)}')
    for axis, at, a, b in plan['glass']:
        n = max(2, round((b - a) / 1.5)); w = (b - a) / n
        leaf += path(f'M{f(a)} {f(at - .13)}H{f(b)}M{f(a)} {f(at + .13)}H{f(b)}' + ''.join(f'M{f(a + i * w - (.05 if i else 0))} {f(at + (.045 if i % 2 else -.045))}h{f(w + (.1 if 0 < i < n - 1 else .05))}' for i in range(n)))
    out.append(f'<g class="leaf">{leaf}</g>')

    # Names go in clear floor, as near the middle of the room as the furniture allows.
    names, keys, listing = [], [], []
    skip = ('stair', 'void')
    for r in R:
        if r['kind'] in skip: continue
        walls_open = [o for o in plan['opens'] if r in across(plan, *o)]
        blocks = taken[id(r)] + [swing_box(d) for d in plan['doors'] if d['kind'] != 'slide' and swing_box(d).intersection(r['box']).area > .01]
        dims = f'{r["w"]:.1f} × {r["h"]:.1f}'; big = r['kind'] in ('bed', 'main', 'living', 'dining', 'kitchen', 'study', 'media')
        cx, cy = r['x'] + r['w'] / 2, r['y'] + r['h'] / 2
        def seat(w, h, gap=0, wall=.14):
            best = None; inner_box = r['box'].buffer(-wall, join_style=2)
            near = [t.buffer(gap, join_style=2) for t in blocks] if gap else blocks
            for i in range(int(r['w'] / .1) + 1):
                for j in range(int(r['h'] / .1) + 1):
                    x, y = r['x'] + i * .1, r['y'] + j * .1; b = box(x - w / 2, y - h / 2, x + w / 2, y + h / 2)
                    if inner_box.contains(b) and not any(b.intersects(t) for t in near):
                        q = (x - cx) ** 2 + (y - cy) ** 2
                        if best is None or q < best[0]: best = (q, x, y)
            return best
        wide = lambda t, s: len(t) * s * .53 + .1
        chosen = None
        if r['kind'] != 'closet':
            tries = [(s, two, roomy) for roomy in (True, False) for s, two in ((size, big), (size * .88, big))] + [(size * .86, False, False), (size * .74, False, False)]
            for s, two, roomy in tries:
                need = max(wide(r['name'], s), wide(dims, s * .86) if two else 0), s * (2.25 if two else 1.15)
                hit = seat(*need, .12, .3) or seat(*need, .07, .2) if roomy else seat(*need, .04) or seat(*need)
                if hit: chosen = (s, two, hit); break
            assert chosen or r['kind'] in ('hall', 'entry', 'store', 'wc'), (key, plan['title'], r['name'], r['x'], 'has no room for its name')
        if chosen:
            s, two, (_, x, y) = chosen
            names.append(f'<text x="{f(x)}" y="{f(y - (.2 * s if two else -.35 * s))}" font-size="{f(s)}">{r["name"]}' + (f'<tspan class="dim" x="{f(x)}" dy="{f(s * 1.08)}" font-size="{f(s * .86)}">{dims}</tspan>' if two else '') + '</text>')
        if r['kind'] in ('hall', 'closet'): continue
        listing.append((r['name'], dims if big else ''))
        n = len(listing) + offset; box_n = seat(1.0, 1.0) or seat(.7, .7)
        keys.append((n, *(box_n[1:] if box_n else (cx, cy))))
    for n, x, y in plan.get('notes', []): names.append(f'<text class="out" x="{f(x)}" y="{f(y + size * .35)}" font-size="{f(size)}">{n}</text>')
    for t, x, y in words: names.append(f'<text class="small" x="{f(x)}" y="{f(y + size * .28)}" font-size="{f(size * .78)}">{t}</text>')
    return ''.join(out), ''.join(names), keys, listing


def extent(plan, shell):
    b = [shell.buffer(EXT / 2, join_style=2)] + [box(x, y, x + w, y + h) for x, y, w, h in plan.get('deck', [])] + [box(x - .4, y - .4, x + w + .4, y + h + .4) for x, y, w, h in plan.get('pool', [])] \
        + [Point(x, y).buffer(r * 1.12) for x, y, r in plan.get('trees', [])] + ([box(plan['path'][0], plan['path'][1], plan['path'][0] + plan['path'][2], plan['path'][1] + plan['path'][3])] if 'path' in plan else []) \
        + ([box(plan['steps'][0], plan['steps'][1], plan['steps'][0] + plan['steps'][2], plan['steps'][1] + plan['steps'][3])] if 'steps' in plan else [])
    return unary_union(b).bounds


def measure(shell, x0, y0, size):
    """Overall width above and depth at the left, with ticks at the wall faces."""
    a, b, c, d = shell.buffer(EXT / 2, join_style=2).bounds
    y, x = y0 - .75, x0 - .75
    lines = f'M{f(a)} {f(y)}H{f(c)}M{f(a - .15)} {f(y + .15)}l.3-.3M{f(c - .15)} {f(y + .15)}l.3-.3M{f(a)} {f(y - .3)}v.6M{f(c)} {f(y - .3)}v.6'
    lines += f'M{f(x)} {f(b)}V{f(d)}M{f(x - .15)} {f(b + .15)}l.3-.3M{f(x - .15)} {f(d + .15)}l.3-.3M{f(x - .3)} {f(b)}h.6M{f(x - .3)} {f(d)}h.6'
    s = size * .86; mx, my = (a + c) / 2, (b + d) / 2
    return f'<g class="leaf">{path(lines)}</g>', f'<text x="{f(mx)}" y="{f(y - .22)}" font-size="{f(s)}">{c - a:.1f} m</text><text transform="translate({f(x - .22)} {f(my)}) rotate(-90)" font-size="{f(s)}">{d - b:.1f} m</text>'


def build():
    OUT.mkdir(exist_ok=True); report = {}
    import sys
    used = {h.get('floor_plan', '').partition(':')[2]: h.get('bedrooms')
            for h in json.loads((ROOT / 'site.json').read_text(encoding='utf-8'))['homes']
            if h.get('floor_plan', '').startswith(('plan:', 'sample:'))}
    mine = {h.get('floor_plan', '')[5:] for h in json.loads((ROOT / 'site.json').read_text(encoding='utf-8'))['homes'] if h.get('floor_plan', '').startswith('plan:')}
    missing = mine - set(HOMES)
    if missing: sys.exit('No plan in tools/plans.py called ' + ', '.join(sorted(missing)))
    wanted = list(HOMES) if '--all' in sys.argv else sorted(mine)
    if not wanted: print('No home uses "plan:" yet, so nothing to draw.')
    for key, floors in HOMES.items():
        if key not in wanted: continue
        shells = [check(key, p) for p in floors]
        area = sum(s.area for s in shells)
        n = sum(r['kind'] in ('bed', 'main') for p in floors for r in p['rooms']); assert used.get(key) in (None, n), f'{key}: site.json says {used.get(key)} bedrooms, the plan has {n}'
        ext = [extent(p, s) for p, s in zip(floors, shells)]
        if len(floors) == 2:      # same drawing height, so the storeys line up side by side
            lo, hi = min(e[1] for e in ext), max(e[3] for e in ext); ext = [(e[0], lo, e[2], hi) for e in ext]
        total = sum(e[2] - e[0] + 2.2 for e in ext[:2])
        size = max(.34, min(.5, 13.2 * total / 1350))        # about 13 px on a 1440 screen
        parts, offset = [], 0
        for p, s, e, own in zip(floors, shells, ext, [extent(p, s) for p, s in zip(floors, shells)]):
            art, names, keys, listing = draw(key, p, s, size, offset)
            rule, nums = measure(s, e[0], e[1], size)
            x, y, w, h = e[0] - 1.75, e[1] - 1.75, e[2] - e[0] + 2.0, e[3] - e[1] + 2.0
            label = f'{p["title"]}, {len([r for r in p["rooms"] if r["kind"] in ("bed", "main")])} bedrooms' if any(r['kind'] in ('bed', 'main') for r in p['rooms']) else p['title']
            parts.append(dict(title=p['title'], grow=round(w, 3), svg=f'<svg class="plan wide" role="img" aria-label="{label}" viewBox="{f(x)} {f(y)} {f(w)} {f(h)}">{art}{rule}<g class="names">{names}{nums}</g></svg>', area=round(s.area)))
            # Phones: numbered rooms and a list. Long single-storey houses are turned to stand upright.
            turn = len(floors) == 1; ex, ey, eX, eY = own; pad = .3
            if turn:
                T = lambda px, py: (-py, px); vb = (-eY - pad, ex - pad, eY - ey + 2 * pad, eX - ex + 2 * pad); g = f'<g transform="rotate(90)">{art}</g>'
            else:
                T = lambda px, py: (px, py); vb = (ex - pad, ey - pad, eX - ex + 2 * pad, eY - ey + 2 * pad); g = art
            fs = 12.5 * vb[2] / 348
            marks = ''.join(f'<text x="{f(T(a, b)[0])}" y="{f(T(a, b)[1] + fs * .36)}" font-size="{f(fs)}">{i}</text>' for i, a, b in keys)
            parts[-1]['phone'] = f'<svg class="plan tall" role="img" aria-label="{label}" viewBox="{" ".join(map(f, vb))}">{g}<g class="names">{marks}</g></svg>'
            parts[-1]['rooms'] = [(offset + i + 1, a, b) for i, (a, b) in enumerate(listing)]
            offset += len(listing)
        (OUT / f'{key}.json').write_text(json.dumps(dict(area=round(area), floors=parts), ensure_ascii=False))
        report[key] = (round(area), len(floors), n, round(size, 2), (OUT / f'{key}.json').stat().st_size // 1024)
    for k, v in report.items(): print(k, 'sqm %s, floors %s, bedrooms %s, label %s m, %s KB' % v)


if __name__ == '__main__': build()
