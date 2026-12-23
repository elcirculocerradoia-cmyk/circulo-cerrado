"""Things: objects a story needs (a kite, a clock, wheels...). Ready-made ones in READY, and new ones that the storyboard
builds from simple parts. They can stay in a place, move with the words, or be attached to a character.

storyboard.json:
  "objects": {"robot": {"parts": [{"shape": "box", "size": [0.4, 0.5, 0.3], "at": [0, 0.3, 0], "col": "#8a93a5"}, ...]}}
  "things":  [{"id": "kite", "obj": "kite", "keys": [{"w": 4, "at": [1, 0.8, 0]}, {"w": 9, "at": [2, 3, -2]}]},
              {"id": "wheels", "obj": "skateboard", "on": "milo", "part": "feet", "w": 12}]"""
import math

import numpy as np

from .deferred import rbox, smooth
from .mesh import Obj, Rx, Ry, Rz, T, cone, cylinder, hexc, prism, sphere

SHAPES = ('box', 'ball', 'cyl', 'cone', 'wedge')
PARTS = ('feet', 'back', 'head', 'hand', 'chest', 'above')
MAX_PARTS = 30
_MESH = {}


def B(w, h, d, x, y, z, col, r=0.02, mat='plastic', rot=(0, 0, 0), text=None, ink='#1e2230', ts=0.12):
    p = dict(shape='box', size=[w, h, d], at=[x, y, z], col=col, r=r, mat=mat, rot=list(rot))
    if text:
        p.update(text=text, ink=ink, text_size=ts)
    return p


def O(r, x, y, z, col, mat='plastic'):
    return dict(shape='ball', size=[r], at=[x, y, z], col=col, mat=mat)


def C(r, h, x, y, z, col, rot=(0, 0, 0), mat='plastic'):
    """Cylinder centred at (x, y, z); upright unless rotated."""
    return dict(shape='cyl', size=[r, h], at=[x, y, z], col=col, mat=mat, rot=list(rot))


def K(r, h, x, y, z, col, rot=(0, 0, 0), mat='plastic'):
    return dict(shape='cone', size=[r, h], at=[x, y, z], col=col, mat=mat, rot=list(rot))


def _wheel(r, x, y, z, w=0.08, col='#1e1f22'):
    return [C(r, w, x, y, z, col, (0, 0, 90)), C(r * 0.45, w + 0.02, x, y, z, '#e8e4da', (0, 0, 90))]


def _wheel_x(r, x, y, z, w=0.07):
    return [C(r, w, x, y, z, '#1e1f22', (90, 0, 0)), C(r * 0.45, w + 0.02, x, y, z, '#e8e4da', (90, 0, 0))]


def _bricks(x):
    """A shoe made of bricks: pale mortar and three rows of separate bricks."""
    out = [B(0.262, 0.3, 0.45, x, 0.15, 0.05, '#e8ddd0', r=0.0, mat='matte')]
    for r, (nx, nz) in enumerate(((2, 2), (1, 3), (2, 2))):
        w, d = 0.31 / nx, 0.5 / nz
        for i in range(nx):
            for k in range(nz):
                out.append(B(w - 0.022, 0.082, d - 0.022, x - 0.155 + w * (i + 0.5), 0.052 + 0.104 * r, -0.2 + d * (k + 0.5),
                             ('#c4452c', '#a83a26', '#d3573a')[(r + i + k) % 3], r=0.008, mat='matte'))
    return out


