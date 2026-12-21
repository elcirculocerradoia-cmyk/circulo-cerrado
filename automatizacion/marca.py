"""Dibuja la foto de perfil (800x800) y el banner (2560x1440) del canal con el mismo motor 3D de los shorts.

    python automatizacion/marca.py      (deja marca/perfil.png y marca/banner.png)
"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "motor3d"))

import numpy as np
import skia

from blockyphone import characters as C, moods as M, sets as S
from blockyphone.deferred import Cam, Deferred
from blockyphone.poses import pose
from blockyphone.text import FONT


def pintar(w, h, ojo, mira, fov, gente, overlay=None):
    mood = M.get("day")
    st = S.build("street", mood, {})
    mood.points = [(p, c, s, r) for p, c, s, r in st["lights"]]
    cam = Cam(ojo, mira, fov, 0.0, w, h)
    objs = list(st["objs"])
    for nombre, cara, p in gente:
        objs += C.build(nombre, pose(**p), cara, 0.0, gid=nombre if isinstance(nombre, str) else "milo")
    img = Deferred(w, h, shadow_res=3072).render(objs, cam, mood, (), overlay=overlay).copy()
    a = np.ascontiguousarray(np.dstack([img[..., :3], np.full(img.shape[:2], 255, np.uint8)]))
    return skia.Image.fromarray(a, colorType=skia.kRGBA_8888_ColorType)


def rotulo(c):
    """Nombre del canal, dentro de la zona segura del banner (1546x423 en el centro)."""
    tf = skia.Typeface.MakeFromFile(FONT)
    for txt, tam, y, color in (("IN THIS", 170, 680, skia.ColorWHITE), ("TOWN", 230, 880, skia.ColorSetRGB(255, 224, 48))):
        f = skia.Font(tf, tam)
        x = 1280 - f.measureText(txt) / 2
        blob = skia.TextBlob.MakeFromString(txt, f)
        borde = skia.Paint(AntiAlias=True, Color=skia.ColorSetRGB(18, 16, 24), Style=skia.Paint.kStroke_Style,
                           StrokeWidth=30, StrokeJoin=skia.Paint.kRound_Join)
        c.drawTextBlob(blob, x, y, borde)
        c.drawTextBlob(blob, x, y, skia.Paint(AntiAlias=True, Color=color))


def main():
    out = RAIZ / "marca"
    out.mkdir(exist_ok=True)
    perfil = pintar(800, 800, (0.45, 1.45, 3.0), (0.0, 1.2, 0.5), 25.0,
                    [(C.look_of("milo", {"print": ""}), "grin", dict(z=0.5, yaw=0.12, headRoll=0.08))])
    perfil.save(str(out / "perfil.png"), skia.kPNG)
    gente = [("mayor", "angry", dict(x=-3.2, z=0.3, yaw=0.25)),
             ("zoe", "smile", dict(x=-2.15, z=0.7, yaw=0.2)),
             ("milo", "grin", dict(x=2.15, z=0.7, yaw=-0.2, armR=-2.5, outR=0.35)),
             ("poli", "o", dict(x=3.2, z=0.3, yaw=-0.25))]
    banner = pintar(2560, 1440, (0.0, 1.9, 14.0), (0.0, 1.0, 0.5), 30.0, gente, overlay=rotulo)
    banner.save(str(out / "banner.png"), skia.kPNG)
    print("listo:", out)


if __name__ == "__main__":
    main()
