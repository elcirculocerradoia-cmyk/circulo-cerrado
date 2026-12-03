"""
Paso 5: la portada (miniatura) de YouTube, 1280×720. Cuatro diseños (28/11, Rubén con
miniaturas de referencia), para que no salgan todas iguales. Claude elige en resumen.json:

  "retrato"  ┌─────────────────────────────┐  un personaje grande, fondo BLANCO, a la
             │ [cara]   ↖~~~               │  izquierda o a la derecha (va cambiando);
             │          Sin Vuelta (rojo)  │  texto: lo que va antes de «|» en ROJO y lo
             │          Atrás     (negro)  │  demás en NEGRO; flecha dibujada a mano.
             └─────────────────────────────┘
  "dos"      dos caras en fila, cada una con su ETIQUETA encima en mayúsculas gruesas
             («NIVEL 1» / «NIVEL 8», «EL CHÓFER» / «EL JEFE»).
  "tres"     tres caras: la del centro más grande; tres etiquetas.
  "escena"   una ilustración a toda pantalla (manos, una lámpara, un objeto) y, si hay
             texto, en mayúsculas blancas con borde negro.

    cd CARPETA_DEL_VIDEO && python3 .../automatizacion/portada.py

Lee resumen.json → portada y las imágenes imagenes/portada*.jpg (las pinta Kaggle con
estilo.trabajos_portada). Deja portada.jpg.
"""

import hashlib
import json
import math
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1280, 720
BLANCO = (255, 255, 255)
ROJO = (226, 35, 38)
NEGRO = (17, 17, 17)

DE_MANO = [   # el texto del retrato (como «Muerto En Vida»)
    os.environ.get("FUENTE_PORTADA", ""),
    str(Path.home() / ".fonts" / "PatrickHand-Regular.ttf"),
    str(Path(__file__).resolve().parent.parent / "marca" / "PatrickHand-Regular.ttf"),
    "C:/Windows/Fonts/segoepr.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]
GRUESA = [    # las etiquetas («DESFIGURADO», «EL CHAPO»)
    os.environ.get("FUENTE_TITULOS", ""),
    str(Path.home() / ".fonts" / "Anton-Regular.ttf"),
    str(Path(__file__).resolve().parent.parent / "marca" / "Anton-Regular.ttf"),
    "C:/Windows/Fonts/impact.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]


def fuente(tam, lista=DE_MANO):
    for f in lista:
        if f and Path(f).exists():
            return ImageFont.truetype(f, tam)
    return ImageFont.load_default(tam)


def suerte(texto: str) -> int:
    """Un número fijo para cada portada: el mismo texto da siempre la misma variante."""
    return int(hashlib.md5(texto.encode("utf-8")).hexdigest(), 16)


# ── Las imágenes ─────────────────────────────────────────────────────────────

def abrir(nombre):
    p = Path("imagenes") / nombre
    if not p.exists():
        otras = sorted(Path("imagenes").glob("portada*.jpg")) or sorted(Path("imagenes").glob("[0-9][0-9][0-9].jpg"))
        if not otras:
            raise SystemExit("ERROR: no hay ninguna imagen para la portada.")
        print(f"  AVISO: falta imagenes/{nombre}; uso {otras[0].name}.")
        p = otras[0]
    return Image.open(p).convert("RGB")


def recorte(img, ancho, alto):
    """Escala y recorta por el centro hasta ancho×alto."""
    e = max(ancho / img.width, alto / img.height)
    img = img.resize((round(img.width * e), round(img.height * e)), Image.LANCZOS)
    x, y = (img.width - ancho) // 2, (img.height - alto) // 2
    return img.crop((x, y, x + ancho, y + alto))


def pegar_sobre_blanco(lienzo, img, caja):
    """Pega un retrato de fondo blanco «recortado»: lo casi blanco se funde con el lienzo,
    así no se ven los bordes del cuadrado (FLUX no siempre da un blanco puro)."""
    x0, y0, x1, y1 = caja
    img = recorte(img, x1 - x0, y1 - y0)
    gris = img.convert("L")
    mascara = gris.point(lambda v: 0 if v > 238 else 255).filter(ImageFilter.GaussianBlur(1.5))
    lienzo.paste(img, (x0, y0), mascara)


# ── Los textos ───────────────────────────────────────────────────────────────

def lineas_de(texto: str):
    """«Sin Vuelta|Atrás» → [('Sin Vuelta', rojo), ('Atrás', negro)].
    Sin «|»: la primera palabra en rojo y el resto en negro («Muerto» / «En Vida»)."""
    if "|" in texto:
        a, b = (t.strip() for t in texto.split("|", 1))
        return [(a, ROJO)] + ([(b, NEGRO)] if b else [])
    p = texto.strip().split() or ["Es", "Una", "Trampa"]
    p = [w[:1].upper() + w[1:] for w in p]
    return [(p[0], ROJO)] + ([(" ".join(p[1:]), NEGRO)] if len(p) > 1 else [])


def tam_que_cabe(d, lineas, ancho, alto, lista=DE_MANO, maximo=200):
    for tam in range(maximo, 30, -4):
        f = fuente(tam, lista)
        cajas = [d.textbbox((0, 0), t, font=f) for t, _ in lineas]
        an = max(c[2] - c[0] for c in cajas)
        al = sum(c[3] - c[1] for c in cajas) + (len(lineas) - 1) * tam * 0.18
        if an <= ancho and al <= alto:
            return tam
    return 30


def escribir(d, lineas, izq, der, centro_y, alto_max, lista=DE_MANO, borde=0, maximo=200):
    """Escribe las líneas centradas en la franja [izq, der]. Devuelve dónde empieza el texto."""
    tam = tam_que_cabe(d, lineas, der - izq, alto_max, lista, maximo)
    f = fuente(tam, lista)
    cajas = [d.textbbox((0, 0), t, font=f) for t, _ in lineas]
    alto = sum(c[3] - c[1] for c in cajas) + (len(lineas) - 1) * tam * 0.18
    y = centro_y - alto / 2
    arriba = y
    for (t, color), c in zip(lineas, cajas):
        x = izq + ((der - izq) - (c[2] - c[0])) / 2
        d.text((x - c[0], y - c[1]), t, font=f, fill=color,
               stroke_width=borde, stroke_fill=NEGRO)
        y += (c[3] - c[1]) + tam * 0.18
    return arriba


def curva(p0, p1, p2, n=50):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1])
            for t in [i / n for i in range(n + 1)]]