# origin: bottom centre, front toward +z, metres (a child is ~1.4 m tall)
READY = {
    'kite': [B(0.62, 0.62, 0.03, 0, 0.45, 0, '#ff3f6e', rot=(0, 0, 45)), B(0.31, 0.31, 0.04, 0, 0.67, 0.003, '#ffd23a', rot=(0, 0, 45)),
             B(0.02, 0.5, 0.02, 0, -0.2, 0, '#ffffff', r=0), B(0.16, 0.07, 0.03, 0, -0.12, 0, '#3aa5ff'), B(0.16, 0.07, 0.03, 0, -0.32, 0, '#ffd23a')],
    'clock': [C(0.5, 0.12, 0, 0.55, 0, '#8a5a34', (90, 0, 0), 'wood'), C(0.43, 0.15, 0, 0.55, 0, '#fbf8ee', (90, 0, 0)),
              B(0.05, 0.3, 0.03, 0, 0.68, 0.09, '#1e2230'), B(0.24, 0.05, 0.03, 0.1, 0.55, 0.09, '#d8402f')],
    'digital_clock': [B(1.0, 0.45, 0.2, 0, 0.25, 0, '#1c1e24', r=0.05, text='11:59', ink='#ff4a3a', ts=0.3)],
    'hourglass': [B(0.5, 0.07, 0.4, 0, 0.04, 0, '#8a5a34', mat='wood'), B(0.5, 0.07, 0.4, 0, 0.92, 0, '#8a5a34', mat='wood'),
                  K(0.2, 0.42, 0, 0.07, 0, '#ffd98a'), K(0.2, 0.42, 0, 0.9, 0, '#bfe6ff', (180, 0, 0)),
                  C(0.02, 0.82, 0.21, 0.48, 0, '#8a5a34'), C(0.02, 0.82, -0.21, 0.48, 0, '#8a5a34')],
    'skateboard': [B(0.62, 0.06, 1.35, 0, 0.2, 0, '#ff5a2a', r=0.03)] + _wheel(0.13, 0.27, 0.13, 0.45) + _wheel(0.13, -0.27, 0.13, 0.45)
    + _wheel(0.13, 0.27, 0.13, -0.45) + _wheel(0.13, -0.27, 0.13, -0.45),
    'bike': _wheel_x(0.33, 0.55, 0.33, 0) + _wheel_x(0.33, -0.55, 0.33, 0) + [
        B(0.75, 0.06, 0.06, 0.05, 0.72, 0, '#2f7fe0'), B(0.06, 0.5, 0.06, 0.45, 0.62, 0, '#2f7fe0', rot=(0, 0, 14)),
        B(0.06, 0.55, 0.06, -0.3, 0.6, 0, '#2f7fe0', rot=(0, 0, -20)), B(0.3, 0.07, 0.18, -0.35, 0.92, 0, '#1e1f22'),
        B(0.06, 0.06, 0.5, 0.42, 0.95, 0, '#1e1f22')],
    'balloon': [O(0.28, 0, 1.15, 0, '#ff3f4f'), K(0.05, 0.07, 0, 0.84, 0, '#ff3f4f'), B(0.012, 0.85, 0.012, 0, 0.42, 0, '#ffffff', r=0)],
    'photo': [B(0.8, 0.62, 0.05, 0, 0.32, 0, '#c9a24a', mat='wood'), B(0.68, 0.5, 0.06, 0, 0.32, 0.003, '#a9d4ff'),
              B(0.18, 0.18, 0.05, -0.15, 0.35, 0.02, '#e8c9a8'), B(0.2, 0.06, 0.055, -0.15, 0.45, 0.02, '#f0821e'), B(0.22, 0.16, 0.05, -0.15, 0.17, 0.02, '#3fae49'),
              B(0.18, 0.18, 0.05, 0.15, 0.35, 0.02, '#c98f63'), B(0.2, 0.06, 0.055, 0.15, 0.45, 0.02, '#9b4dff'), B(0.22, 0.16, 0.05, 0.15, 0.17, 0.02, '#ffd23f')],
    'photo_zoe': [B(0.8, 0.62, 0.05, 0, 0.32, 0, '#c9a24a', mat='wood'), B(0.68, 0.5, 0.06, 0, 0.32, 0.003, '#a9d4ff'),
                  B(0.18, 0.18, 0.05, 0.15, 0.35, 0.02, '#c98f63'), B(0.2, 0.06, 0.055, 0.15, 0.45, 0.02, '#9b4dff'), B(0.22, 0.16, 0.05, 0.15, 0.17, 0.02, '#ffd23f')],
    'photo_milo': [B(0.8, 0.62, 0.05, 0, 0.32, 0, '#c9a24a', mat='wood'), B(0.68, 0.5, 0.06, 0, 0.32, 0.003, '#a9d4ff'),
                   B(0.18, 0.18, 0.05, -0.15, 0.35, 0.02, '#e8c9a8'), B(0.2, 0.06, 0.055, -0.15, 0.45, 0.02, '#f0821e'), B(0.22, 0.16, 0.05, -0.15, 0.17, 0.02, '#3fae49')],
    'door': [B(1.25, 2.35, 0.12, 0, 1.17, -0.03, '#f1efe8'), B(1.0, 2.15, 0.14, 0, 1.08, 0, '#8a2830', mat='wood'),
             B(0.7, 0.75, 0.16, 0, 1.6, 0, '#a3363f', mat='wood'), B(0.7, 0.75, 0.16, 0, 0.6, 0, '#a3363f', mat='wood'), O(0.06, 0.38, 1.1, 0.1, '#e6be3c', 'metal')],
    'suitcase': [B(0.8, 0.55, 0.28, 0, 0.3, 0, '#b0632c', r=0.05), B(0.08, 0.57, 0.3, -0.22, 0.3, 0, '#6b3a1c'), B(0.08, 0.57, 0.3, 0.22, 0.3, 0, '#6b3a1c'),
                 B(0.26, 0.05, 0.06, 0, 0.66, 0, '#6b3a1c')],
    'key': [C(0.16, 0.05, 0, 0.62, 0, '#ffcf3a', (90, 0, 0), 'metal'), C(0.08, 0.07, 0, 0.62, 0, '#6b4a10', (90, 0, 0)), B(0.07, 0.5, 0.05, 0, 0.26, 0, '#ffcf3a', mat='metal'),
            B(0.16, 0.06, 0.05, 0.08, 0.05, 0, '#ffcf3a', mat='metal'), B(0.12, 0.06, 0.05, 0.07, 0.16, 0, '#ffcf3a', mat='metal')],
    'gift': [B(0.6, 0.5, 0.6, 0, 0.25, 0, '#e5344a', r=0.03), B(0.12, 0.52, 0.62, 0, 0.255, 0, '#ffd23a'), B(0.62, 0.52, 0.12, 0, 0.255, 0, '#ffd23a'),
             B(0.22, 0.12, 0.1, -0.12, 0.57, 0, '#ffd23a', r=0.04, rot=(0, 0, 25)), B(0.22, 0.12, 0.1, 0.12, 0.57, 0, '#ffd23a', r=0.04, rot=(0, 0, -25))],
    'heart': [O(0.17, -0.13, 0.42, 0, '#ff3a5c'), O(0.17, 0.13, 0.42, 0, '#ff3a5c'), B(0.33, 0.33, 0.22, 0, 0.3, 0, '#ff3a5c', r=0.05, rot=(0, 0, 45))],
    'star': [B(0.36, 0.36, 0.12, 0, 0.3, 0, '#ffd23a', mat='glow'), B(0.36, 0.36, 0.12, 0, 0.3, 0, '#ffd23a', rot=(0, 0, 45), mat='glow')],
    'cake': [C(0.42, 0.24, 0, 0.12, 0, '#ff9ab8'), C(0.3, 0.2, 0, 0.34, 0, '#fff4e4'), B(0.04, 0.16, 0.04, 0, 0.52, 0, '#3aa5ff'), O(0.045, 0, 0.64, 0, '#ffb02a', 'glow'),
             B(0.04, 0.16, 0.04, 0.16, 0.52, 0, '#ffd23a'), O(0.045, 0.16, 0.64, 0, '#ffb02a', 'glow'), B(0.04, 0.16, 0.04, -0.16, 0.52, 0, '#3aa55a'), O(0.045, -0.16, 0.64, 0, '#ffb02a', 'glow')],
    'lantern': [B(0.3, 0.06, 0.3, 0, 0.03, 0, '#2a2d34', mat='metal'), B(0.22, 0.3, 0.22, 0, 0.21, 0, '#ffcf6a', mat='glow'), B(0.32, 0.07, 0.32, 0, 0.39, 0, '#2a2d34', mat='metal'),
                B(0.16, 0.03, 0.03, 0, 0.52, 0, '#2a2d34', mat='metal')],
    'mirror': [B(0.95, 1.7, 0.08, 0, 0.95, 0, '#c9a24a', mat='wood'), B(0.8, 1.52, 0.1, 0, 0.95, 0, '#bfe0f2', mat='glass')],
    'book': [B(0.5, 0.66, 0.12, 0, 0.35, 0, '#6b2fa0', r=0.02), B(0.46, 0.6, 0.13, 0.03, 0.35, 0, '#f6f0dc', r=0.0), B(0.5, 0.66, 0.02, 0, 0.35, 0.07, '#6b2fa0', text='RULES', ink='#ffd23a', ts=0.12)],
    'notice': [B(0.95, 1.15, 0.03, 0, 0.6, 0, '#f6efd8', r=0.0, mat='matte', text='NEW RULE', ink='#b3201f', ts=0.17), O(0.035, 0, 1.1, 0.03, '#d8402f')],
    'letter': [B(0.6, 0.4, 0.03, 0, 0.2, 0, '#fbf6e6', r=0.0, mat='matte'), O(0.05, 0, 0.2, 0.02, '#d8402f')],
    'phone': [B(0.34, 0.66, 0.05, 0, 0.33, 0, '#1c1e24', r=0.03), B(0.29, 0.56, 0.06, 0, 0.33, 0, '#6ab0ff', r=0.0, mat='glow')],
    'umbrella': [K(0.75, 0.38, 0, 1.45, 0, '#e5344a'), C(0.025, 1.4, 0, 0.75, 0, '#3a3f4a')],
    'chicken': [B(0.3, 0.28, 0.42, 0, 0.34, 0, '#ffffff', r=0.06), B(0.2, 0.26, 0.2, 0, 0.58, 0.16, '#ffffff', r=0.04), B(0.08, 0.06, 0.1, 0, 0.58, 0.3, '#ff9a2a', r=0.01),
                B(0.06, 0.1, 0.14, 0, 0.75, 0.16, '#e5344a', r=0.01), B(0.03, 0.05, 0.02, 0.07, 0.64, 0.265, '#111111', r=0), B(0.03, 0.05, 0.02, -0.07, 0.64, 0.265, '#111111', r=0),
                B(0.04, 0.2, 0.04, 0.08, 0.1, 0, '#ff9a2a', r=0), B(0.04, 0.2, 0.04, -0.08, 0.1, 0, '#ff9a2a', r=0)],
    'dog': [B(0.34, 0.32, 0.65, 0, 0.42, 0, '#c98a4a', r=0.05), B(0.34, 0.32, 0.3, 0, 0.7, 0.36, '#c98a4a', r=0.05), B(0.18, 0.14, 0.16, 0, 0.63, 0.56, '#f0d8b4', r=0.03), B(0.08, 0.06, 0.04, 0, 0.68, 0.65, '#1e1a18', r=0.01),
            B(0.09, 0.24, 0.12, 0.2, 0.72, 0.34, '#7a4a22', r=0.02), B(0.09, 0.24, 0.12, -0.2, 0.72, 0.34, '#7a4a22', r=0.02), B(0.05, 0.06, 0.02, 0.09, 0.77, 0.515, '#111111', r=0), B(0.05, 0.06, 0.02, -0.09, 0.77, 0.515, '#111111', r=0),
            B(0.1, 0.28, 0.1, 0.1, 0.14, 0.22, '#c98a4a'), B(0.1, 0.28, 0.1, -0.1, 0.14, 0.22, '#c98a4a'), B(0.1, 0.28, 0.1, 0.1, 0.14, -0.22, '#c98a4a'), B(0.1, 0.28, 0.1, -0.1, 0.14, -0.22, '#c98a4a'),
            B(0.07, 0.07, 0.3, 0, 0.62, -0.42, '#c98a4a', rot=(35, 0, 0))],
    'cat': [B(0.26, 0.26, 0.5, 0, 0.34, 0, '#3a3a44', r=0.05), B(0.3, 0.27, 0.25, 0, 0.58, 0.28, '#3a3a44', r=0.04), K(0.07, 0.13, 0.1, 0.7, 0.28, '#3a3a44'), K(0.07, 0.13, -0.1, 0.7, 0.28, '#3a3a44'),
            B(0.06, 0.07, 0.02, 0.08, 0.61, 0.41, '#9aff7a', r=0, mat='glow'), B(0.06, 0.07, 0.02, -0.08, 0.61, 0.41, '#9aff7a', r=0, mat='glow'), B(0.08, 0.22, 0.08, 0.08, 0.11, 0.16, '#3a3a44'), B(0.08, 0.22, 0.08, -0.08, 0.11, 0.16, '#3a3a44'),
            B(0.08, 0.22, 0.08, 0.08, 0.11, -0.16, '#3a3a44'), B(0.08, 0.22, 0.08, -0.08, 0.11, -0.16, '#3a3a44'), B(0.06, 0.4, 0.06, 0, 0.6, -0.26, '#3a3a44', rot=(-15, 0, 0))],
    'ghost': [B(0.6, 0.85, 0.45, 0, 0.75, 0, '#eaf6ff', r=0.18, mat='plastic'), B(0.1, 0.16, 0.03, 0.13, 0.9, 0.22, '#1a2236', r=0.01), B(0.1, 0.16, 0.03, -0.13, 0.9, 0.22, '#1a2236', r=0.01), B(0.14, 0.1, 0.03, 0, 0.68, 0.22, '#1a2236', r=0.01),
              O(0.11, -0.2, 0.32, 0, '#eaf6ff'), O(0.11, 0, 0.3, 0, '#eaf6ff'), O(0.11, 0.2, 0.32, 0, '#eaf6ff')],
    'bubble': [O(0.24, 0, 0.62, 0, '#ffffff'), O(0.2, 0.28, 0.58, 0, '#ffffff'), O(0.2, -0.28, 0.58, 0, '#ffffff'), O(0.18, 0.12, 0.76, 0, '#ffffff'), O(0.07, -0.14, 0.27, 0, '#ffffff'), O(0.04, -0.2, 0.12, 0, '#ffffff')],
    'question': [B(0.32, 0.11, 0.12, 0, 0.84, 0, '#ffd23a', mat='glow'), B(0.11, 0.3, 0.12, 0.16, 0.72, 0, '#ffd23a', mat='glow'), B(0.24, 0.11, 0.12, 0.09, 0.55, 0, '#ffd23a', mat='glow'), B(0.11, 0.22, 0.12, 0, 0.42, 0, '#ffd23a', mat='glow'), B(0.12, 0.12, 0.12, 0, 0.16, 0, '#ffd23a', mat='glow')],
    'alert': [B(0.14, 0.52, 0.12, 0, 0.58, 0, '#ff3a3a', mat='glow'), B(0.14, 0.14, 0.12, 0, 0.15, 0, '#ff3a3a', mat='glow')],
    'arrow': [K(0.2, 0.32, 0, 0.32, 0, '#ff3a3a', (180, 0, 0), 'glow'), B(0.14, 0.4, 0.14, 0, 0.5, 0, '#ff3a3a', mat='glow')],
    'fan': [C(1.15, 0.1, 0, 0.05, 0, '#2a3140', mat='metal'), C(1.0, 0.06, 0, 0.1, 0, '#8fa3b8', mat='metal')]
    + [B(0.92, 0.05, 0.42, 0.5 * math.cos(a), 0.2, -0.5 * math.sin(a), '#ffffff', r=0.01, rot=(0, math.degrees(a), 0)) for a in (0.0, math.pi / 2, math.pi, 1.5 * math.pi)]
    + [C(0.2, 0.16, 0, 0.24, 0, '#ff4f5e')],
    'plug': [B(0.3, 0.3, 0.2, 0, 0.3, 0, '#ffb92e', r=0.04), B(0.05, 0.16, 0.05, -0.07, 0.52, 0, '#d8dbe2', mat='metal'), B(0.05, 0.16, 0.05, 0.07, 0.52, 0, '#d8dbe2', mat='metal'), C(0.03, 0.3, 0, 0.08, 0, '#1e1f22')],
    'bell': [C(0.46, 0.1, 0, 0.17, 0, '#e09a12', mat='metal'), C(0.39, 0.12, 0, 0.27, 0, '#ffc62e', mat='metal'), C(0.335, 0.32, 0, 0.47, 0, '#ffc62e', mat='metal'),
             O(0.315, 0, 0.63, 0, '#ffc62e', 'metal'), O(0.11, 0, 0.08, 0, '#8a5a10', 'metal'), C(0.06, 0.12, 0, 0.97, 0, '#8a5a10', mat='metal')],
    'weight': [B(0.62, 0.3, 0.34, 0, 0.15, 0, '#2a2e38', r=0.04, text='100 KG', ink='#ffffff', ts=0.14), B(0.46, 0.14, 0.28, 0, 0.36, 0, '#2a2e38', r=0.04),
               B(0.07, 0.2, 0.08, -0.13, 0.5, 0, '#8a93a5', mat='metal'), B(0.07, 0.2, 0.08, 0.13, 0.5, 0, '#8a93a5', mat='metal'), B(0.33, 0.07, 0.08, 0, 0.6, 0, '#8a93a5', mat='metal')],
    'siren': [C(0.05, 2.0, 0, 1.0, 0, '#55585f', mat='metal'), B(0.3, 0.3, 0.3, 0, 2.05, 0, '#e8323c'), C(0.2, 0.35, 0, 2.05, 0.3, '#23252c', (90, 0, 0)), O(0.12, 0, 2.28, 0, '#ff5a4a', 'glow')],
    'brick_shoes': [q for x in (-0.165, 0.165) for q in _bricks(x)],
    'sandwich': [B(0.5, 0.1, 0.4, 0, 0.05, 0, '#e8b872', r=0.03), B(0.54, 0.05, 0.44, 0, 0.12, 0, '#4fc44a', r=0.01), B(0.5, 0.05, 0.4, 0, 0.17, 0, '#ffcf3a', r=0.01), B(0.5, 0.1, 0.4, 0, 0.25, 0, '#e8b872', r=0.03)],
    'trampoline': [C(0.95, 0.08, 0, 0.42, 0, '#2f7fe0'), C(0.82, 0.1, 0, 0.42, 0, '#16181e')] + [C(0.04, 0.42, x, 0.21, z, '#8a93a5', mat='metal') for x in (-0.6, 0.6) for z in (-0.6, 0.6)],
    'bucket': [C(0.26, 0.5, 0, 0.25, 0, '#8fa3b8', mat='metal'), C(0.23, 0.04, 0, 0.5, 0, '#ff8a1e'), B(0.3, 0.2, 0.04, 0, 0.25, 0.26, '#ffffff', r=0.0, text='PAINT', ink='#1e2230', ts=0.08)],
    'throne': [B(1.0, 0.5, 0.9, 0, 0.25, 0, '#8a1f2f', r=0.04), B(1.0, 1.7, 0.18, 0, 0.95, -0.4, '#c9a24a', r=0.04), B(0.78, 1.2, 0.2, 0, 1.05, -0.38, '#8a1f2f', r=0.04)],
    'cage': [B(1.4, 0.08, 1.4, 0, 0.04, 0, '#3a3f4a', mat='metal'), B(1.4, 0.1, 1.4, 0, 1.95, 0, '#3a3f4a', mat='metal')] + [C(0.03, 1.9, x, 1.0, z, '#8a93a5', mat='metal') for x in (-0.65, -0.22, 0.22, 0.65) for z in (-0.65, 0.65)],
}


