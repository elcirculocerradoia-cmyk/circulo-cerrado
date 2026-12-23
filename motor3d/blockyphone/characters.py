"""The character family: classic blocky proportions (torso 2x2x1 U, arms and legs 1x2x1 U, rounded square head
1.25 x 1.2 x 1.2 U), smooth rounded parts, a decal face, one silhouette accessory each. Our own characters only.

Every look is a dict; storyboards pick a look by name and may override any key (e.g. "shirt": "#7a2e2e").
Keys: skin shirt pants shoes sole hair hair_style face(classic|cute|alien) scale sleeve(0..1.7 U) top(hoodie|jacket|
apron|vest|tee|suit|cardigan) acc(list) acc colours: cap beanie glasses headphones backpack scarf antennae helmet."""
import math

import numpy as np

from . import faces
from .deferred import lock, rbox, rcyl, smooth
from .mesh import Obj, Rx, Ry, Rz, T, cylinder, hexc, sphere, to_lin

U = 0.27

LOOKS = {
    'teen': dict(skin='#e2ae88', shirt='#3b4250', pants='#2c3c58', shoes='#ecebe6', sole='#3a3a3c', hair='#3a281e',
                 hair_style='swept', sleeve=1.68, top='hoodie', accent='#d8d8d4', face='classic'),
    'friend': dict(skin='#9c6544', shirt='#7a2e2e', pants='#3a3a40', shoes='#2b2b2e', sole='#e8e6e0', hair='#161210',
                   hair_style='short', sleeve=1.68, top='jacket', inner='#e8e4dc', face='classic', acc=['headphones'],
                   headphones='#20242c'),
    'girl': dict(skin='#f0c4a0', shirt='#e0606e', pants='#33405e', shoes='#f2f0ea', sole='#3f8f8a', hair='#3a2418',
                 hair_style='buns', sleeve=0.9, top='tee', face='classic', acc=['backpack'], backpack='#e0a040',
                 graphic='star', accent='#fff4d8'),
    'dad': dict(skin='#d9a27c', shirt='#2f4a7a', pants='#a08c6a', shoes='#4a3a2c', sole='#2a2420', hair='#4a3a30',
                hair_style='short', sleeve=0.8, top='tee', collar=True, face='classic', acc=['glasses'],
                glasses='#1e1e22', scale=1.06),
    'mom': dict(skin='#c98d66', shirt='#d8a03a', pants='#2e2e38', shoes='#7a2e3a', sole='#2a2020', hair='#2a1c16',
                hair_style='bob', sleeve=1.55, top='cardigan', inner='#f2efe8', face='classic'),
    'clerk': dict(skin='#e6b48e', shirt='#f2f0ea', pants='#3a3e48', shoes='#2a2a2e', sole='#2a2a2e', hair='#5a3a28',
                  hair_style='short', sleeve=0.8, top='apron', apron='#b8322c', face='classic', mustache='#5a3a28',
                  acc=['cap'], cap='#b8322c'),
    'kid': dict(skin='#f2c697', shirt='#2fa39a', pants='#4a4f5a', shoes='#f4f4f2', sole='#e07a2a', hair='#c8642a',
                hair_style='short', sleeve=0.8, top='tee', stripes='#f2efe6', face='cute', cheeks='freckles',
                acc=['cap'], cap='#3f8f4a', cap_back=True, scale=0.8),
    'grandpa': dict(skin='#e0a984', shirt='#6a5a48', pants='#5a5248', shoes='#3a2c24', sole='#2a201a', hair='#e6e2da',
                    hair_style='sides', sleeve=1.6, top='vest', inner='#dcd6c8', face='classic', acc=['glasses'],
                    glasses='#8a7a5a', scale=0.97),
    'astronaut': dict(skin='#e2ae88', shirt='#eceef2', pants='#eceef2', shoes='#9aa0aa', sole='#3a3e48', hair='#3a281e',
                      hair_style='short', sleeve=1.6, top='suit', accent='#e07a2a', face='classic',
                      acc=['helmet', 'backpack'], helmet='#f2f3f6', backpack='#d8dbe2'),
    'alien': dict(skin='#7fc85a', shirt='#5a3a8a', pants='#3a2a5a', shoes='#2a2240', sole='#7fe0d0', hair=None,
                  hair_style='none', sleeve=1.6, top='suit', accent='#7fe0d0', face='alien', acc=['antennae'],
                  antennae='#7fc85a', glow='#a0ffe0'),
    # ---- reparto de «In this town» (siempre iguales en todos los planos y shorts) ----
    # Milo es el protagonista: su traje es solo suyo (se elige más abajo, en TRAJE_MILO)
    'milo': dict(skin='#f0cba6', hair='#f0821e', hair_style='swept', sleeve=1.42, face='classic'),
    'zoe': dict(skin='#c98f63', shirt='#ffc928', pants='#34344a', shoes='#ffffff', sole='#9b4dff', hair='#9b4dff', tie='#ffffff',
                hair_style='ponytail', sleeve=1.42, top='jacket', inner='#ffffff', sleeves='#fff4d8', arm_stripes='#ffc928', face='classic'),
    'mayor': dict(skin='#f0c8a8', shirt='#2b3564', pants='#232a4a', shoes='#15151a', sole='#3a3a42', hair='#f2f2f2',
                  hair_style='sides', sleeve=1.42, top='formal', accent='#d8322b', face='classic', mustache='#fafafa',
                  mustache_big=True, acc=['tophat'], tophat='#1b1b27', scale=1.06),
    'gran': dict(skin='#e8b890', shirt='#f08cae', pants='#5c6b7a', shoes='#f4e4ea', sole='#c85a86', hair='#dcdce6',
                 hair_style='bob', sleeve=1.42, top='cardigan', inner='#fff4f4', face='classic', acc=['glasses'],
                 glasses='#3a3a44', scale=0.95),
    'poli': dict(skin='#a86f4a', shirt='#2f6fd0', pants='#1f3556', shoes='#15151a', sole='#3a3a42', hair='#161210',
                 hair_style='short', sleeve=0.92, top='tee', accent='#ffffff', print='POLICE', belt='#15151a', face='classic',
                 acc=['cap'], cap='#1d3a66', badge='#ffd23a', scale=1.06),
    # vecinos y pandilla
    'steve': dict(skin='#f2c9a2', shirt='#1f86f0', pants='#2c4468', shoes='#f4f4f4', sole='#e0382c', hair='#6b4128', hair_style='spiky',
                  sleeve=0.92, top='tee', graphic='emblem', emblem='#1c5fc0', accent='#ffd92e', belt='#22242c', face='classic'),
    'max': dict(skin='#f4d2b4', shirt='#d81f26', pants='#e4e8ee', shoes='#f4f4f4', sole='#a8b2c0', hair='#8a5230', hair_style='fluffy',
                sleeve=1.42, top='hoodie', accent='#1c1a20', face='classic'),
    'kai': dict(skin='#e8b48c', shirt='#8f9094', pants='#1d1d24', shoes='#2a2a30', sole='#d8d2c4', hair='#2b2832', hair_style='quiff', leg_stripes='#cfc6b4',
                sleeve=1.42, top='varsity', sleeves='#e9e4d8', arm_stripes='#f2a21e', band='#33343c', accent='#f4f2ea', face='classic'),
    'rosa': dict(skin='#f2c697', shirt='#ff5f9e', pants='#2b3350', shoes='#ffffff', sole='#ff5f9e', hair='#2a1a1c', hair_style='long',
                 sleeve=1.42, top='hoodie', accent='#ffffff', graphic='heart', face='classic', scale=0.96),
    'leo': dict(skin='#8a5636', shirt='#ff8a1e', pants='#1f2430', shoes='#ffffff', sole='#ff8a1e', hair='#3a261e', hair_style='short',
                sleeve=0.92, top='tee', accent='#ffffff', graphic='bolt', belt='#ffffff', face='classic'),
    'cartero': dict(skin='#e8b890', shirt='#3a6fd8', pants='#24365e', shoes='#1c1c22', sole='#e8e8e8', hair='#8a5a2c', hair_style='short',
                    sleeve=0.92, top='tee', collar=True, belt='#6b4a2e', face='classic', acc=['cap', 'backpack'], cap='#3a6fd8', badge='#ffffff', backpack='#a86a34'),
    'nene': dict(skin='#f5d0b0', shirt='#e5453a', pants='#3f7fd0', shoes='#ffffff', sole='#e5453a', hair='#ffd84a',
                 hair_style='spiky', sleeve=0.92, top='tee', stripes='#ffffff', face='cute', scale=0.78),
}

