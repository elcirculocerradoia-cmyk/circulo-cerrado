"""Sets: street, shop, room, space. Each is built around a stage at the origin with the open side toward +z (the
camera side). A set returns its objects, named spots, practical lights and a foreground kit.

Spots are [x, z] positions a storyboard can use instead of numbers ("at": "counter")."""
import math

import numpy as np

from . import props as P
from .deferred import rbox
from .mesh import Mesh, Obj, T, box, hexc, merge, plane, sphere, to_lin

WARM = to_lin(hexc('#ffc27a'))
COOL = to_lin(hexc('#9fd0ff'))
PINK = to_lin(hexc('#ff5aa0'))


def _ground(col, mat, size=150, z0=80, z1=-200):
    return Obj(plane([(-size, 0, z0), (size, 0, z0), (size, 0, z1), (-size, 0, z1)], col), layer=0, mat=mat)


def _strip(z0, z1, col, mat, x0=-150, x1=150, y=0.004):
    return Obj(plane([(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)], col), layer=1, mat=mat)


# ---------------------------------------------------------------------------------------------------- street
def street(mood, args):
    night = mood.windows_lit
    rnd = np.random.RandomState(11)
    objs = [_ground('#4f8f2c', 'grass')]
    flat = [_strip(-4.2, -2.0, '#b8b3a8', 'concrete'), _strip(-13.2, -11.0, '#b8b3a8', 'concrete'),
            _strip(-11.0, -4.2, '#33353b', 'asphalt', y=0.003)]
    for xx in np.arange(-80, 80, 4.0):
        flat.append(_strip(-7.68, -7.52, '#f1c232', 'paint', xx, xx + 1.8, 0.006))
    objs.append(merge(flat, layer=1))
    curbs = []
    for zc in (-4.2, -11.0):
        for xx in np.arange(-48, 48, 4.0):
            curbs.append(Obj(box(4.0, 0.14, 0.26, '#d2cec4', y0=True), T(xx + 2, 0, zc), mat='concrete'))
    objs.append(merge(curbs, mat='concrete'))
    kinds = ['blue', 'brick', 'cream', 'green', 'red', 'brick', 'blue']
    roofs = ['#4a4f5c', '#5a3a2c', '#6b3a2c', '#4a4f5c', '#5a3a2c', '#3f4452', '#6b3a2c']
    for i, hx in enumerate(range(-33, 34, 11)):
        objs += P.house(hx, -22.5, kinds[i % 7], roof=roofs[i], door=['#283f8a', '#8a2830', '#2f6b4a'][i % 3],
                        lit=night and i % 2 == 0)
        objs += P.fence(hx - 4.6, hx + 4.6, -13.8)
        objs += P.tree(hx + 5.4, -16.5, s=rnd.uniform(0.9, 1.2), seed=20 + i)
        objs += P.bush(hx - 3.2, -18.5, 0.7, seed=40 + i)
        objs += P.bush(hx + 2.6, -18.6, 0.6, seed=60 + i)
    for i, hx in enumerate(range(-40, 41, 13)):
        objs += P.house(hx + 4, -42, kinds[(i + 3) % 7], roof=roofs[(i + 2) % 7], lit=night and i % 3 == 1)
        objs += P.tree(hx - 1.5, -34, 1.3, seed=120 + i)
    for i, hx in enumerate((-90, -35, 25, 80)):
        objs.append(Obj(sphere(38, '#5f9a48', nu=12, nv=6, jitter=0.12, seed=200 + i, squash=0.35), T(hx, -6, -120),
                        mat='grass', shadow=False, layer=-1))
    objs += P.hydrant(2.6, -2.6) + P.mailbox(-3.4, -2.4) + P.street_lamp(-6.5, -3.0) + P.street_lamp(7.5, -3.0)
    objs += P.bench(4.2, -1.3, 0.0) + P.car(-1.5, -9.2, math.pi / 2, '#c8392f') + P.trash_bin(5.8, -2.6)
    for i, (rx, rz, rs) in enumerate(((4.6, 1.6, 0.24), (-5.2, 2.2, 0.3))):
        objs += P.rock(rx, rz, rs, seed=300 + i)
    for i, (fx, fz) in enumerate(((5.4, 0.4), (-4.8, 0.0), (-6.0, 1.4))):
        objs += P.flowers(fx, fz, 7, seed=400 + i)
    objs += P.bunting(-6.5, -3.0, 7.5, -3.0, 4.1, 0.8, 19) + P.bunting(-16, -13.0, 16, -13.4, 5.2, 1.0, 34)
    if args.get('sign'):
        objs += P.sign(-1.8, -2.9, args['sign'])
    lights = [((-6.5, 4.05, -3.0), WARM, 2.2, 9.0), ((7.5, 4.05, -3.0), WARM, 2.2, 9.0)]
    if night:
        lights += [((-33 + 22 * k, 2.5, -18.5), WARM, 1.2, 6.0) for k in range(4)]
    return dict(objs=objs, spots=SPOTS['street'], lights=lights, interior=False, fg='garden')