for _n, _xs in (('photo', (-0.15, 0.15)), ('photo_zoe', (0.15,)), ('photo_milo', (-0.15,))):              # eyes and smiles
    for _x in _xs:
        READY[_n] += [B(0.025, 0.045, 0.02, _x + s, 0.36, 0.045, '#1a1616', r=0) for s in (-0.04, 0.04)] + [B(0.07, 0.015, 0.02, _x, 0.3, 0.045, '#7a2a2a', r=0)]
for _n in ('photo', 'photo_zoe', 'photo_milo', 'clock', 'door', 'book', 'mirror'):       # flat, seen from the front: back to front
    for _i, _p in enumerate(READY[_n]):
        _p['bias'] = -0.08 * _i


def names():
    return sorted(READY)


def check_parts(name, spec):
    """List of problems of one entry of "objects" (sizes, numbers, colours)."""
    errs = []
    parts = spec.get('parts') if isinstance(spec, dict) else None
    if not isinstance(parts, list) or not 0 < len(parts) <= MAX_PARTS:
        return ['objects %r: needs "parts", a list of 1-%d parts' % (name, MAX_PARTS)]

    def num(v, lo, hi):
        return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and lo <= v <= hi
    for i, p in enumerate(parts):
        tag = 'objects %r part %d' % (name, i)
        if not isinstance(p, dict) or p.get('shape', 'box') not in SHAPES:
            errs.append('%s: shape must be one of %s' % (tag, ', '.join(SHAPES)))
            continue
        need = {'box': 3, 'wedge': 3, 'ball': 1, 'cyl': 2, 'cone': 2}[p.get('shape', 'box')]
        sz = p.get('size')
        if not (isinstance(sz, list) and len(sz) == need and all(num(v, 0.004, 12) for v in sz)):
            errs.append('%s: size needs %d numbers in metres' % (tag, need))
        for k in ('at', 'rot'):
            v = p.get(k, [0, 0, 0])
            if not (isinstance(v, list) and len(v) == 3 and all(num(q, -400, 400) for q in v)):
                errs.append('%s: %s needs [x, y, z]' % (tag, k))
        try:
            hexc(p.get('col', '#ffffff'))
        except Exception:
            errs.append('%s: col must be "#rrggbb"' % tag)
        if p.get('mat', 'plastic') not in ('plastic', 'paint', 'matte', 'metal', 'wood', 'glow', 'glass', 'brick'):
            errs.append('%s: unknown mat %r' % (tag, p.get('mat')))
        if len(str(p.get('text', ''))) > 24:
            errs.append('%s: text longer than 24 characters' % tag)
    return errs