TRAJES_MILO = {
    1: dict(shirt='#17171f', pants='#17171f', shoes='#ffb300', sole='#e8261c', laces='#e8261c', top='hoodie', accent='#ffd21e', band='#ffd21e',
            flames=['#e8261c', '#ff7a14', '#ffe02e']),                                       # negro con llamas
    2: dict(shirt='#fbfaf4', pants='#fbfaf4', shoes='#ffc21a', sole='#ffffff', laces='#ffffff', top='varsity', accent='#ffc21a', band='#ffc21a',
            arm_stripes='#ffc21a', leg_stripes='#ffc21a', chain='#ffc21a', acc=['crown']),   # blanco y dorado con corona
    3: dict(shirt='#10c8c0', pants='#ffffff', shoes='#ff3d8b', sole='#ffe02e', laces='#ffffff', top='varsity', accent='#ffffff', band='#5a2be0',
            graphic='bolt', rainbow=['#ff3340', '#ff9a1e', '#ffe52e', '#35d24a', '#2b8cff', '#8a3cf0']),      # arcoíris con rayo
}
TRAJE_MILO = 1
LOOKS['milo'].update(TRAJES_MILO[TRAJE_MILO])


def look_of(name_or_dict, over=None):
    if isinstance(name_or_dict, dict):
        L = dict(LOOKS.get(name_or_dict.get('base', 'teen'), {}))
        L.update(name_or_dict)
    else:
        if name_or_dict not in LOOKS:
            raise ValueError('unknown look %r (choose: %s)' % (name_or_dict, ', '.join(LOOKS)))
        L = dict(LOOKS[name_or_dict])
    if over:
        L.update(over)
    return L


def lin(c):
    return to_lin(hexc(c) if isinstance(c, str) else c).astype(np.float32)


def rgb(c):
    return hexc(c) if isinstance(c, str) else tuple(c)


def darker(c, k):
    return tuple(min(255, int(v * k)) for v in rgb(c))


def rect(x0, y0, x1, y1):
    return np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]], float)


def flames(w, h0, tall, cols, n=4, seed=0):
    """Fire licking up from height h0 on a face of width w: one layer of tongues per colour, each lower than the last."""
    out = []
    for k, col in enumerate(cols):
        hs = [(1.0, 0.62, 0.86, 0.5, 0.95, 0.7)[(i + seed + k) % 6] * tall * (1.0, 0.66, 0.36)[k] for i in range(n)]
        d = w / n
        pts = [(w / 2, h0), (-w / 2, h0)]
        for i, h in enumerate(hs):                               # each tongue: a fat belly and a tip that leans
            x = -w / 2 + i * d
            pts += [(x + 0.02 * d, h0 + 0.3 * h), (x + 0.16 * d, h0 + 0.62 * h), (x + 0.62 * d, h0 + h), (x + 0.6 * d, h0 + 0.68 * h), (x + 0.86 * d, h0 + 0.42 * h), (x + 0.98 * d, h0 + 0.2 * h)]
        out.append((np.array(pts), rgb(col), True, 'matte'))
    return out


def dims(L):
    u = U * L.get('scale', 1.0)
    return dict(u=u, leg=2 * u, hw=1.25 * u, hh=1.2 * u, hd=1.2 * u, hr=0.22 * u, gap=0.03 * u)


