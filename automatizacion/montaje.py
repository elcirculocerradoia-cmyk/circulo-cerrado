"""
Paso 4: el montaje con ffmpeg. Imágenes fijas con zoom lento (Ken Burns) + la voz.

    cd CARPETA_DEL_VIDEO && python3 .../automatizacion/montaje.py

Lee imagenes/NNN.jpg (una por cada escena que estrena imagen: 01/12, ~24 planos de ~35 s),
tiempos.json, escenas.json y assets/voz.wav.
Deja video.mp4: 1920×1080, 30 fps, H.264 + AAC.

Cada fotograma del zoom lo calcula Pillow con precisión de FRACCIÓN de píxel y se le pasa
a ffmpeg ya hecho (28/11). Antes lo hacía el filtro zoompan de ffmpeg, que solo recorta en
píxeles enteros: el zoom avanzaba a tirones de 1-2 píxeles y, con el trazo negro grueso del
dibujo, las líneas parecían PARPADEAR. Los clips se hacen a la vez (uno por núcleo) y se
pegan sin volver a comprimir. Los cortes van en el fotograma exacto del segundo que dio
voz.py, así que la imagen cambia con la frase.
"""

import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

FPS = 30
ANCHO, ALTO = 1920, 1080
ZOOM = 0.08          # cuánto se acerca (o se aleja) en cada imagen: del 100 % al 108 % (28/11)

# Movimientos, por turnos, para que no sean todos iguales. Cada uno da, para t de 0 a 1
# (principio y final del clip), el zoom y dónde está la ventana: fx y fy van de 0 (pegada a
# la izquierda / arriba) a 1 (pegada a la derecha / abajo).
# 01/12: con planos de ~35 s el 8 % apenas se nota: en los largos se acerca hasta un 20 %.
MOVIMIENTOS = [
    lambda t, Z: (1 + Z * t, 0.5, 0.5),                  # acercarse al centro
    lambda t, Z: (1 + Z * (1 - t), 0.5, 0.5),            # alejarse desde el centro
    lambda t, Z: (1 + Z, t, 0.5),                        # deslizarse de izquierda a derecha
    lambda t, Z: (1 + Z * t, 0.5, 0.3),                  # acercarse a la parte de arriba (caras)
    lambda t, Z: (1 + Z, 1 - t, 0.5),                    # deslizarse de derecha a izquierda
]


def zoom_para(n):
    """8 % en un plano de 4-5 s; 20 % en uno de 30 s o más."""
    seg = n / FPS
    return ZOOM + (0.20 - ZOOM) * min(1, max(0, (seg - 5) / 25))

def morir(m):
    print(f"\nERROR: {m}", file=sys.stderr)
    sys.exit(1)


# Lo que Claude pone en escenas.json → "camara" (28/11). Si no lo pone, van por turnos.
CAMARA = {"acercar": 0, "alejar": 1, "derecha": 2, "arriba": 3, "izquierda": 4}


def suave(t):
    """Arranca y frena muy suave (sin tirón al empezar el clip)."""
    return t * t * (3 - 2 * t) * 0.35 + t * 0.65


def clip(mov, img, n, destino):
    fuente = Image.open(img).convert("RGB")
    sw, sh = fuente.size
    # La parte de la imagen que se ve sin zoom: 16:9, recortada por el centro.
    if sw / sh > ANCHO / ALTO:
        bw, bh = sh * ANCHO / ALTO, sh
    else:
        bw, bh = sw, sw * ALTO / ANCHO
    bx, by = (sw - bw) / 2, (sh - bh) / 2

    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{ANCHO}x{ALTO}", "-r", str(FPS), "-i", "-",
                           "-frames:v", str(n), "-c:v", "libx264", "-preset", "veryfast",
                           "-crf", "20", "-bf", "0",   # sin fotogramas B: con ellos la nitidez late cada 4 cuadros
                           "-pix_fmt", "yuv420p", "-threads", "1", str(destino)],
                          stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        for k in range(n):
            z, fx, fy = MOVIMIENTOS[mov](suave(k / max(n - 1, 1)), zoom_para(n))
            vw, vh = bw / z, bh / z                       # la ventana que se ve, en la imagen
            x0 = bx + (bw - vw) * fx
            y0 = by + (bh - vh) * fy
            e = vw / ANCHO                                # píxeles de la imagen por píxel de vídeo
            # Pixel de vídeo (X, Y) → punto de la imagen, con decimales (centros de píxel).
            datos = (e, 0, x0 + 0.5 * e - 0.5, 0, e, y0 + 0.5 * e - 0.5)
            cuadro = fuente.transform((ANCHO, ALTO), Image.AFFINE, datos, resample=Image.BICUBIC)
            ff.stdin.write(cuadro.tobytes())
        ff.stdin.close()
    except BrokenPipeError:
        pass
    err = ff.stderr.read().decode(errors="replace")
    if ff.wait():
        raise RuntimeError(f"clip {destino.stem}: {err[-400:]}")


