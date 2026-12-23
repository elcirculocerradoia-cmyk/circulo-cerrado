"""Decal faces for the square head. Units: metres on the head's front face (origin at its centre, +y up).
Two styles: 'classic' (small eyes, one highlight, thin brows) and 'cute' (bigger eyes, two highlights).
Expressions: neutral smile grin joy o shock sad cry angry sly worried love sleepy talk closed peek scream laugh."""
import math

import numpy as np

# brow tilt (+ inner end up), brow lift, mouth, eye height scale, eye style
EXPR = {
    'neutral': (0.0, 0.0, 'line_s', 1.0, 'open'),
    'smile': (0.0, 0.003, 'smile', 1.0, 'open'),
    'grin': (0.05, 0.006, 'grin', 1.0, 'open'),
    'joy': (0.1, 0.01, 'grin', 1.0, 'happy'),
    'o': (0.25, 0.016, 'o', 1.15, 'open'),
    'shock': (0.35, 0.024, 'O', 1.3, 'open'),
    'sad': (0.5, 0.0, 'frown', 0.95, 'open'),
    'cry': (0.6, 0.002, 'frown', 0.9, 'open'),
    'angry': (-0.55, -0.005, 'flat', 0.9, 'open'),
    'sly': (-0.25, 0.0, 'smirk', 0.65, 'open'),
    'worried': (0.45, 0.01, 'wobble', 1.05, 'open'),
    'love': (0.1, 0.008, 'grin', 1.0, 'heart'),
    'sleepy': (0.15, -0.004, 'line_s', 0.35, 'open'),
    'scream': (0.6, 0.02, 'scream', 1.15, 'open'),
    'laugh': (0.1, 0.012, 'laugh', 1.0, 'happy'),
    'talk': (0.05, 0.004, 'talk', 1.0, 'open'),
    'closed': (0.3, 0.0, 'wobble', 1.0, 'closed'),        # both eyes shut tight
    'peek': (0.1, 0.006, 'smirk', 1.0, 'peek'),            # one eye shut, the other looking
}
NAMES = sorted(EXPR)

HEART = np.array([[0, -0.07], [-0.07, 0.0], [-0.065, 0.045], [-0.035, 0.065], [0, 0.04], [0.035, 0.065], [0.065, 0.045],
                  [0.07, 0.0]])


def ellipse(cx, cy, rx, ry, n=18):
    t = np.linspace(0, 2 * math.pi, n, endpoint=False)
    return np.stack([cx + rx * np.cos(t), cy + ry * np.sin(t)], 1)


def thick(pts, w):
    pts = np.asarray(pts, float)
    d = np.gradient(pts, axis=0)
    n = np.stack([-d[:, 1], d[:, 0]], 1)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    return np.concatenate([pts + n * w / 2, (pts - n * w / 2)[::-1]])


def arc(cx, cy, w, sag, n=10):
    x = np.linspace(-w / 2, w / 2, n)
    return np.stack([cx + x, cy - sag * (1 - (2 * x / w) ** 2)], 1)