def build(look, p, expr='neutral', blink=0.0, gid='hero', look_dir=(0, 0), talk=0.0, hold=None):
    """Objects for one character in pose p (see poses.pose()). hold: function(world_matrix) -> objs."""
    L = look if isinstance(look, dict) else look_of(look)
    D = dims(L)
    u = D['u']
    objs = []
    root = T(p['x'], p['lift'], p['z']) @ Ry(p['yaw'])
    hip = root @ T(0, D['leg'] + min(p['bob'], 0.0) * L.get('scale', 1.0), 0)     # bob only sinks: feet stay down
    upper = hip @ Rx(p['pitch']) @ Rz(p['sway']) @ Ry(p['twist'])
    cloth = 'matte'
    acc = L.get('acc', [])

    def add(mesh, M, mat=cloth, **k):
        bands = k.pop('ybands', None)
        o = Obj(mesh, M, group=gid, line=0, mat=mat, **k)
        o.ybands = bands
        objs.append(o)
        return o

    # ---------------------------------------------------------------- torso and top
    top = L.get('top', 'tee')
    shirt, ac = rgb(L['shirt']), rgb(L.get('accent', '#d8d8d4'))
    dk, dk2 = darker(shirt, 0.8), darker(shirt, 0.66)
    torso = rbox(2 * u, 2 * u, 1 * u, L['shirt'], r=0.1 * u, seg=2)
    front, tb = [], []

    def ring(y, h, col, grow=0.05, **k):              # a band around the torso (hem, belt)
        return add(rbox((2 + grow) * u, h * u, (1 + grow) * u, col, r=0.05 * u, seg=1), upper @ T(0, y * u, 0), bias=-0.07, **k)

    def line(pts, w=0.03, col=None):
        return (faces.thick([(x * u, y * u) for x, y in pts], w * u), col or dk2, True, 'matte')

    folds = [line([(-0.95, -0.35), (-0.7, -0.5)], 0.025, dk), line([(0.95, -0.2), (0.72, -0.42)], 0.025, dk), line([(-0.92, 0.55), (-0.74, 0.42)], 0.025, dk),
             line([(0.92, 0.6), (0.72, 0.45)], 0.025, dk)]
    if top == 'hoodie':
        front += folds
        if not L.get('print') and not L.get('graphic') and not L.get('flames'):          # kangaroo pocket with its seams
            pk = [(-0.4, -0.12), (0.4, -0.12), (0.66, -0.5), (0.62, -0.78), (-0.62, -0.78), (-0.66, -0.5)]
            front += [(np.array(pk) * u, darker(shirt, 0.9), True, 'matte'), line(pk[:3], 0.035), line(pk[3:] + pk[:1], 0.035)]
        for sx in (-1, 1):                                       # cords with their tips
            front += [line([(sx * 0.25, 0.92), (sx * 0.27, 0.38)], 0.065, ac), (faces.ellipse(sx * 0.272 * u, 0.33 * u, 0.055 * u, 0.09 * u, 12), ac, True, 'matte')]
        ring(0.13, 0.24, darker(shirt, 0.86))
        add(rbox(1.5 * u, 0.42 * u, 0.42 * u, darker(shirt, 0.93), r=0.18 * u, seg=2), upper @ T(0, 1.86 * u, -0.62 * u))
        for sx in (-1, 1):                                       # neck opening of the hood
            add(rbox(0.34 * u, 0.16 * u, 0.86 * u, darker(shirt, 0.9), r=0.07 * u, seg=1), upper @ T(sx * 0.56 * u, 2.0 * u, 0.02 * u) @ Rz(-sx * 0.18))
        add(rbox(0.9 * u, 0.13 * u, 0.2 * u, darker(shirt, 0.9), r=0.06 * u, seg=1), upper @ T(0, 1.97 * u, 0.44 * u), bias=-0.01)
    elif top == 'varsity':                                       # jacket closed with buttons, ribbed hem, slanted pockets
        front += folds + [line([(0, 1.0), (0, -1.0)], 0.035)]
        for k_ in range(6):
            front.append((ellipse_pts(0.075 * u, (0.8 - 0.3 * k_) * u, 0.045 * u), ac, True, 'matte'))
        for sx in (-1, 1):
            front.append(line([(sx * 0.42, -0.62), (sx * 0.58, -0.2)], 0.06, ac))
        front += [line([(-0.45, 0.98), (0, 0.72), (0.45, 0.98)], 0.08, dk2)]
        ring(0.12, 0.22, L.get('band', dk2))
        add(rbox(1.35 * u, 0.2 * u, 1.0 * u, L.get('band', dk2), r=0.08 * u, seg=1), upper @ T(0, 1.99 * u, 0))
    elif top in ('jacket', 'cardigan', 'vest'):
        w = 0.62 * u if top == 'jacket' else 0.56 * u
        front += folds + [(rect(-w / 2, -u, w / 2, u), rgb(L.get('inner', '#e8e4dc')), True, 'matte')]
        for sx in (-1, 1):
            front += [(faces.thick([(sx * w / 2, u), (sx * w / 2, -u)], 0.05 * u), dk2, True, 'matte')]
            if top != 'vest':
                front += [(np.array([[sx * w / 2, u], [sx * (w / 2 + 0.3 * u), u], [sx * w / 2, 0.42 * u]]), dk, True, 'matte'),
                          line([(sx * 0.58, -0.62), (sx * 0.74, -0.2)], 0.05)]
        if top == 'jacket':
            ring(0.12, 0.22, dk)
        else:
            for k_ in range(4):
                front.append((ellipse_pts(-w / 2 - 0.1 * u, 0.6 * u - k_ * 0.42 * u, 0.05 * u), (240, 232, 214), True, 'matte'))
    elif top == 'apron':
        front += [(np.array([[-0.75 * u, -u], [0.75 * u, -u], [0.75 * u, 0.25 * u], [0.45 * u, 0.6 * u],
                             [0.45 * u, u], [-0.45 * u, u], [-0.45 * u, 0.6 * u], [-0.75 * u, 0.25 * u]]),
                   rgb(L['apron']), True, 'matte'),
                  (rect(-0.4 * u, -0.6 * u, 0.4 * u, -0.25 * u), darker(L['apron'], 0.8), True, 'matte')]
    elif top == 'formal':                                        # suit jacket: lapels, white shirt, tie
        front += [(np.array([[-0.42 * u, u], [0.42 * u, u], [0.0, -0.15 * u]]), (246, 246, 242), True, 'matte'),
                  (np.array([[-0.09 * u, 0.86 * u], [0.09 * u, 0.86 * u], [0.14 * u, 0.15 * u], [0, -0.08 * u], [-0.14 * u, 0.15 * u]]), ac, True, 'matte'),
                  (np.array([[-0.13 * u, 0.98 * u], [0.13 * u, 0.98 * u], [0.08 * u, 0.8 * u], [-0.08 * u, 0.8 * u]]), ac, True, 'matte')]
        for sx in (-1, 1):
            front += [(np.array([[sx * 0.42 * u, u], [sx * 0.72 * u, u], [sx * 0.66 * u, 0.45 * u], [sx * 0.5 * u, 0.4 * u], [0, -0.2 * u]]), darker(shirt, 1.45), True, 'matte'),
                      (rect(sx * 0.62 * u - 0.2 * u, -0.62 * u, sx * 0.62 * u + 0.2 * u, -0.5 * u), darker(shirt, 1.45), True, 'matte')]
        front += [line([(0, -0.2), (0, -1.0)], 0.03, darker(shirt, 0.6)), (ellipse_pts(0.09 * u, -0.38 * u, 0.055 * u), (230, 190, 60), True, 'matte'),
                  (ellipse_pts(0.09 * u, -0.7 * u, 0.055 * u), (230, 190, 60), True, 'matte')]
    elif top == 'suit':
        front += [(rect(-0.75 * u, 0.1 * u, -0.15 * u, 0.55 * u), ac, True, 'plastic'),
                  (rect(0.2 * u, 0.2 * u, 0.7 * u, 0.6 * u), darker(L['shirt'], 0.8), True, 'plastic'),
                  (rect(-u, -0.25 * u, u, -0.1 * u), ac, True, 'plastic')]
        tb = [(-u - 0.01, -u + 0.25 * u, lin(L['shirt']) * 0.75)]
    else:   # tee: neckline, folds, optional stripes and collar
        if L.get('stripes'):
            tb = [(y0 * u, y0 * u + 0.24 * u, lin(L['stripes'])) for y0 in (-0.62, -0.12, 0.38)]
        else:
            front += folds
        front += [(np.array([[-0.46 * u, u], [0.46 * u, u], [0.32 * u, 0.84 * u], [0.0, 0.77 * u], [-0.32 * u, 0.84 * u]]), dk2, True, 'matte')]
        if L.get('collar'):
            front += [(np.array([[sx * 0.02 * u, 0.62 * u], [sx * 0.5 * u, 0.72 * u], [sx * 0.5 * u, u], [sx * 0.1 * u, u]]), dk, True, 'matte') for sx in (-1, 1)]
            front += [(ellipse_pts(0, (0.5 - 0.2 * q) * u, 0.045 * u), (236, 236, 230), True, 'matte') for q in range(2)]
            front += [(rect(0.32 * u, 0.0, 0.78 * u, 0.42 * u), dk, True, 'matte'), line([(0.32, 0.42), (0.78, 0.42)], 0.04)]
    if L.get('dots'):                                            # little stars all over
        for x, y, q in ((-0.8, 0.78, 1), (-0.55, 0.35, .8), (-0.82, -0.05, 1), (-0.7, -0.62, .8), (0.05, 0.55, .8), (0.55, 0.8, 1), (0.82, 0.3, .8), (0.86, -0.4, 1), (0.5, -0.66, .8),
                        (-0.05, -0.7, 1), (0.6, 0.12, .7), (-0.42, 0.75, .7)):
            front.append((star_pts(x * u, y * u, 0.05 * q * u), rgb(L['dots']), True, 'matte'))
    g = L.get('graphic')
    if g:                                                        # emblem on the chest
        cy = (0.12 if top != 'hoodie' else -0.2) * u
        if g in ('emblem', 'circle'):
            front += [(faces.ellipse(0, cy, 0.52 * u, 0.52 * u, 28), darker(L.get('emblem', dk), 0.8), True, 'matte'),
                      (faces.ellipse(0, cy + 0.02 * u, 0.48 * u, 0.48 * u, 28), rgb(L.get('emblem', dk)), True, 'matte')]
        if g == 'bolt':
            front.append((np.array([[0.1, 0.45], [-0.28, -0.06], [-0.04, -0.06], [-0.12, -0.46], [0.28, 0.1], [0.03, 0.1]]) * u + (0, cy), ac, True, 'matte'))
        elif g == 'heart':
            front.append((faces.HEART * 5.2 * u + (0, cy), ac, True, 'matte'))
        elif g != 'circle':
            front.append((star_pts(0, cy, (0.34 if g == 'emblem' else 0.46) * u), ac, True, 'matte'))
    if L.get('print'):
        txt = str(L['print'])
        front.append(({'text': txt, 'size': L.get('print_size', min(0.4, 1.9 / max(3, len(txt)))) * u, 'x': 0.0, 'y': (-0.3 if top == 'hoodie' else 0.12) * u}, ac, True, 'matte'))
    fl, rb_ = L.get('flames'), L.get('rainbow')
    sides = {'front': front}
    if fl:                                                       # fire all around the hem
        front[:0] = flames(1.86 * u, -0.86 * u, 1.05 * u, fl, 5)
        sides.update(back=flames(1.86 * u, -0.86 * u, 1.05 * u, fl, 5, 2), left=flames(0.86 * u, -0.86 * u, 0.85 * u, fl, 2), right=flames(0.86 * u, -0.86 * u, 0.85 * u, fl, 2, 1))
        tb = [(-u, -0.85 * u, lin(fl[-1]))]
    if rb_:                                                      # colour bands across the chest and the back
        tb = [((0.62 - 0.17 * (i + 1)) * u, (0.62 - 0.17 * i) * u, lin(q)) for i, q in enumerate(rb_)]
    o = add(torso, upper @ T(0, u, 0), decals=sides, ybands=tb or None)
    if L.get('chain'):                                           # gold chain with a medal
        gold = rgb(L['chain'])
        front += [line([(-0.5, 0.96), (-0.3, 0.55), (0, 0.34), (0.3, 0.55), (0.5, 0.96)], 0.08, gold), (faces.ellipse(0, 0.2 * u, 0.22 * u, 0.22 * u, 20), darker(gold, 0.8), True, 'matte'),
                  (faces.ellipse(0, 0.215 * u, 0.18 * u, 0.18 * u, 20), gold, True, 'matte'), (faces.ellipse(0, 0.215 * u, 0.09 * u, 0.09 * u, 16), rgb('#e5263a'), True, 'matte')]
    if L.get('belt'):
        bl = ring(0.1, 0.19, L['belt'])
        bl.decals = {'front': [(rect(-0.17 * u, -0.1 * u, 0.17 * u, 0.1 * u), (232, 184, 48), True, 'matte'), (rect(-0.09 * u, -0.05 * u, 0.09 * u, 0.05 * u), (150, 108, 20), True, 'matte')]}
    # ---------------------------------------------------------------- head, face, hair, headwear
    hw, hh, hd = D['hw'], D['hh'], D['hd']
    head = rcyl(hw, hh, hd, L['skin'], rc=0.47 * u, rb=0.2 * u, n=6, seg=3)
    hm = upper @ T(0, 2 * u + D['gap'], 0) @ Ry(p['headYaw']) @ Rx(p['headPitch']) @ Rz(p['headRoll']) @ T(0, hh / 2, 0)
    k, glasses = u / U, []
    fd = [(poly * k if not isinstance(poly, dict) else poly, c, lt, m) for poly, c, lt, m in
          faces.face(expr, blink, look_dir, L.get('face', 'classic'), talk, L.get('cheeks'))]
    if 'glasses' in acc:                         # frames drawn on the face, so the eyes always show
        gc = rgb(L.get('glasses', '#1e1e22'))
        for sx in (-1, 1):
            q = np.concatenate([faces.ellipse(sx * 0.057, 0.014, 0.031, 0.029, 26), faces.ellipse(sx * 0.057, 0.014, 0.0255, 0.0235, 26)[::-1]])
            q = np.concatenate([q[:26], q[:1], q[51:52], q[26:]])
            glasses.append((q * k, gc, True, 'matte'))
        glasses.append((faces.thick([(-0.028, 0.018), (0.028, 0.018)], 0.006) * k, gc, True, 'matte'))
    if L.get('mustache'):
        big = 2.3 if L.get('mustache_big') else 1.0
        fd.append((np.array([[-0.03 * big, -0.03], [0.03 * big, -0.03], [0.026 * big, -0.042 * big], [0.0, -0.034], [-0.026 * big, -0.042 * big]]) * k,
                   rgb(L['mustache']), True, 'matte'))
    fs = L.get('face_scale', 1.7)                # ojos y boca grandes, que se vean en el móvil
    fd = [(poly * fs if not isinstance(poly, dict) else poly, c, lt, m) for poly, c, lt, m in fd]
    d = L.get('eye_gap', 0.021) * k               # junta ojos y cejas (la mitad de arriba de la cara)

    def junta(poly):
        if isinstance(poly, dict):
            return poly
        cx, cy = poly.mean(axis=0)
        return poly - np.array([np.sign(cx) * d, 0.0]) if cy > 0 and abs(cx) > d else poly

    fd = [(junta(poly), c, lt, m) for poly, c, lt, m in fd]

    def encoge(poly, k_ojo=L.get('eye_size', 0.82)):   # solo ojos (mitad de arriba, sin cejas): más pequeños
        if isinstance(poly, dict):
            return poly
        cx, cy = poly.mean(axis=0)
        alto = np.ptp(poly[:, 1])
        if not (0 < cy < 0.035 * fs * k and abs(cx) > d and alto > 0.008 * k):
            return poly
        centro = np.array([np.sign(cx) * eye_x, eye_y])
        return centro + (poly - centro) * k_ojo

    ojos = [poly for poly, *_ in fd if not isinstance(poly, dict) and poly.mean(axis=0)[1] > 0
            and abs(poly.mean(axis=0)[0]) > d]
    if ojos:
        mayor = max(ojos, key=lambda q: np.ptp(q[:, 0]) * np.ptp(q[:, 1]))
        eye_x, eye_y = abs(mayor.mean(axis=0)[0]), mayor.mean(axis=0)[1]
        fd = [(encoge(poly), c, lt, m) for poly, c, lt, m in fd]
    fd += [(poly * fs, c, lt, m) for poly, c, lt, m in glasses]
    add(head, hm, decals={'front': fd}, mat='skin').decals_last = True
    _hair(add, L, hm, u, hw, hh, hd)
    _headwear(add, L, hm, u, hw, hh, hd, acc)
    # ---------------------------------------------------------------- arms: a block for the hand, a wider sleeve, a cuff
    sl = L.get('sleeve', 0.9) * u
    hold_m = None
    sc = L.get('sleeves', L['shirt'])
    for s, a, o in ((1, p['armL'], p['outL']), (-1, p['armR'], p['outR'])):
        am = upper @ T(s * 1.53 * u, 1.5 * u, 0) @ Rz(s * o) @ Rx(-a)
        ln = sl + 0.02 * u
        hl = 2 * u - ln + 0.12 * u                      # the hand starts inside the cuff
        add(rbox(0.94 * u, hl, 0.94 * u, L['skin'], r=0.12 * u, seg=2), am @ T(0, -1.5 * u + hl / 2, 0), mat='skin')
        bands = [(ln / 2 - y0 * u - 0.17 * u, ln / 2 - y0 * u, lin(L['arm_stripes'])) for y0 in (0.62, 0.9)] if L.get('arm_stripes') else None
        if rb_:
            bands = [(ln / 2 - (0.4 + 0.17 * (i + 1)) * u, ln / 2 - (0.4 + 0.17 * i) * u, lin(q)) for i, q in enumerate(rb_)]
        sdc = {q: flames(0.88 * u, -ln / 2 + 0.16 * u, 0.85 * u, fl, 3, i) for i, q in enumerate(('front', 'back', 'left', 'right'))} if fl else {}
        add(rbox(1.0 * u, ln, 1.0 * u, sc, r=0.1 * u, seg=2), am @ T(0, 0.5 * u - ln / 2, 0), ybands=bands, bias=-0.01, decals=sdc)
        ch = 0.2 * u
        add(rbox(1.07 * u, ch, 1.07 * u, L.get('band') or darker(sc, 0.86), r=0.06 * u, seg=1), am @ T(0, 0.5 * u - ln + ch / 2, 0), bias=-0.02)
        if s == -1:
            hold_m = am @ T(0, -1.5 * u - 0.03, 0.12 * u)
    # ---------------------------------------------------------------- legs and trainers
    pants, shoe, sole = L['pants'], L['shoes'], lin(L['sole'])
    for s, psi in ((1, p['legL']), (-1, p['legR'])):
        lm = hip @ T(s * 0.5 * u, 0, 0) @ Rx(-psi)
        dp = darker(pants, 0.78)
        ld = [(faces.thick([(s * 0.42 * u, 0.86 * u), (s * 0.22 * u, 0.5 * u)], 0.04 * u), dp, True, 'matte'),
              (faces.thick([(-0.3 * u, -0.02 * u), (0.05 * u, -0.1 * u)], 0.03 * u), dp, True, 'matte'),
              (faces.thick([(0.32 * u, -0.3 * u), (0.0, -0.36 * u)], 0.03 * u), dp, True, 'matte')]
        lb = [(y0 * u, y0 * u + 0.24 * u, lin(L['leg_stripes'])) for y0 in (-0.3, 0.2)] if L.get('leg_stripes') else None
        add(rbox(0.98 * u, 1.9 * u, 0.96 * u, pants, r=0.09 * u, seg=2), lm @ T(0, -0.95 * u, 0), contact=0.35, ybands=lb,
            decals={q: flames(0.86 * u, -0.72 * u, 0.75 * u, fl, 3, i + (s > 0)) for i, q in enumerate(('front', 'back', 'left', 'right'))} if fl else {'front': ld if not lb else []})
        add(rbox(1.02 * u, 0.12 * u, 1.0 * u, dp, r=0.05 * u, seg=1), lm @ T(0, -1.6 * u, 0), bias=-0.01)
        lace = rgb(L.get('laces', L['sole']))
        sd = [(faces.thick([(-0.26 * u, y * u), (0.26 * u, y * u)], 0.045 * u), lace, True, 'matte') for y in (0.02, 0.12)]
        add(rbox(1.03 * u, 0.42 * u, 1.14 * u, shoe, r=0.1 * u, seg=2), lm @ T(0, -1.79 * u, 0.05 * u), contact=0.35, bias=-0.07,
            ybands=[(-0.3 * u, -0.08 * u, sole)], decals={'front': sd})
    # ---------------------------------------------------------------- back accessories
    for slot, dy in (L.get('_bricks') or []):
        sx, sy, sz, rot = brick_slot(slot, u)
        add(rbox(round(0.72 * u, 4), round(0.32 * u, 4), round(0.5 * u, 4), BRICK_COLS[slot % 3], r=0.04 * u, seg=1),
            upper @ T(sx, sy + dy, sz) @ Ry(rot), mat='matte')
    if 'backpack' in acc or L.get('_bricks') is not None:
        for sx in (-0.55, 0.55):
            add(rbox(0.18 * u, 0.1 * u, 1.04 * u, '#2a2a30', r=0.02 * u, seg=1), upper @ T(sx * u, 1.96 * u, -0.02 * u))
    if 'backpack' in acc:
        add(rbox(1.5 * u, 1.5 * u, 0.65 * u, L['backpack'], r=0.15 * u, seg=2), upper @ T(0, 1.05 * u, -0.86 * u), mat='matte')
    if hold is not None and hold_m is not None:
        pos = hold_m[:3, 3]
        objs += hold(T(*pos) @ Ry(p['yaw'] + p['twist']), gid)
    return objs