# ---------------------------------------------------------------------------------------------------- shop
def shop(mood, args):
    wall = args.get('wall', '#e8d8c0')
    objs = [_ground('#d8d2c6', 'tile', size=40, z0=20, z1=-40)]
    W, D, Hh = 7.0, 5.5, 3.6        # half width, back wall z, ceiling height
    objs += [Obj(box(2 * W, Hh, 0.3, wall, y0=True), T(0, 0, -D - 0.15), mat='wall', shadow=False,
                 decals={'front': [P.dec(-W, -Hh / 2, W, -Hh / 2 + 0.25, '#8a6a4a', 'wood')]}),
             Obj(box(0.3, Hh, 2 * D + 8, wall, y0=True), T(-W - 0.15, 0, 0), mat='wall', shadow=False),
             Obj(box(0.3, Hh, 2 * D + 8, wall, y0=True), T(W + 0.15, 0, 0), mat='wall', shadow=False),
             Obj(box(2 * W + 0.6, 0.3, 2 * D + 8, '#e8e4dc', y0=True), T(0, Hh, 0), mat='unlit', shadow=False)]
    objs.append(_front(W, Hh, D + 4, wall))
    for i, x in enumerate((-4.6, -1.6, 1.4)):
        objs += P.shelf_unit(x, -D + 0.3, 0.0, w=2.6, seed=i)
    objs += P.shelf_unit(-W + 0.3, -1.8, math.pi / 2, w=3.0, seed=7)
    objs += P.shelf_unit(-1.6, -1.6, 0.0, w=2.2, h=1.4, seed=9) + P.shelf_unit(-1.6, -2.2, math.pi, w=2.2, h=1.4, seed=10)
    objs += P.counter(3.6, -1.4, 0.0) + P.register(3.3, -1.4, 0.0)
    objs += P.fridge(W - 0.4, -3.2, -math.pi / 2) + P.fridge(W - 0.4, -2.0, -math.pi / 2)
    objs += P.crate(1.0, 0.4, 0.2, '#e04a2a', 1) + P.crate(1.7, 0.5, -0.1, '#f0b42a', 2) + P.crate(-3.4, 0.6, 0.1, '#3aa55a', 3)
    sign_w = args.get('sign', 'ABIERTO')
    objs += P.neon(2.8, 2.6, -D + 0.02, sign_w, col='#ff4f9a', size=0.32)
    objs += P.price_tag(-4.6, 1.2, -D + 0.6, args.get('tag', '$2.99')) + P.price_tag(1.4, 0.7, -D + 0.6, '$1')
    for x in (-4.0, 0.0, 4.0):
        for z in (-3.5, -0.5):
            objs += P.ceiling_light(x, Hh - 0.05, z)
    objs += P.plant(-W + 0.6, 1.6, seed=3)
    lights = [((x, Hh - 0.4, z), to_lin(hexc('#fff1d6')), 1.1, 6.0) for x in (-4.0, 0.0, 4.0) for z in (-3.0,)]
    lights += [((2.8, 2.6, -D + 0.6), PINK, 1.0, 3.5), ((W - 1.0, 1.2, -2.6), COOL, 0.9, 3.0)]
    return dict(objs=objs, spots=SPOTS['shop'], lights=lights, interior=True, fg='shop')


# ---------------------------------------------------------------------------------------------------- room
def room(mood, args):
    wall = args.get('wall', '#9fb4c8')
    night = mood.name == 'night'
    objs = [_ground('#b08a62', 'planks', size=30, z0=15, z1=-30)]
    W, D, Hh = 4.2, 3.2, 3.0
    win_col, win_mat = ('#20305a', 'glass') if night else ('#9fc8f0', 'glow')
    back = [P.dec(-1.0, -0.2, 1.0, 1.0, '#f1efe8'), P.dec(-0.9, -0.1, 0.9, 0.9, win_col, win_mat),
            P.dec(-0.03, -0.1, 0.03, 0.9, '#f1efe8'), P.dec(-0.9, 0.37, 0.9, 0.43, '#f1efe8'),
            P.dec(-W, -Hh / 2, W, -Hh / 2 + 0.15, '#f2efe8')]
    back = [(p[0] + np.array([0.6, 0.2]) if not isinstance(p[0], dict) else p[0], p[1], p[2], p[3]) for p in back]
    poster = [(pp[0] + np.array([-2.3, 0.3]) if not isinstance(pp[0], dict) else dict(pp[0], x=-2.3, y=0.65), pp[1], pp[2],
               pp[3]) for pp in P.poster(args.get('poster', 'ESPACIO'), '#2a3a6a')]
    objs += [Obj(box(2 * W, Hh, 0.3, wall, y0=True), T(0, 0, -D - 0.15), mat='wall', shadow=False,
                 decals={'front': back + poster}),
             Obj(box(0.3, Hh, 2 * D + 7.4, wall, y0=True), T(-W - 0.15, 0, 0), mat='wall', shadow=False),
             Obj(box(0.3, Hh, 2 * D + 7.4, wall, y0=True), T(W + 0.15, 0, 0), mat='wall', shadow=False),
             Obj(box(2 * W + 0.6, 0.3, 2 * D + 7.4, '#5a6070' if night else '#d8d4cc', y0=True), T(0, Hh, 0), mat='unlit',
                 shadow=False)]
    objs.append(_front(W, Hh, D + 3.7, wall))
    objs += P.bed(-2.6, -1.9, 0.0, args.get('blanket', '#3a6ab0'))
    objs += P.desk(2.4, -D + 0.45, 0.0) + P.chair(2.4, -2.0, math.pi) + P.desk_lamp(3.0, 0.775, -D + 0.4)
    objs += P.bookshelf(W - 0.25, -0.6, -math.pi / 2, seed=4) + P.plant(-W + 0.45, 0.8, seed=5, s=1.2)
    objs += P.rug(0.0, -0.2, 2.6, 1.8, '#8a3a4a') + P.wardrobe(-W + 0.35, -0.6, math.pi / 2)
    lights = [((3.0, 1.15, -D + 0.5), WARM, 1.4, 3.5), ((2.4, 1.05, -D + 0.6), COOL, 0.8, 2.6),
              ((0.0, Hh - 0.2, 0.0), to_lin(hexc('#ffe8c8')), 0.6 if night else 0.3, 7.0)]
    return dict(objs=objs, spots=SPOTS['room'], lights=lights, interior=True, fg='room')