def main():
    tiempos = json.loads(Path("tiempos.json").read_text(encoding="utf-8"))
    try:
        escenas = json.loads(Path("escenas.json").read_text(encoding="utf-8"))["escenas"]
    except (FileNotFoundError, KeyError):
        escenas = []
    # 01/12: una escena sin «imagen» sigue con la de la escena anterior: se juntan en un PLANO.
    # planos = [(primera escena, última escena + 1)]. Si todas tienen imagen, un plano por escena.
    if escenas and len(escenas) != len(tiempos):
        morir(f"Hay {len(escenas)} escenas en escenas.json y {len(tiempos)} en tiempos.json.")
    starts = [i for i in range(len(tiempos))
              if not escenas or i == 0 or (escenas[i].get("imagen") or "").strip()]
    planos = list(zip(starts, starts[1:] + [len(tiempos)]))
    imgs = [Path("imagenes") / f"{a + 1:03d}.jpg" for a, _ in planos]
    falta = [x.name for x in imgs if not x.exists()]
    if falta:
        morir(f"Faltan imágenes: {falta[:10]}")
    movs = [CAMARA.get((escenas[a].get("camara") if escenas else "") or "", k % len(MOVIMIENTOS))
            for k, (a, _) in enumerate(planos)]
    if not Path("assets/voz.wav").exists():
        morir("Falta assets/voz.wav.")

    # Fotogramas exactos: el corte de cada escena se redondea al fotograma, sobre el
    # tiempo ACUMULADO, para que en 12 minutos no se descuadre con la voz.
    cortes = [round(t["inicio"] * FPS) for t in tiempos] + [round(tiempos[-1]["fin"] * FPS)]
    cuadros = [max(1, cortes[b] - cortes[a]) for a, b in planos]

    tmp = Path("clips")
    tmp.mkdir(exist_ok=True)
    trabajos = os.cpu_count() or 4
    print(f"==> Montando {len(imgs)} planos ({len(tiempos)} frases) con zoom lento ({trabajos} a la vez)", flush=True)
    with ThreadPoolExecutor(trabajos) as ex:
        futuros = [ex.submit(clip, movs[i], img, n, tmp / f"{i + 1:03d}.mp4")
                   for i, (img, n) in enumerate(zip(imgs, cuadros))]
        for k, f in enumerate(futuros, 1):
            try:
                f.result()
            except RuntimeError as e:
                morir(str(e))
            if k % 5 == 0:
                print(f"  {k}/{len(futuros)}", flush=True)

    lista = tmp / "lista.txt"
    lista.write_text("".join(f"file '{(tmp / f'{i + 1:03d}.mp4').resolve().as_posix()}'\n"
                             for i in range(len(imgs))), encoding="utf-8")
    print("==> Juntando los clips con la voz", flush=True)
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lista),
                        "-i", "assets/voz.wav", "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                        "-movflags", "+faststart", "video.mp4"], capture_output=True, text=True)
    if p.returncode:
        morir(f"ffmpeg no ha podido juntar el vídeo: {p.stderr[-600:]}")

    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                              "-of", "csv=p=0", "video.mp4"], capture_output=True, text=True).stdout)
    print(f"==> video.mp4 listo: {d / 60:.1f} min, {Path('video.mp4').stat().st_size / 1e6:.0f} MB")
    for c in tmp.glob("*.mp4"):
        c.unlink()


if __name__ == "__main__":
    main()