BRICK_COLS = ['#b5482f', '#a8402a', '#bf5236']


def brick_slot(slot, u):
    """Position of brick number `slot` on top of the backpack (two per row, rows upward), in the torso frame."""
    row, col = divmod(slot, 2)
    rot = ((slot * 37) % 7 - 3) * 0.03
    return (-0.37 if col == 0 else 0.37) * u, 1.8 * u + 0.17 * u + row * 0.33 * u, -1.05 * u, rot


def star_pts(cx, cy, r):
    a = np.linspace(-np.pi / 2, 1.5 * np.pi, 11)[:-1]
    q = np.where(np.arange(10) % 2 == 0, r, r * 0.45)
    return np.stack([cx + np.cos(a) * q, cy - np.sin(a) * q], 1)


def ellipse_pts(cx, cy, r):
    return faces.ellipse(cx, cy, r, r, 10)


# locks: (x, y, z) root in units of u from the centre of the head, turn around y, lean (0 = up, pi/2 = flat, pi = down), length, width, curl
def _ring(n, z0, y, lean, ln, w, curl, a0=-140, a1=140, seed=1, jit=0.2):
    """Locks around the head, from one side to the other through the back (0 = back)."""
    r, out = np.random.RandomState(seed), []
    for i in range(n):
        a = math.radians(180 + a0 + (a1 - a0) * i / max(1, n - 1))
        out.append((0.58 * math.sin(a), y + r.uniform(-.06, .06), 0.56 * math.cos(a) + z0, a, lean + r.uniform(-jit, jit), ln * r.uniform(.85, 1.2), w, curl))
    return out