# ---------------------------------------------------------------------------------------------------- space
def space(mood, args):
    objs = [_ground('#6e6878', 'dust')]
    objs += P.crater(-3.5, -4.0, 2.2) + P.crater(4.5, -9.0, 3.0) + P.crater(-8.0, -14.0, 2.6) + P.crater(2.2, 3.5, 1.2)
    rnd = np.random.RandomState(5)
    for i in range(18):
        x, z = rnd.uniform(-14, 14), rnd.uniform(-25, 6)
        if abs(x) < 1.5 and abs(z) < 1.5:
            continue
        objs += P.rock(x, z, rnd.uniform(0.12, 0.5), seed=500 + i, col='#7a7486')
    objs += P.rocket(-4.2, -5.5, 0.4) + P.base_dome(5.0, -7.5, 2.4, -0.5) + P.rover(2.6, -2.6, -0.6)
    for i, (x, z) in enumerate(((-1.8, -1.6), (1.6, 1.4), (-5.5, -1.0), (3.6, -4.4))):
        objs += P.crystal(x, z, 0.5, ['#7fe0ff', '#c050ff', '#7fffb0', '#7fe0ff'][i], seed=600 + i)
    objs += P.alien_plant(-2.6, 0.8, 1.1, '#c050ff', 1) + P.alien_plant(2.8, -0.6, 0.9, '#50ffb0', 2)
    for i, hx in enumerate((-70, -20, 30, 85)):
        objs.append(Obj(sphere(30, '#6a6478', nu=12, nv=6, jitter=0.18, seed=700 + i, squash=0.3), T(hx, -5, -110),
                        mat='dust', shadow=False, layer=-1))
    objs += P.planet(-60, 70, -260, 40, ('#3a7ad0', '#3aa05a'), seed=1)
    objs += P.planet(90, 55, -300, 26, ('#d8a26a', '#b87a4a'), seed=2, ring='#c8b090')
    lights = [((-1.8, 0.4, -1.6), to_lin(hexc('#7fe0ff')), 0.9, 3.0), ((1.6, 0.4, 1.4), to_lin(hexc('#c050ff')), 0.8, 3.0),
              ((-2.6, 1.0, 0.8), to_lin(hexc('#c050ff')), 0.7, 2.5), ((5.0, 1.2, -5.0), WARM, 1.0, 4.0)]
    return dict(objs=objs, spots=SPOTS['space'], lights=lights, interior=False, fg='space')


# ---------------------------------------------------------------------------------------------------- outdoors, shared
def _outdoors(objs, seed, n=26):
    """Tree line and hills all around, so no angle ever shows an empty horizon."""
    r = np.random.RandomState(seed)
    for i in range(n):
        a = 2 * math.pi * i / n + r.uniform(-0.08, 0.08)
        d = r.uniform(24, 36)
        objs += P.tree(d * math.sin(a), d * math.cos(a) - 6, r.uniform(1.0, 1.6), seed=seed + i)
    for i in range(7):
        a = 2 * math.pi * i / 7
        objs.append(Obj(sphere(36, '#5f9a48', nu=12, nv=6, jitter=0.12, seed=seed + 60 + i, squash=0.35),
                        T(110 * math.sin(a), -6, 110 * math.cos(a)), mat='grass', shadow=False, layer=-1))
    return objs