def flecha(d, p0, p1, p2, grosor=7):
    """Flecha negra fina con punta abierta (dos rayas), como dibujada con rotulador."""
    pts = curva(p0, p1, p2)
    d.line(pts, fill=NEGRO, width=grosor, joint="curve")
    ang = math.atan2(pts[-1][1] - pts[-3][1], pts[-1][0] - pts[-3][0])
    largo = grosor * 5
    for giro in (math.radians(35), -math.radians(35)):
        x = p2[0] - largo * math.cos(ang + giro)
        y = p2[1] - largo * math.sin(ang + giro)
        d.line([(x, y), p2], fill=NEGRO, width=grosor)
    for p in (p2, pts[0]):           # puntas redondeadas
        d.ellipse([p[0] - grosor / 2, p[1] - grosor / 2, p[0] + grosor / 2, p[1] + grosor / 2], fill=NEGRO)


def etiqueta(d, texto, cx, y_centro, ancho, alto, color=NEGRO):
    escribir(d, [(texto.upper(), color)], cx - ancho / 2, cx + ancho / 2, y_centro, alto,
             lista=GRUESA, maximo=110)


# ── Los cuatro diseños ───────────────────────────────────────────────────────

def retrato(port, lienzo, d):
    texto = port.get("texto") or "Es Una Trampa"
    s = suerte(texto)
    a_la_derecha = s % 2 == 1                  # la cara a un lado u otro, según el día
    lado = H
    xc = W - lado if a_la_derecha else 0
    pegar_sobre_blanco(lienzo, abrir("portada.jpg"), (xc, 0, xc + lado, lado))

    izq, der = (40, W - lado - 20) if a_la_derecha else (lado - 20, W - 40)
    arriba = escribir(d, lineas_de(texto), izq, der, H * 0.6, H * 0.5)

    # La flecha sale de encima del texto y se curva hacia la cara; la curva cambia un poco.
    medio = (izq + der) / 2
    inicio = (medio + (-60 if a_la_derecha else 60), arriba - 35)
    fin = (xc + 110, H * 0.28) if a_la_derecha else (lado - 60, H * 0.28)
    comba = 90 + (s >> 3) % 80
    control = ((inicio[0] + fin[0]) / 2 + (-40 if a_la_derecha else 40), fin[1] - comba)
    flecha(d, inicio, control, fin, grosor=8)