def _fringe(xs, y=0.6, lean=2.85, ln=0.4, w=0.36, curl=0.25, tilt=0.0):
    return [(x, y, 0.6, tilt + x * 0.55, lean, ln * k, w, curl) for x, k in xs]


def _crown(n, ln, w, lean=0.75, curl=0.8, seed=3, sweep=0.0):
    r, out = np.random.RandomState(seed), []
    for i in range(n):
        a = 2 * math.pi * i / n + r.uniform(-.2, .2)
        q = 0.38 if i % 2 else 0.2
        out.append((q * math.sin(a), 0.72, q * math.cos(a) - 0.05, a + sweep, lean + r.uniform(-.2, .2), ln * r.uniform(.8, 1.2), w, curl))
    return out


HAIR = {     # style: (depth of the cap over the forehead, how low the back goes, locks)
    'swept': (0.2, 0.75, _ring(9, 0, 0.42, 2.5, 0.62, 0.4, 0.3, seed=2) + _crown(9, 0.62, 0.42, 0.9, 0.7, 4, 0.5)
              + [(x, 0.66, 0.42, 1.0 + 0.25 * i, 1.35, 0.75, 0.42, 0.75) for i, x in enumerate((-0.5, -0.3, -0.08, 0.15))] + _fringe(((-0.5, .8), (-0.25, 1.05), (0.02, .85), (0.28, .65), (0.5, .75)), tilt=0.45)),
    'fluffy': (0.26, 0.95, _ring(13, 0, 0.5, 2.15, 0.7, 0.4, 0.75, seed=5) + _ring(11, 0, 0.1, 2.5, 0.6, 0.38, 0.5, -125, 125, 6) + _crown(13, 0.72, 0.4, 1.0, 1.1, 7)
               + _fringe(((-0.56, 1.25), (-0.36, 1.0), (-0.16, 1.3), (0.04, .95), (0.24, 1.25), (0.42, 1.0), (0.58, 1.3)), ln=0.38, w=0.36)),
    'spiky': (0.18, 0.7, _ring(9, 0, 0.45, 2.3, 0.55, 0.38, 0.4, seed=8) + _crown(8, 0.62, 0.42, 0.55, 0.7, 9)
              + [(x, 0.62, 0.45, 0.5 + x, 0.75, 0.72, 0.4, 0.9) for x in (-0.5, -0.25, 0.0, 0.25, 0.48)] + _fringe(((-0.52, .9), (-0.28, .7), (-0.02, .95), (0.25, .65), (0.5, .9)), tilt=0.25)),
    'short': (0.17, 0.6, _ring(8, 0, 0.45, 2.6, 0.4, 0.42, 0.2, seed=11) + _crown(8, 0.36, 0.42, 1.0, 0.7, 12, 0.6) + _fringe(((-0.45, .55), (-0.15, .65), (0.15, .5), (0.45, .6)), tilt=0.35)),
    'quiff': (0.15, 0.7, _ring(8, 0, 0.42, 2.7, 0.42, 0.42, 0.2, seed=13) + _crown(9, 0.55, 0.44, 0.9, 0.8, 14, 0.9)
              + [(x, 0.62, 0.5, 0.75 + x * 0.6, 0.5, 0.78, 0.46, 1.1) for x in (-0.48, -0.24, 0.0, 0.24, 0.46)]),
    'ponytail': (0.2, 0.85, _ring(7, 0, 0.42, 2.8, 0.55, 0.42, 0.15, -100, 100, 15) + _fringe(((-0.54, 1.5), (-0.34, 1.0), (-0.1, .75), (0.14, .8), (0.36, 1.05), (0.55, 1.55)), tilt=-0.2, w=0.38)
                 + [(x, 0.35, -0.72, 3.14 + x, 2.45, 1.25 - abs(x), 0.46, -0.5) for x in (-0.22, 0.0, 0.22)] + [(0, 0.45, -0.7, 3.14, 1.9, 0.9, 0.5, 0.9)]),
    'buns': (0.2, 0.75, _ring(7, 0, 0.42, 2.8, 0.5, 0.42, 0.15, -100, 100, 16) + _fringe(((-0.52, 1.3), (-0.28, .9), (0, .8), (0.28, .9), (0.52, 1.3)), w=0.38)),
    'bob': (0.24, 1.15, _ring(11, 0, 0.3, 2.85, 1.0, 0.42, -0.35, -125, 125, 17, 0.08) + _fringe(((-0.54, 1.2), (-0.3, .9), (-0.05, .95), (0.2, .85), (0.45, 1.0), (0.58, 1.3)), tilt=0.15, w=0.38)),
    'long': (0.22, 1.2, _ring(11, 0, 0.3, 2.95, 1.7, 0.46, -0.2, -118, 118, 18, 0.06) + _fringe(((-0.54, 1.6), (-0.34, 1.0), (-0.1, .8), (0.14, .8), (0.36, 1.0), (0.55, 1.6)), w=0.38)),
}
HAIR['messy'] = HAIR['fluffy']