# ---------------------------------------------------------------------------------------------------- square (town hall)
def square(mood, args):
    objs = [_ground('#4f8f2c', 'grass')]
    objs.append(merge([_strip(-14.0, 9.0, '#c9c2b4', 'tile', -13, 13), _strip(-14.0, 40.0, '#b8b3a8', 'concrete', -2.2, 2.2, 0.006)], layer=1))
    W, zz = 13.0, -17.0                                   # town hall: columns, steps, clock tower
    win = []
    for x in (-5.2, -3.4, 3.4, 5.2):
        for y in (-1.3, 1.4):
            win += [P.dec(x - 0.6, y - 0.85, x + 0.6, y + 0.85, '#f1efe8'), P.dec(x - 0.5, y - 0.75, x + 0.5, y + 0.75, '#4d6f8c', 'glass'),
                    P.dec(x - 0.04, y - 0.75, x + 0.04, y + 0.75, '#f1efe8')]
    objs.append(Obj(box(W, 6.0, 6.0, '#b8513c', y0=True), T(0, 0, zz - 3), mat='brick', contact=0.05, decals={'front': win}))
    objs.append(Obj(rbox(W + 0.8, 0.5, 6.8, '#f1efe8', r=0.06, seg=1, y0=True), T(0, 6.0, zz - 3), mat='paint'))
    objs.append(Obj(rbox(4.6, 4.9, 1.2, '#f1efe8', r=0.03, seg=1, y0=True), T(0, 0, zz + 0.4), mat='paint', shadow=False,
                    decals={'front': [P.dec(-1.0, -2.1, 1.0, 1.1, '#6b3a1c', 'wood'), P.dec(-0.03, -2.1, 0.03, 1.1, '#3a1f10'),
                                      P.text(args.get('sign', 'TOWN HALL'), 0.38, '#1e2230', y=1.85)]}))
    for x in (-1.9, 1.9):
        objs.append(Obj(P.smooth(P.cylinder(0.28, 4.4, '#ffffff', n=18), 'cyl'), T(x, 0.3, zz + 1.6), mat='paint', contact=0.3))
    objs.append(Obj(P.prism(5.4, 1.4, 2.4, '#f1efe8'), T(0, 4.75, zz + 1.2), mat='paint'))
    for i in range(3):
        objs.append(Obj(box(5.6 - 0.3 * i, 0.16, 2.6 - 0.5 * i, '#d2cec4', y0=True), T(0, 0.16 * i, zz + 2.0 - 0.2 * i), mat='concrete'))
    face = [(np.array([[1.05 * math.cos(a), 0.9 + 1.05 * math.sin(a)] for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)]), hexc('#1e2230'), True, 'paint')] + [(np.array([[0.92 * math.cos(a), 0.9 + 0.92 * math.sin(a)] for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)]), hexc('#fbf8ee'), True, 'paint'),
            P.dec(-0.05, 0.9, 0.05, 1.65, '#1e2230'), P.dec(0.0, 0.85, 0.5, 0.95, '#1e2230')]
    objs.append(Obj(box(3.0, 4.4, 3.0, '#b8513c', y0=True), T(0, 6.4, zz - 2.2), mat='brick', decals={'front': face}))
    objs.append(Obj(P.cone(2.4, 2.6, '#3f4452', n=4), T(0, 10.8, zz - 2.2), mat='roof'))
    # fountain, notice board, lamps, benches, side houses
    fx, fz = -4.6, -4.6
    objs += [Obj(P.smooth(P.cylinder(1.7, 0.5, '#d2cec4', n=28), 'cyl'), T(fx, 0, fz), mat='concrete', contact=0.15),
             Obj(P.smooth(P.cylinder(1.45, 0.06, '#5fb4e8', n=28), 'cyl'), T(fx, 0.47, fz), mat='plastic'),
             Obj(P.smooth(P.cylinder(0.22, 1.3, '#d2cec4', n=16), 'cyl'), T(fx, 0.5, fz), mat='concrete'),
             Obj(P.smooth(P.cylinder(0.65, 0.12, '#d2cec4', n=20), 'cyl'), T(fx, 1.75, fz), mat='concrete'),
             Obj(P.smooth(sphere(0.3, '#8fd0f5', nu=14, nv=8), 'sph'), T(fx, 2.0, fz), mat='plastic')]
    M = T(3.6, 0, -3.4)
    objs += [Obj(rbox(1.9, 1.25, 0.1, '#8a5a34', r=0.02, seg=1), M @ T(0, 1.45, 0), mat='wood',
                 decals={'front': [P.dec(-0.85, -0.52, 0.85, 0.52, '#c9a57a', 'matte'), P.dec(-0.72, -0.4, 0.72, 0.42, '#fbf6e6', 'matte'),
                                   P.text(args.get('notice', 'NEW RULE'), min(0.24, 2.2 / max(4, len(str(args.get('notice', 'NEW RULE'))))), '#b3201f', 'matte')]})]
    for sx in (-0.85, 0.85):
        objs.append(Obj(box(0.1, 2.1, 0.1, '#6b4a2e', y0=True), M @ T(sx, 0, -0.03), mat='wood', contact=0.3))
    for x in (-8.5, 8.5):
        objs += P.street_lamp(x, -2.5) + P.tree(x * 1.25, -8, 1.1, seed=int(80 + x)) + P.house(x * 2.1, -18, 'cream' if x < 0 else 'blue')
    objs += P.bunting(-8.5, -2.5, 8.5, -2.5, 4.3, 0.9, 22) + P.bunting(-8.5, -2.5, -5.0, zz + 0.4, 4.4, 0.9, 18) + P.bunting(8.5, -2.5, 5.0, zz + 0.4, 4.4, 0.9, 18)
    objs += P.bench(-1.2, -9.5) + P.bush(6.2, -9.8, 0.7, seed=5) + P.bush(-7.6, -10.4, 0.7, seed=6) + P.trash_bin(6.6, -3.4)
    return dict(objs=_outdoors(objs, 700), spots=SPOTS['square'], lights=[], interior=False, fg='garden')