def parts_of(obj, objects):
    return (objects or {}).get(obj, {}).get('parts') or READY.get(obj)


def extent(parts):
    """(width, bottom, top) of an object at scale 1."""
    lo, hi, wd = 1e9, -1e9, 0.0
    for p in parts:
        s, (x, y, _) = p['size'], p.get('at', [0, 0, 0])
        sh = p.get('shape', 'box')
        if sh in ('box', 'wedge'):
            rx, ry = s[0] / 2, s[1] / 2
            a = math.radians(p.get('rot', [0, 0, 0])[2])
            rx, ry = abs(rx * math.cos(a)) + abs(ry * math.sin(a)), abs(rx * math.sin(a)) + abs(ry * math.cos(a))
        elif sh == 'ball':
            rx = ry = s[0]
        else:
            flat = any(abs(v) % 180 > 45 for v in p.get('rot', [0, 0, 0]))
            rx, ry = s[0], (s[0] if flat else s[1] / 2)
            if sh == 'cone':
                y, ry = y + s[1] / 2 * (-1 if flat or abs(p.get('rot', [0, 0, 0])[0]) > 90 else 1), s[1] / 2
        lo, hi, wd = min(lo, y - ry), max(hi, y + ry), max(wd, abs(x) + rx)
    return 2 * wd, lo, hi