def _hair(add, L, hm, u, hw, hh, hd):
    st, hc = L.get('hair_style', 'short'), L.get('hair')
    if st == 'none' or not hc:
        return
    if st == 'sides':
        for s in (-1, 1):
            add(rbox(0.16 * u, 0.42 * u, 0.7 * u, hc, r=0.07 * u, seg=2), hm @ T(s * (hw / 2 + 0.03 * u), -0.02 * u, -0.14 * u))
            for k in range(3):
                add(lock(0.34 * u, 0.3 * u, 0.16 * u, 0.6, darker(hc, 0.95)), hm @ T(s * (hw / 2 + 0.02 * u), 0.1 * u, (0.1 - 0.25 * k) * u) @ Ry(s * 1.57) @ Rx(2.2), bias=-0.01)
        add(rcyl(hw + 0.08 * u, 0.66 * u, 0.6 * hd, hc, rc=0.4 * u, rb=0.12 * u), hm @ T(0, -0.14 * u, -hd * 0.24))
        return
    hat = any(a in ('cap', 'beanie', 'tophat', 'helmet') for a in L.get('acc', []))
    fh, back, locks = HAIR.get(st, HAIR['short'])
    top = hh / 2 + 0.12 * u
    if not hat:
        dome = 0.16 if st in ('bob', 'long', 'ponytail', 'buns') else 0.0        # no tufts on top: a rounder crown
        h = (fh + 0.12 + dome) * u
        add(rcyl(hw + 0.12 * u, h, hd + 0.12 * u, hc, rc=0.5 * u, rb=(0.16 + 1.4 * dome) * u, seg=4), hm @ T(0, top + dome * u - h / 2, 0), bias=-0.02)
    add(rcyl(hw + 0.1 * u, (back + 0.12) * u, hd * 0.76, hc, rc=0.44 * u, rb=0.12 * u), hm @ T(0, hh / 2 - (back + 0.12) * u / 2, -hd * 0.17), bias=0.0)
    for i, (x, y, z, turn, lean, ln, w, curl) in enumerate(locks):
        if hat and (y > 0.5 and not (z > 0.55)):
            continue
        if z > 0.55 and abs(x) < 0.45 and 'beanie' in L.get('acc', []):      # under a beanie only the side locks show: the eyes stay clear
            continue
        if hat:
            y -= (0.34 if 'beanie' in L.get('acc', []) else 0.1) if z > 0.55 else 0.0
            ln *= 0.6 if z > 0.55 else 1.0
        col = darker(hc, (1.0, 0.88, 0.95, 0.82)[i % 4]) if i % 4 else rgb(hc)
        add(lock(w * 1.3 * u, ln * u, 0.34 * u, curl, col), hm @ T(x * u, y * u, z * u) @ Ry(turn) @ Rx(lean), bias=-0.05 if z > 0.55 else -0.02)
    if st == 'buns':
        for s in (-1, 1):
            add(smooth(sphere(0.32 * u, hc, nu=14, nv=8), 'sph'), hm @ T(s * 0.52 * u, hh / 2 + 0.3 * u, -0.08 * u), bias=-0.02)
    if st == 'ponytail':
        add(rcyl(0.62 * u, 1.35 * u, 0.5 * u, darker(hc, 0.94), rc=0.24 * u, rb=0.2 * u, top=1.0), hm @ T(0, -0.2 * u, -hd / 2 - 0.42 * u) @ Rx(0.28), bias=-0.02)
        add(rbox(0.3 * u, 0.2 * u, 0.2 * u, L.get('tie', '#ff4f8a'), r=0.07 * u, seg=1), hm @ T(0, 0.42 * u, -hd / 2 - 0.12 * u), bias=-0.03)