# ---------------------------------------------------------------------------------------------------- park
def park(mood, args):
    objs = [_ground('#5a9c34', 'grass')]
    objs.append(merge([_strip(-3.6, -2.0, '#d8c49a', 'dust', -60, 60)], layer=1))
    pond = [(5.8 + 3.0 * math.cos(a), 0.008, -7.2 + 2.0 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
    bank = [(5.8 + 3.3 * math.cos(a), 0.006, -7.2 + 2.3 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
    objs += [Obj(plane(bank, '#cdb98a'), layer=1, mat='dust'), Obj(plane(pond, '#4aa3dc'), layer=1, mat='tile')]
    m = sphere(8.0, '#5a9c34', nu=40, nv=20, squash=0.42)      # hill: only the half above the ground
    up_ = [m.f[i] for i, c in enumerate(m.c) if c[1] > 1e-6]
    objs.append(Obj(Mesh(m.v, up_, ['#5a9c34'] * len(up_)), T(-9, 0, -17), mat='grass', shadow=False))
    objs += [Obj(o.mesh, T(0, 3.2, 0) @ o.M, mat=o.mat, shadow=False) for o in P.tree(-9, -17, 1.3, seed=3)]     # its tree
    M = T(-4.8, 0, -5.6)                                    # swings
    for sx in (-1.5, 1.5):
        for a in (-0.28, 0.28):
            objs.append(Obj(box(0.09, 2.5, 0.09, '#d8402f', y0=True), M @ T(sx, 0, a * 2.3) @ P.Rx(-a), mat='paint', contact=0.3))
    objs.append(Obj(box(3.2, 0.1, 0.1, '#d8402f'), M @ T(0, 2.4, 0), mat='paint'))
    for x in (-0.7, 0.7):
        objs.append(Obj(rbox(0.6, 0.06, 0.3, '#2f7fe0', r=0.02, seg=1), M @ T(x, 0.55, 0), mat='plastic'))
        for s in (-0.27, 0.27):
            objs.append(Obj(box(0.025, 1.85, 0.025, '#8a8e96', y0=True), M @ T(x + s, 0.55, 0), mat='metal'))
    objs += P.bench(1.6, -4.3) + P.trash_bin(3.0, -4.3) + P.street_lamp(-2.2, -4.4)
    for i, (x, z, s) in enumerate(((3.6, -12, 1.3), (-3.0, -11.5, 1.2), (9.5, -4, 1.2), (-9.0, -3.0, 1.1), (0.6, -15, 1.4), (11, -12, 1.3))):
        objs += P.tree(x, z, s, seed=30 + i)
    for i, (x, z) in enumerate(((-3.4, -8.4), (2.4, -9.8), (9.6, -8.6), (-7.0, -3.6))):
        objs += P.bush(x, z, 0.65, seed=50 + i)
    for i, (x, z) in enumerate(((3.2, -5.6), (-6.6, -1.2), (6.0, -1.6), (-2.4, -7.0))):
        objs += P.flowers(x, z, 8, seed=70 + i)
    return dict(objs=_outdoors(objs, 900), spots=SPOTS['park'], lights=[], interior=False, fg='garden')


# ---------------------------------------------------------------------------------------------------- school
def _front(W, Hh, z, wall):
    """The wall behind the camera (seen when a shot turns around), with a door and a picture."""
    h = -Hh / 2
    return Obj(box(2 * W, Hh, 0.3, wall, y0=True), T(0, 0, z + 0.15), mat='wall', shadow=False, decals={'back': [
        P.dec(-W, h, W, h + 0.2, '#f6f2e8'), P.dec(-0.65, h, 0.65, h + 2.35, '#f6f2e8'), P.dec(-0.52, h, 0.52, h + 2.22, '#8a5a34', 'wood'),
        P.dec(0.34, h + 1.05, 0.42, h + 1.13, '#e6be3c', 'metal'), P.dec(-2.9, 0.0, -1.7, 0.9, '#ffffff'), P.dec(-2.8, 0.1, -1.8, 0.8, '#7fc0ff'),
        P.dec(-2.8, 0.1, -1.8, 0.35, '#5a9c34')]})


def _shell(W, D, Hh, wall, floor, mat, back):
    return [_ground(floor, mat, size=40, z0=20, z1=-40),
            Obj(box(2 * W, Hh, 0.3, wall, y0=True), T(0, 0, -D - 0.15), mat='wall', shadow=False, decals={'front': back}),
            Obj(box(0.3, Hh, 2 * D + 6, wall, y0=True), T(-W - 0.15, 0, 0), mat='wall', shadow=False),
            Obj(box(0.3, Hh, 2 * D + 6, wall, y0=True), T(W + 0.15, 0, 0), mat='wall', shadow=False),
            Obj(box(2 * W + 0.6, 0.3, 2 * D + 6, '#e8e4dc', y0=True), T(0, Hh, 0), mat='unlit', shadow=False),
            _front(W, Hh, D + 3, wall)]


def _shift(decs, dx, dy):
    return [(dict(p[0], x=p[0].get('x', 0) + dx, y=p[0].get('y', 0) + dy) if isinstance(p[0], dict) else p[0] + np.array([dx, dy]),) + tuple(p[1:]) for p in decs]


def _window(w, h):
    return [P.dec(-w / 2 - 0.1, -h / 2 - 0.1, w / 2 + 0.1, h / 2 + 0.1, '#ffffff'), P.dec(-w / 2, -h / 2, w / 2, h / 2, '#9fc8f0', 'glow'),
            P.dec(-w / 2, -h / 2, w / 2, -h / 2 + h * 0.3, '#7fc06a', 'glow'), P.dec(-0.03, -h / 2, 0.03, h / 2, '#ffffff'), P.dec(-w / 2, -0.03, w / 2, 0.03, '#ffffff')]


def school(mood, args):
    W, D, Hh = 6.5, 4.6, 3.6
    words = str(args.get('board', 'RULES'))
    back = [P.dec(-W, -Hh / 2, W, -Hh / 2 + 0.25, '#c9a57a', 'wood'), P.dec(-2.5, -0.55, 2.5, 1.25, '#a7743e', 'wood'), P.dec(-2.4, -0.45, 2.4, 1.15, '#2f6b4a', 'matte'),
            P.text(words, min(0.6, 5.0 / max(4, len(words))), '#f4f7f0', 'matte', y=0.35)] + _shift(_window(1.6, 1.5), 4.6, 0.3) + _shift(_window(1.6, 1.5), -4.6, 0.3)
    objs = _shell(W, D, Hh, args.get('wall', '#f2dfae'), '#b08a62', 'planks', back)
    objs += [Obj(rbox(1.9, 0.8, 0.75, '#8a5a34', r=0.03, seg=1, y0=True), T(-3.6, 0, -2.9), mat='wood', contact=0.1)]
    cols = ('#e5453a', '#2f7fe0', '#ffd23a', '#3aa55a')
    for i, (x, z) in enumerate(((-3.6, 0.2), (3.6, 0.2), (-3.6, 2.4), (3.6, 2.4), (3.4, -2.0))):
        objs += [Obj(rbox(1.0, 0.06, 0.6, '#d9b27c', r=0.02, seg=1), T(x, 0.72, z), mat='wood'),
                 Obj(rbox(0.12, 0.03, 0.18, cols[i % 4], r=0.0, seg=1), T(x + 0.2, 0.765, z), mat='matte')]
        for sx in (-0.42, 0.42):
            objs.append(Obj(box(0.05, 0.7, 0.45, '#8a8e96', y0=True), T(x + sx, 0, z), mat='metal', contact=0.2))
        objs += P.chair(x, z + 0.65, math.pi, cols[i % 4])
    objs += P.bookshelf(-W + 0.25, -1.6, math.pi / 2, seed=8) + P.plant(W - 0.5, -3.8, seed=4, s=1.2)
    for x in (-3.0, 3.0):
        objs += P.ceiling_light(x, Hh - 0.05, -1.0)
    lights = [((x, Hh - 0.4, -1.5), to_lin(hexc('#fff1d6')), 1.0, 6.0) for x in (-3.0, 3.0)]
    return dict(objs=objs, spots=SPOTS['school'], lights=lights, interior=True, fg='room')


# ---------------------------------------------------------------------------------------------------- kitchen
def kitchen(mood, args):
    W, D, Hh = 5.0, 3.6, 3.1
    back = [P.dec(-W, -Hh / 2, W, -Hh / 2 + 0.2, '#ffffff'), P.dec(-W, -0.6, W, 0.05, '#ffffff', 'tile')] + _shift(_window(1.7, 1.1), 0.0, 0.62)
    objs = _shell(W, D, Hh, args.get('wall', '#f7d98c'), '#d8d2c6', 'tile', back)
    objs += [Obj(rbox(6.2, 0.92, 0.7, '#4f9a94', r=0.03, seg=1, y0=True), T(-0.6, 0, -D + 0.4), mat='paint', contact=0.08,
                 decals={'front': [d for i in range(7) for d in (P.dec(-3.02 + i * 0.87, -0.36, -3.02 + i * 0.87 + 0.8, 0.38, '#5fb0a8'),
                                                                 P.dec(-2.72 + i * 0.87, 0.24, -2.52 + i * 0.87, 0.28, '#e6be3c', 'metal'))]}),
             Obj(rbox(6.3, 0.07, 0.8, '#f4efe4', r=0.02, seg=1), T(-0.6, 0.95, -D + 0.42), mat='tile'),
             Obj(rbox(0.9, 0.95, 0.72, '#e8eaee', r=0.03, seg=1, y0=True), T(-2.9, 0.02, -D + 0.45), mat='paint',
                 decals={'front': [P.dec(-0.34, -0.36, 0.34, 0.16, '#2a2d34', 'glass')]}),
             Obj(P.smooth(P.cylinder(0.2, 0.22, '#d8402f', n=18), 'cyl'), T(-2.9, 1.0, -D + 0.45), mat='metal'),
             Obj(rbox(0.7, 0.85, 0.4, '#4f9a94', r=0.02, seg=1), T(-2.6, 2.25, -D + 0.2), mat='paint'),
             Obj(rbox(0.7, 0.85, 0.4, '#4f9a94', r=0.02, seg=1), T(-1.8, 2.25, -D + 0.2), mat='paint'),
             Obj(rbox(0.7, 0.85, 0.4, '#4f9a94', r=0.02, seg=1), T(1.8, 2.25, -D + 0.2), mat='paint')]
    objs += [Obj(rbox(1.1, 2.1, 0.75, '#e5453a', r=0.08, seg=2, y0=True), T(3.6, 0, -D + 0.45), mat='paint', contact=0.1,
                 decals={'front': [P.dec(-0.5, 0.33, 0.5, 0.35, '#a02820'), P.dec(-0.44, -0.2, -0.38, 0.2, '#d8dbe2', 'metal'), P.dec(-0.44, 0.45, -0.38, 0.8, '#d8dbe2', 'metal')]})]
    tx, tz = 2.7, -0.9                                     # table with two chairs and a fruit bowl
    objs += [Obj(rbox(1.6, 0.07, 1.0, '#c98a4a', r=0.03, seg=1), T(tx, 0.74, tz), mat='wood')]
    for sx in (-0.68, 0.68):
        for sz in (-0.4, 0.4):
            objs.append(Obj(box(0.08, 0.72, 0.08, '#8a5a34', y0=True), T(tx + sx, 0, tz + sz), mat='wood', contact=0.3))
    objs += P.chair(tx, tz - 0.85, 0.0, '#ffd23a') + P.chair(tx + 1.2, tz, -math.pi / 2, '#ffd23a')
    objs += [Obj(P.smooth(P.cylinder(0.2, 0.1, '#ffffff', n=18), 'cyl'), T(tx + 0.4, 0.78, tz - 0.1), mat='plastic')]
    for i, (dx, dz, c) in enumerate(((-0.07, 0, '#e04a2a'), (0.08, 0.03, '#f0b42a'), (0.0, -0.09, '#3aa55a'))):
        objs.append(Obj(P.smooth(sphere(0.08, c, nu=10, nv=6), 'sph'), T(tx + 0.4 + dx, 0.92, tz - 0.1 + dz), mat='plastic'))
    objs += P.plant(-W + 0.5, -0.6, seed=6, s=1.1) + P.rug(-0.4, -0.2, 2.8, 1.8, '#d8663a')
    objs += P.ceiling_light(0, Hh - 0.05, -0.6)
    lights = [((0, Hh - 0.4, -0.6), to_lin(hexc('#fff1d6')), 1.0, 6.0)]
    return dict(objs=objs, spots=SPOTS['kitchen'], lights=lights, interior=True, fg='room')


SPOTS = {
    'square': {'center': (0, 0), 'left': (-1.8, 0.4), 'right': (1.8, 0.4), 'board': (3.0, -2.5), 'fountain': (-3.0, -3.0), 'steps': (0, -12.6), 'door': (0, -14.0), 'bench': (-1.2, -9.2)},
    'park': {'center': (0, 0), 'left': (-1.8, 0.4), 'right': (1.8, 0.4), 'path': (0, -2.8), 'swings': (-4.1, -4.2), 'bench': (1.6, -3.8), 'pond': (3.4, -5.0), 'far': (0, -9.0)},
    'school': {'center': (0, 0), 'left': (-1.4, 0.4), 'right': (1.4, 0.4), 'board': (0, -3.6), 'desk': (-3.6, -2.0), 'door': (5.6, 1.6), 'window': (3.9, -3.4)},
    'kitchen': {'center': (0, 0), 'left': (-1.4, 0.3), 'right': (1.3, 0.4), 'table': (1.5, -0.8), 'stove': (-2.9, -2.4), 'fridge': (3.2, -2.2), 'window': (0, -2.5), 'door': (-4.2, 1.2)},
    'street': {'center': (0, 0), 'left': (-1.8, 0.4), 'right': (1.8, 0.4), 'bench': (4.2, -1.0), 'sidewalk': (0, -3.1), 'road': (0, -7.0), 'hydrant': (2.0, -2.2), 'mailbox': (-2.9, -2.0), 'far': (0, -12.2)},
    'shop': {'center': (0, 0), 'counter': (3.6, -0.6), 'behind_counter': (3.6, -2.3), 'aisle': (-1.6, -0.6), 'left': (-2.4, 0.3), 'right': (2.0, 0.6), 'fridge': (5.7, -2.6), 'door': (-5.5, 1.5)},
    'room': {'center': (0, 0), 'bed': (-2.2, -0.6), 'desk': (2.4, -1.6), 'window': (0.6, -2.4), 'door': (3.5, 1.2), 'left': (-1.4, 0.3), 'right': (1.4, 0.3)},
    'space': {'center': (0, 0), 'rocket': (-3.2, -3.6), 'dome': (5.0, -4.8), 'rover': (2.2, -1.4), 'crater': (-3.5, -1.4), 'left': (-1.8, 0.4), 'right': (1.8, 0.4)},
}


BOUNDS = {'school': (-6.1, 6.1, -4.2, 7.0, 3.3), 'kitchen': (-4.6, 4.6, -3.0, 6.2, 2.85), 'shop': (-6.6, 6.6, -5.0, 9.0, 3.3), 'room': (-3.9, 3.9, -2.9, 6.5, 2.75)}   # x0 x1 z0 z1 ymax

SETS = {'square': square, 'park': park, 'school': school, 'kitchen': kitchen, 'street': street, 'shop': shop, 'room': room, 'space': space}
DEFAULT_MOOD = {'square': 'day', 'park': 'day', 'school': 'day', 'kitchen': 'day', 'street': 'day', 'shop': 'day', 'room': 'day', 'space': 'space'}
_CACHE = {}
FLOORS = {'lava': ('#ff2a0a', 'glow'), 'water': ('#2f9fe8', 'tile'), 'ice': ('#bfe8ff', 'tile'), 'candy': ('#ff8fc8', 'plastic'), 'gold': ('#ffc62e', 'metal'),
          'snow': ('#f4f9ff', 'matte'), 'slime': ('#6be03a', 'plastic')}


def _new_floor(objs, name):
    """The whole ground (grass, road, pavement) turned into something else: lava, water, ice... or a colour."""
    col, mat = FLOORS.get(name, (name, 'plastic'))
    out = [_ground(col, mat)] + [o for o in objs if o.layer not in (0, 1)]
    if name in ('lava', 'slime'):
        r = np.random.RandomState(3)
        for i in range(46):
            x, z, s = r.uniform(-13, 13), r.uniform(-16, 6), r.uniform(0.15, 0.6)
            pts = [(x + s * math.cos(a), 0.01, z + s * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
            out.append(Obj(plane(pts, '#ffd21e' if name == 'lava' else '#b6ff6a'), layer=1, mat='glow'))
    return out



def build(name, mood, args=None):
    args = args or {}
    if name not in SETS:
        raise ValueError('unknown set %r (choose: %s)' % (name, ', '.join(SETS)))
    key = (name, mood.name, tuple(sorted(args.items())))
    if key not in _CACHE:
        _CACHE.clear()                         # one set in memory at a time
        st = SETS[name](mood, {k: v for k, v in args.items() if k != 'floor'})
        if args.get('floor'):
            st = dict(st, objs=_new_floor(st['objs'], args['floor']))
        _CACHE[key] = st
    return _CACHE[key]


# ---------------------------------------------------------------------------------------------------- foreground
def foreground(kind, cam_pos, target, seed=0):
    """Objects close to the lens, off to one side and low, so every shot has fore-, middle- and background."""
    d = np.asarray(target, float) - np.asarray(cam_pos, float)
    d[1] = 0
    n = np.linalg.norm(d)
    if n < 1e-3:
        return []
    d /= n
    side = np.array([d[2], 0, -d[0]]) * (1 if seed % 2 == 0 else -1)
    dist = max(1.1, min(1.8, n * 0.4))
    p = np.asarray(cam_pos, float) + d * dist + side * dist * 0.24      # at the edge of the frame, never across the subject
    x, z = float(p[0]), float(p[2])
    if kind == 'garden':
        return P.flowers(x, z, 6, seed=900 + seed, spread=0.14) + P.bush(x + side[0] * 0.45, z + side[2] * 0.45, 0.4, seed=950 + seed)
    if kind == 'shop':
        return P.crate(x, z, 0.3, ['#e04a2a', '#f0b42a', '#3aa55a'][seed % 3], seed)
    if kind == 'room':
        return P.plant(x, z, s=0.8, seed=seed)
    if kind == 'space':
        return P.rock(x, z, 0.2, seed=980 + seed, col='#7a7486') + P.crystal(x + side[0] * 0.3, z + side[2] * 0.3, 0.35,
                                                                                '#7fe0ff', seed=990 + seed)
    return []