def _mesh(p, k):
    s = [round(v * k, 4) for v in p['size']]
    sh, col = p.get('shape', 'box'), p.get('col', '#ffffff')
    key = (sh, tuple(s), col, round(p.get('r', 0.02) * k, 4))
    if key not in _MESH:
        if len(_MESH) > 3000:
            _MESH.clear()
        if sh == 'box':
            r = min(p.get('r', 0.02) * k, min(s) * 0.45)
            m = rbox(s[0], s[1], s[2], col, r=round(r, 4), seg=1 if r < 0.05 else 2)
        elif sh == 'wedge':
            m = prism(s[0], s[1], s[2], col)
        elif sh == 'ball':
            m = smooth(sphere(s[0], col, nu=14, nv=8), 'sph')
        elif sh == 'cone':
            m = cone(s[0], s[1], col, n=16)
        else:
            m = smooth(cylinder(s[0], s[1], col, n=18, y0=False), 'cyl')
        _MESH[key] = m
    return _MESH[key]


def build(parts, M, k=1.0, gid=None):
    """Objs of an object at matrix M and scale k (the scale goes into the mesh, so the light stays right)."""
    k = round(max(0.02, k) * 50) / 50 or 0.02
    out = []
    for p in parts:
        x, y, z = p.get('at', [0, 0, 0])
        rx, ry, rz = (math.radians(v) for v in p.get('rot', [0, 0, 0]))
        mat = p.get('mat', 'plastic')
        kw = {}
        if p.get('text') and p.get('shape', 'box') == 'box':
            words, w = str(p['text']), p['size'][0]
            size = min(p.get('text_size', 0.12), 1.22 * w / max(1, len(words)))
            kw['decals'] = {'front': [({'text': words, 'size': size * k, 'x': 0.0, 'y': 0.0}, hexc(p.get('ink', '#1e2230')),
                                       True, 'glow' if mat == 'glow' else 'paint')]}
        o = Obj(_mesh(p, k), M @ T(x * k, y * k, z * k) @ Ry(ry) @ Rz(rz) @ Rx(rx), group=gid, mat=mat, line=0, bias=p.get('bias', 0.0),
                shadow=mat != 'glow', contact=0.15 if y - 0.6 * p['size'][-1] < 0.05 else 0.0, **kw)
        o.ybands = None
        out.append(o)
    return out