def _headwear(add, L, hm, u, hw, hh, hd, acc):
    if 'cap' in acc:
        cc = L.get('cap', '#b8322c')
        bz = -1 if L.get('cap_back') else 1
        crown = add(rcyl(hw + 0.12 * u, 0.5 * u, hd + 0.12 * u, cc, rc=0.52 * u, rb=0.3 * u), hm @ T(0, hh / 2 + 0.12 * u, 0), bias=-0.03)
        add(rcyl(hw + 0.15 * u, 0.12 * u, hd + 0.15 * u, darker(cc, 0.75), rc=0.53 * u, rb=0.04 * u), hm @ T(0, hh / 2 - 0.1 * u, 0), bias=-0.035)
        add(rcyl(hw * 0.92, 0.07 * u, 0.7 * u, darker(cc, 0.85), rc=0.33 * u, rb=0.03 * u), hm @ T(0, hh / 2 - 0.1 * u, bz * (hd / 2 + 0.22 * u)) @ Rx(bz * 0.12), bias=-0.05)
        if L.get('badge') and bz > 0:
            crown.decals = {'front': [(star_pts(0, 0.0, 0.13 * u), rgb(L['badge']), True, 'matte')]}
    if 'tophat' in acc:
        cc = L.get('tophat', '#1b1b27')
        add(rcyl(hw + 0.6 * u, 0.09 * u, hd + 0.6 * u, cc, rc=0.9 * u, rb=0.04 * u, n=8), hm @ T(0, hh / 2 + 0.02 * u, 0), bias=-0.03)
        add(rcyl(hw * 0.86, 0.95 * u, hd * 0.86, cc, rc=0.5 * u, rb=0.06 * u, n=8), hm @ T(0, hh / 2 + 0.52 * u, 0), bias=-0.03)
        add(rcyl(hw * 0.89, 0.18 * u, hd * 0.89, '#c0392b', rc=0.51 * u, rb=0.03 * u, n=8), hm @ T(0, hh / 2 + 0.16 * u, 0), bias=-0.04)
    if 'crown' in acc:                           # sits on the hair, a little tilted
        cc = L.get('crown', '#ffc81e')
        cm = hm @ T(0.06 * u, hh / 2 + 0.34 * u, 0.05 * u) @ Rz(-0.1)
        add(rcyl(1.06 * u, 0.26 * u, 1.0 * u, cc, rc=0.42 * u, rb=0.04 * u, n=8), cm, mat='matte', bias=-0.06).decals = {
            'front': [(faces.ellipse(0, 0, 0.09 * u, 0.09 * u, 16), rgb(L.get('gem', '#e5263a')), True, 'matte')]}
        for i, (x, z) in enumerate(((-0.42, 0.34), (0, 0.44), (0.42, 0.34), (0.42, -0.3), (0, -0.42), (-0.42, -0.3))):
            add(rbox(0.24 * u, 0.24 * u, 0.09 * u, cc, r=0.02 * u, seg=1), cm @ T(x * u, 0.15 * u, z * u) @ Rz(0.785), mat='matte', bias=-0.055 if z > 0 else -0.045)
            add(sphere(0.06 * u, cc, nu=8, nv=5), cm @ T(x * u, 0.36 * u, z * u), mat='matte', bias=-0.06 if z > 0 else -0.045)
    if 'beanie' in acc:
        cc = L.get('beanie', '#3a5a7a')
        add(rcyl(hw + 0.12 * u, 0.72 * u, hd + 0.12 * u, cc, rc=0.62 * u, rb=0.52 * u, n=8, seg=5), hm @ T(0, hh / 2 + 0.2 * u, 0), bias=-0.03)
        roll = add(rcyl(hw + 0.3 * u, 0.36 * u, hd + 0.3 * u, darker(cc, 0.93), rc=0.7 * u, rb=0.16 * u, n=8), hm @ T(0, hh / 2 - 0.08 * u, 0), bias=-0.05)
        if L.get('beanie_text'):
            roll.decals = {'front': [({'text': L['beanie_text'], 'size': 0.24 * u, 'x': 0.0, 'y': 0.0}, rgb(L.get('accent', '#ffffff')), True, 'matte')]}
            roll.decals_last = True
    if 'headphones' in acc:
        c = L.get('headphones', '#20242c')
        add(rbox(0.18 * u, 0.15 * u, 0.3 * u, c, r=0.06 * u, seg=1), hm @ T(0, hh / 2 + 0.36 * u, 0), mat='plastic', bias=-0.05)
        for s in (-1, 1):
            add(rbox(0.12 * u, 0.85 * u, 0.15 * u, c, r=0.05 * u, seg=1), hm @ T(s * (hw / 2 + 0.07 * u), hh / 2 + 0.05 * u, 0),
                mat='plastic', bias=-0.04)
            add(rbox(0.2 * u, 0.5 * u, 0.5 * u, c, r=0.12 * u, seg=2), hm @ T(s * (hw / 2 + 0.1 * u), -0.05 * u, 0),
                mat='plastic', bias=-0.04)
    if 'helmet' in acc:
        c = L.get('helmet', '#f2f3f6')
        add(rbox(hw + 0.35 * u, 0.3 * u, hd + 0.35 * u, c, r=0.15 * u, seg=2), hm @ T(0, hh / 2 + 0.15 * u, 0), mat='plastic',
            bias=-0.03)
        add(rbox(hw + 0.35 * u, hh + 0.2 * u, 0.2 * u, c, r=0.1 * u, seg=1), hm @ T(0, 0.0, -hd / 2 - 0.12 * u), mat='plastic')
        for s in (-1, 1):
            add(rbox(0.18 * u, hh + 0.2 * u, hd + 0.3 * u, c, r=0.08 * u, seg=1), hm @ T(s * (hw / 2 + 0.1 * u), 0, 0.02 * u),
                mat='plastic', bias=-0.02)
        add(rbox(hw + 0.35 * u, 0.18 * u, hd + 0.3 * u, '#d08a2a', r=0.06 * u, seg=1), hm @ T(0, -hh / 2 - 0.08 * u, 0.02 * u),
            mat='metal')
    if 'antennae' in acc:
        c, g = L.get('antennae', '#7fc85a'), L.get('glow', '#a0ffe0')
        for s in (-1, 1):
            add(cylinder(0.03 * u, 0.7 * u, c, n=8), hm @ T(s * 0.3 * u, hh / 2, 0) @ Rz(-s * 0.25), mat='plastic')
            add(sphere(0.12 * u, g, nu=10, nv=6), hm @ T(s * (0.3 + 0.17) * u, hh / 2 + 0.68 * u, 0), mat='glow')