def en_fila(port, lienzo, d, n):
    pers = (port.get("personajes") or [])[:n]
    s = suerte("".join(p.get("etiqueta", "") for p in pers))
    roja = s % (n + 1)            # a veces una etiqueta en rojo (la del «último nivel»…)
    if n == 2:
        cols = [(0, 640), (640, 1280)]
        for i, (x0, x1) in enumerate(cols):
            pegar_sobre_blanco(lienzo, abrir(f"portada-{i + 1}.jpg"), (x0 + 25, 130, x1 - 25, 720))
        for i, (x0, x1) in enumerate(cols):
            if i < len(pers):
                etiqueta(d, pers[i].get("etiqueta", ""), (x0 + x1) / 2, 68, 580, 105,
                         ROJO if roja == i else NEGRO)
    else:
        # Centro grande; lados más pequeños y un poco más abajo (como «EL POZOLERO / CARO
        # QUINTERO / EL CHAPO»). Se pegan primero los lados y luego el centro encima.
        cajas = [(0, 330, 390, 720), (890, 330, 1280, 720), (370, 160, 910, 720)]
        orden = [0, 2, 1]                     # personaje 1 izquierda, 2 centro, 3 derecha
        for caja, k in zip(cajas, orden):
            pegar_sobre_blanco(lienzo, abrir(f"portada-{k + 1}.jpg"), caja)
        sitios = [(195, 270, 380), (640, 80, 600), (1085, 270, 380)]   # (x, y, ancho)
        for (cx, cy, an), k in zip(sitios, [0, 1, 2]):
            if k < len(pers):
                etiqueta(d, pers[k].get("etiqueta", ""), cx, cy, an, 100 if k == 1 else 80,
                         ROJO if roja == k else NEGRO)


def dato(port, lienzo, d):
    """03/12 (idea de Rubén): un NÚMERO o dato gigante («02:14», «10 %», «−38 °C») sobre una escena
    oscura con el muñeco pequeño al fondo. Lo escribe el programa, no la IA: sin faltas."""
    img = recorte(abrir("portada.jpg"), W, H)
    lienzo.paste(Image.eval(img, lambda v: int(v * 0.62)), (0, 0))      # un poco más oscura
    numero = (port.get("texto") or "").strip() or "00:00"
    arriba = escribir(d, [(numero, ROJO)], 40, W - 40, H * 0.23, H * 0.40,
                      lista=GRUESA, borde=14, maximo=420)
    pie = (port.get("pie") or "").strip()
    if pie:
        escribir(d, [(pie.upper(), BLANCO)], 40, W - 40, H * 0.90, H * 0.12,
                 lista=GRUESA, borde=8, maximo=110)


def escena(port, lienzo, d):
    lienzo.paste(recorte(abrir("portada.jpg"), W, H), (0, 0))
    texto = (port.get("texto") or "").strip()
    if texto:
        lineas = [(t.upper(), BLANCO if c == NEGRO else c) for t, c in lineas_de(texto)]
        izq = 40 if suerte(texto) % 2 == 0 else W * 0.45
        escribir(d, lineas, izq, izq + W * 0.5, H * 0.22, H * 0.36, lista=GRUESA, borde=8, maximo=150)


def main():
    r = json.loads(Path("resumen.json").read_text(encoding="utf-8"))
    port = r.get("portada") or {}
    diseno = port.get("diseno") or "retrato"
    lienzo = Image.new("RGB", (W, H), BLANCO)
    d = ImageDraw.Draw(lienzo)
    if diseno == "dos":
        en_fila(port, lienzo, d, 2)
    elif diseno == "tres":
        en_fila(port, lienzo, d, 3)
    elif diseno == "escena":
        escena(port, lienzo, d)
    elif diseno == "dato":
        dato(port, lienzo, d)
    else:
        diseno = "retrato"
        retrato(port, lienzo, d)
    lienzo.save("portada.jpg", "JPEG", quality=92, optimize=True)
    kb = Path("portada.jpg").stat().st_size / 1024
    print(f"==> portada.jpg lista: diseño {diseno}, «{port.get('texto', '')}», 1280×720, {kb:.0f} KB")


if __name__ == "__main__":
    main()