def face(expr='neutral', blink=0.0, look=(0, 0), style='classic', talk=0.0, cheeks=None, eye_col=(24, 22, 26),
         brow_col=(58, 40, 30)):
    """Decal list [(polygon, rgb, lit, material)] for the head front. talk: 0..1 mouth opening while speaking."""
    bt, lift, mouth, es, estyle = EXPR[expr if expr in EXPR else 'neutral']
    cute = style == 'cute'
    big = style == 'alien'
    out = []
    mc, white = (70, 30, 30), (250, 250, 250)
    ex0 = 0.05 if big else (0.043 if cute else 0.046)
    for s in (-1, 1):
        ex, ey = s * ex0, 0.016
        lx, ly = look[0] * 0.003, look[1] * 0.002
        if big:
            ry = 0.032 * (1 - 0.85 * blink)
            poly = ellipse(ex, ey, 0.024, ry, 20)
            poly[:, 0] += s * 0.006 * (poly[:, 1] - ey) / 0.032     # slanted almond eyes
            out.append((poly, (14, 14, 18), True, 'eye'))
            out.append((ellipse(ex - 0.008 + lx, ey + ry * 0.4, 0.006, 0.006 * min(1, ry / 0.02), 8), white, True, 'unlit'))
            continue
        if estyle == 'closed' or (estyle == 'peek' and s < 0):
            out.append((thick(arc(ex, ey - 0.002, 0.034, 0.006, 8), 0.0068), eye_col, True, 'eye'))
        elif estyle == 'happy' or blink > 0.8:
            out.append((thick(arc(ex, ey - 0.002, 0.03, -0.008 if estyle == 'happy' else 0.0, 8), 0.0062), eye_col, True,
                        'eye'))
        elif estyle == 'heart':
            out.append((HEART * 0.3 + (ex, ey), (214, 40, 70), True, 'matte'))
        elif expr in ('scream', 'shock'):           # round white eyes with a small pupil
            ry = 0.0225 * (1 - 0.85 * blink)
            out.append((ellipse(ex, ey, 0.0205, ry + 0.0025, 22), (28, 22, 26), True, 'eye'))
            out.append((ellipse(ex, ey, 0.0178, ry, 22), white, True, 'eye'))
            out.append((ellipse(ex + lx, ey + ly, 0.0085, min(0.0095, ry), 16), eye_col, True, 'eye'))
            out.append((ellipse(ex - 0.003 + lx, ey + 0.004, 0.0028, 0.0028 * min(1, ry / 0.014), 8), white, True, 'unlit'))
        else:
            rx = 0.0155 if cute else 0.0118
            ry = (0.024 if cute else 0.0175) * es * (1 - 0.85 * blink)
            out.append((ellipse(ex + lx, ey + ly, rx, ry), eye_col, True, 'eye'))
            hr = 0.005 if cute else 0.0035
            out.append((ellipse(ex - 0.004 + lx, ey + ry * 0.45, hr, hr * min(1, ry / 0.014), 8), white, True, 'unlit'))
            if cute:
                out.append((ellipse(ex + 0.005 + lx, ey - ry * 0.4, 0.0025, 0.0025, 6), white, True, 'unlit'))
        by = ey + 0.036 + lift * 0.8
        inner, outer = -s * 0.012 + ex, s * 0.017 + ex
        out.append((thick([(outer, by - 0.002), (inner, by + bt * 0.016)], 0.0072), brow_col, True, 'matte'))
        if expr == 'cry':
            tx = ex + s * 0.006
            out.append((np.array([[tx - 0.004, ey - 0.02], [tx + 0.004, ey - 0.02], [tx + 0.006, ey - 0.06],
                                  [tx, ey - 0.07], [tx - 0.006, ey - 0.06]]), (120, 190, 255), True, 'glass'))
    my = -0.05
    if mouth == 'talk':
        mouth = 'line_s' if talk < 0.15 else 'open'
    if mouth == 'open':
        k = 0.4 + 0.6 * talk
        out.append((ellipse(0, my - 0.004, 0.014, 0.011 * k + 0.002, 14), mc, True, 'matte'))
    elif mouth in ('smile', 'line_s'):
        w, sag = (0.036, 0.008) if mouth == 'smile' else (0.026, 0.004)
        out.append((thick(arc(0, my + 0.004, w, sag), 0.0055), mc, True, 'matte'))
    elif mouth == 'grin':
        top = np.array([[-0.026, my + 0.008], [0.026, my + 0.008]])
        bot = arc(0, my + 0.008, 0.052, 0.024, 12)[::-1]
        out.append((np.concatenate([top, bot]), mc, True, 'matte'))
        out.append((np.array([[-0.021, my + 0.007], [0.021, my + 0.007], [0.018, my - 0.0015], [-0.018, my - 0.0015]]),
                    (245, 245, 242), True, 'matte'))
    elif mouth == 'laugh':                       # open D: flat on top, teeth, tongue
        top, w = my + 0.016, 0.036
        a = np.linspace(0, math.pi, 18)
        out.append((np.stack([w * np.cos(a), top - 0.046 * np.sin(a)], 1), (58, 16, 22), True, 'matte'))
        out.append((ellipse(0, top - 0.034, 0.018, 0.009, 16), (235, 96, 110), True, 'matte'))
        out.append((np.array([[-w + 0.003, top - 0.001], [w - 0.003, top - 0.001], [w - 0.007, top - 0.012], [-w + 0.007, top - 0.012]]), (250, 250, 246), True, 'matte'))
    elif mouth == 'scream':                      # huge open mouth, wider at the bottom: black edge, red inside, teeth, tongue
        def hole(k):
            a = np.linspace(0, 2 * math.pi, 28, endpoint=False)
            x, y = np.cos(a), np.sin(a)
            x, y = np.sign(x) * np.abs(x) ** 0.7, np.sign(y) * np.abs(y) ** 0.7
            return np.stack([x * (0.027 - 0.005 * y) * k, my - 0.002 + y * 0.031 * k], 1)
        out.append((hole(1.0), (26, 14, 18), True, 'matte'))
        out.append((hole(0.84), (176, 26, 34), True, 'matte'))
        out.append((ellipse(0, my - 0.0185, 0.0165, 0.009, 16), (240, 92, 100), True, 'matte'))
        out.append((np.array([[-0.0155, my + 0.0225], [0.0155, my + 0.0225], [0.0165, my + 0.0145], [-0.0165, my + 0.0145]]), (250, 250, 246), True, 'matte'))
    elif mouth in ('o', 'O'):
        k = 1.0 if mouth == 'o' else 1.45
        out.append((ellipse(0, my - 0.004 * k, 0.009 * k, 0.012 * k), mc, True, 'matte'))
    elif mouth == 'frown':
        out.append((thick(arc(0, my - 0.008, 0.032, -0.008), 0.0055), mc, True, 'matte'))
    elif mouth == 'flat':
        out.append((thick([(-0.016, my), (0.016, my - 0.002)], 0.0055), mc, True, 'matte'))
    elif mouth == 'smirk':
        out.append((thick([(-0.018, my), (0.004, my - 0.001), (0.02, my + 0.008)], 0.0055), mc, True, 'matte'))
    elif mouth == 'wobble':
        x = np.linspace(-0.018, 0.018, 12)
        out.append((thick(np.stack([x, my + 0.003 * np.sin(x * 500)], 1), 0.005), mc, True, 'matte'))
    if cheeks == 'blush' or expr == 'love':
        for s in (-1, 1):
            out.append((ellipse(s * 0.062, -0.03, 0.012, 0.007, 12), (232, 130, 130), True, 'matte'))
    elif cheeks == 'freckles':
        for s in (-1, 1):
            for dx, dy in ((0.0, 0.0), (0.008, -0.005), (-0.007, -0.006)):
                out.append((ellipse(s * 0.06 + dx, -0.028 + dy, 0.0022, 0.0022, 6), (176, 104, 70), True, 'matte'))
    return out