def anchor(look, p, part):
    """World matrix where a thing hangs from a character: feet, back, head, hand, chest, above."""
    D = dims(look)
    u, sc = D['u'], look.get('scale', 1.0)
    root = T(p['x'], p['lift'], p['z']) @ Ry(p['yaw'])
    if part == 'feet':
        return root
    upper = root @ T(0, D['leg'] + min(p['bob'], 0.0) * sc, 0) @ Rx(p['pitch']) @ Rz(p['sway']) @ Ry(p['twist'])
    if part == 'back':
        return upper @ T(0, 0.2 * u, -0.75 * u)
    if part == 'chest':
        return upper @ T(0, 0.4 * u, 0.75 * u)
    if part == 'hand':
        am = upper @ T(-1.5 * u, 1.5 * u, 0) @ Rz(-p['outR']) @ Rx(-p['armR'])
        q = (am @ T(0, -1.5 * u - 0.03, 0.2 * u))[:3, 3]
        return T(*q) @ Ry(p['yaw'] + p['twist'])
    hm = upper @ T(0, 2 * u + D['gap'] + D['hh'], 0)
    if part == 'above':
        q = hm[:3, 3]
        return T(q[0], q[1] + 0.35 * u, q[2]) @ Ry(p['yaw'])
    return upper @ T(0, 2 * u + D['gap'], 0) @ Ry(p['headYaw']) @ Rx(p['headPitch']) @ Rz(p['headRoll']) @ T(0, D['hh'] + 0.18 * u, 0)


def head_pos(look, p):
    L = look if isinstance(look, dict) else look_of(look)
    D = dims(L)
    root = T(p['x'], p['lift'], p['z']) @ Ry(p['yaw'])
    up = root @ T(0, D['leg'] + p['bob'], 0) @ Rx(p['pitch'])
    return (up @ np.array([0, 2 * D['u'] + D['gap'] + D['hh'] / 2, 0, 1]))[:3]


def height(look):
    L = look if isinstance(look, dict) else look_of(look)
    D = dims(L)
    return D['leg'] + 2 * D['u'] + D['gap'] + D['hh']
