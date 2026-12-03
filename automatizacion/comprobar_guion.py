"""
Comprueba lo que ha escrito Claude (escenas.json y resumen.json) y, si está bien,
escribe guion.txt (el texto entero, por párrafos).

    python3 comprobar_guion.py CARPETA_DEL_VIDEO

Sale con 0 y dice «TODO BIEN» si se puede seguir; si no, sale con 1 y dice qué arreglar.
Lo lanza Claude mientras escribe (para corregirse) y guion.sh al final (para no seguir
con un guion roto).
"""

import json
import re
import sys
from pathlib import Path

PALABRAS_MIN, PALABRAS_MAX = 1950, 2200     # 01/12: 2.000-2.200 palabras (máximo ~15 min)
IMAGENES_MIN, IMAGENES_MAX = 108, 132       # 01/12: 110-130 imágenes, una cada ~7 s
IMAGEN_MAX_PALABRAS = 40
# 03/12: lo que hacía que el muñeco cambiara de una imagen a otra o saliera con errores.
PROHIBIDO_ROPA = r"(?i)(?<![a-z])(jacket|parka|coat|hoodie|puffer|sweater|clothes|clothing|uniform|shirt|dress|hat|beard|hair|haired|bearded)(?![a-z])"
PROHIBIDO_TEXTO = r"(?i)(?<![a-z])(gauge|manometer|clock|watch|screen|map|compass|dial|display|sign|poster|book|paper|radio|phone|label)(?![a-z])"
ESCENA_MIN, ESCENA_MAX = 10, 15         # palabras por escena (≈ 4-6 s de voz a 2,3 palabras/s)
ESCENAS_MIN, ESCENAS_MAX = 140, 230
CAMARAS = {"acercar", "alejar", "izquierda", "derecha", "arriba"}
RELLENO = {"#viral", "#fyp", "#parati", "#foryou", "#shorts"}


def palabras(t: str) -> int:
    return len(re.findall(r"\S+", t))


def comprobar(carpeta: Path) -> list[str]:
    fallos = []
    try:
        e = json.loads((carpeta / "escenas.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        return ["Falta escenas.json."]
    except json.JSONDecodeError as x:
        return [f"escenas.json no es JSON válido: {x}"]
    try:
        r = json.loads((carpeta / "resumen.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        return ["Falta resumen.json."]
    except json.JSONDecodeError as x:
        return [f"resumen.json no es JSON válido: {x}"]

    # ── escenas.json ────────────────────────────────────────────────────────
    pers = e.get("personajes") or {}
    esc = e.get("escenas") or []
    if "tu" not in pers:
        fallos.append("En 'personajes' falta el protagonista con la clave 'tu'.")
    for k, d in pers.items():
        if palabras(d) > 12:
            fallos.append(f"El personaje '{k}' tiene {palabras(d)} palabras de descripción (máximo 12: "
                          "solo UN accesorio, como una máscara negra o un chaleco naranja).")
        if re.search(PROHIBIDO_ROPA, d):
            fallos.append(f"El personaje '{k}' lleva ropa: el muñeco tiene el cuerpo negro liso y no lleva "
                          "chaqueta, parka, abrigo ni sudadera (solo un accesorio: máscara, gorro, casco, chaleco).")
    if not (ESCENAS_MIN <= len(esc) <= ESCENAS_MAX):
        fallos.append(f"Hay {len(esc)} escenas y tienen que ser entre {ESCENAS_MIN} y {ESCENAS_MAX} (≈180).")
    total, anterior = 0, 0
    cortas, largas = [], []
    for i, s in enumerate(esc, 1):
        t = (s.get("texto") or "").strip()
        img = (s.get("imagen") or "").strip()
        p = s.get("parrafo")
        n = palabras(t)
        total += n
        if not t:
            fallos.append(f"La escena {i} no tiene 'texto'.")
        elif n < ESCENA_MIN:
            cortas.append(i)
        elif n > ESCENA_MAX:
            largas.append(i)
        if i == 1 and not img:
            fallos.append("La escena 1 tiene que llevar 'imagen' (es la primera del vídeo).")
        elif palabras(img) > IMAGEN_MAX_PALABRAS:
            fallos.append(f"La imagen de la escena {i} tiene {palabras(img)} palabras (máximo {IMAGEN_MAX_PALABRAS}).")
        elif img and re.search(PROHIBIDO_ROPA, img):
            fallos.append(f"La imagen de la escena {i} nombra ropa (chaqueta, parka, abrigo…): el muñeco "
                          "es negro liso y la ropa la cambia de una imagen a otra. Quítala.")
        elif img and re.search(PROHIBIDO_TEXTO, img):
            fallos.append(f"La imagen de la escena {i} pide un objeto con números o letras (manómetro, reloj, "
                          "pantalla, mapa, brújula…): la IA los escribe mal. Cámbialo por otro plano.")
        elif img and re.search(r"(?i)photo|realistic|35mm|film grain", img):
            fallos.append(f"La imagen de la escena {i} pide foto: tiene que ser dibujo 2D (el estilo lo pone el programa).")
        if re.search(r"\d", t):
            fallos.append(f"La escena {i} tiene cifras: escribe los números con letras («{t[:50]}…»).")
        if not isinstance(p, int) or p < anterior:
            fallos.append(f"La escena {i}: 'parrafo' tiene que ser un número que no baja.")
        else:
            anterior = p
        if s.get("camara") and s["camara"] not in CAMARAS:
            fallos.append(f"La escena {i}: 'camara' tiene que ser una de {sorted(CAMARAS)}.")
        for q in s.get("quien") or []:
            if q not in pers:
                fallos.append(f"La escena {i} usa el personaje '{q}', que no está en 'personajes'.")
        if len(s.get("quien") or []) > 2:
            fallos.append(f"La escena {i} tiene más de dos personajes.")
    # 01/12: los cinco bloques, en orden.
    orden = ["gancho", "trampa", "error", "limite", "final"]
    bloques = [s.get("bloque") for s in esc]
    if any(x not in orden for x in bloques):
        fallos.append(f"Cada escena lleva 'bloque': uno de {orden}.")
    elif [orden.index(x) for x in bloques] != sorted(orden.index(x) for x in bloques) or set(bloques) != set(orden):
        fallos.append(f"Los bloques tienen que salir todos y en este orden: {orden}.")
    # 01/12: 110-130 imágenes, repartidas (una cada 1-2 escenas: ninguna más de 3 escenas).
    con_img = [i for i, s in enumerate(esc, 1) if (s.get("imagen") or "").strip()]
    if not (IMAGENES_MIN <= len(con_img) <= IMAGENES_MAX):
        fallos.append(f"Hay {len(con_img)} escenas con 'imagen' y tienen que ser entre {IMAGENES_MIN} y "
                      f"{IMAGENES_MAX} (≈120: una cada ~7 segundos, es decir, en 2 de cada 3 escenas). "
                      "Las demás van sin 'imagen'.")
    huecos = [b - a for a, b in zip(con_img, con_img[1:] + [len(esc) + 1])]
    if con_img and max(huecos) > 3:
        k = huecos.index(max(huecos))
        fallos.append(f"La imagen de la escena {con_img[k]} dura {max(huecos)} escenas (máximo 3): pon otra antes.")
    # Unas pocas fuera de rango se toleran (una frase corta de impacto queda bien).
    if len(cortas) > len(esc) // 10:
        fallos.append(f"Demasiadas escenas con menos de {ESCENA_MIN} palabras: {cortas[:15]}")
    if largas:
        fallos.append(f"Escenas con más de {ESCENA_MAX} palabras (pártelas): {largas[:15]}")
    if not (PALABRAS_MIN <= total <= PALABRAS_MAX):
        fallos.append(f"El guion tiene {total} palabras y tiene que tener entre {PALABRAS_MIN} y {PALABRAS_MAX}.")
    # Párrafos de tamaño razonable (la voz se graba por párrafos).
    por_parrafo = {}
    for s in esc:
        por_parrafo.setdefault(s.get("parrafo"), 0)
        por_parrafo[s.get("parrafo")] += 1
    grandes = [p for p, n in por_parrafo.items() if n > 25]
    if grandes:
        fallos.append(f"Párrafos con más de 25 escenas (pártelos): {grandes}")

    # ── resumen.json ────────────────────────────────────────────────────────
    titulo = (r.get("titulo") or "").strip()
    if not titulo:
        fallos.append("resumen.json: falta 'titulo'.")
    elif len(titulo) > 90:
        fallos.append(f"resumen.json: el título tiene {len(titulo)} caracteres (máximo 90).")
    if not (r.get("descripcion") or "").strip():
        fallos.append("resumen.json: falta 'descripcion'.")
    elif "ficción" not in r["descripcion"]:
        fallos.append("resumen.json: la descripción tiene que llevar la línea «Historia de ficción "
                      "basada en técnicas y datos reales de supervivencia.».")
    tags = [h if h.startswith("#") else f"#{h}" for h in (r.get("hashtags") or [])]
    if not (3 <= len(tags) <= 5):
        fallos.append(f"resumen.json: {len(tags)} hashtags; tienen que ser de 3 a 5.")
    if "#circulocerrado" not in tags:
        fallos.append("resumen.json: falta #circulocerrado.")
    for t in tags:
        if t != t.lower() or re.search(r"[áéíóúüñ\s]", t) or t in RELLENO:
            fallos.append(f"resumen.json: el hashtag {t} no vale (minúsculas, sin tildes, nada de relleno ni #shorts).")
    fallos += fallos_portada(r.get("portada") or {})
    for k in ("tema", "mundo"):
        if not (r.get(k) or "").strip():
            fallos.append(f"resumen.json: falta '{k}'.")
    return fallos



DISENOS = {"retrato", "dos", "tres", "escena", "dato"}


def fallos_portada(port: dict) -> list:
    """Los cuatro diseños de portada (28/11): retrato, dos, tres y escena."""
    f = []
    diseno = port.get("diseno") or "retrato"
    if diseno not in DISENOS:
        return [f"resumen.json: portada.diseno «{diseno}» no existe (retrato, dos, tres o escena)."]
    palabras = len((port.get("texto") or "").replace("|", " ").split())
    if diseno == "retrato":
        if not (1 <= palabras <= 4):
            f.append("resumen.json: portada.texto tiene que ser de 1 a 4 palabras.")
        if not port.get("imagen"):
            f.append("resumen.json: falta portada.imagen.")
    elif diseno == "dato":
        if not (port.get("texto") or "").strip() or len(port["texto"].strip()) > 9:
            f.append("resumen.json: en la portada «dato», 'texto' es el número o dato gigante, "
                     "de 1 a 9 caracteres («02:14», «10 %», «−38 °C»).")
        if len((port.get("pie") or "").split()) > 3:
            f.append("resumen.json: en la portada «dato», 'pie' es de 0 a 3 palabras.")
        if not port.get("imagen"):
            f.append("resumen.json: falta portada.imagen.")
    elif diseno == "escena":
        if palabras > 3:
            f.append("resumen.json: en la portada «escena», el texto, de 0 a 3 palabras.")
        if not port.get("imagen"):
            f.append("resumen.json: falta portada.imagen.")
    else:
        n = 2 if diseno == "dos" else 3
        pers = port.get("personajes") or []
        if len(pers) != n:
            f.append(f"resumen.json: la portada «{diseno}» necesita {n} portada.personajes.")
        for i, p in enumerate(pers, 1):
            et = (p.get("etiqueta") or "").strip()
            if not et or len(et.split()) > 3 or len(et) > 16:
                f.append(f"resumen.json: portada.personajes[{i}].etiqueta: de 1 a 3 palabras, máximo 16 letras.")
            if not p.get("imagen"):
                f.append(f"resumen.json: falta portada.personajes[{i}].imagen.")
    return f

def main():
    carpeta = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    fallos = comprobar(carpeta)
    if fallos:
        print("HAY QUE ARREGLAR:")
        for f in fallos:
            print(f"  - {f}")
        sys.exit(1)
    e = json.loads((carpeta / "escenas.json").read_text(encoding="utf-8"))
    parrafos = {}
    for s in e["escenas"]:
        parrafos.setdefault(s["parrafo"], []).append(s["texto"].strip())
    (carpeta / "guion.txt").write_text("\n\n".join(" ".join(v) for v in parrafos.values()) + "\n",
                                      encoding="utf-8")
    total = sum(palabras(s["texto"]) for s in e["escenas"])
    print(f"{len(e['escenas'])} escenas, {len(parrafos)} párrafos, {total} palabras "
          f"(≈{total / 2.3 / 60:.1f} min de voz).")
    print("TODO BIEN")


if __name__ == "__main__":
    main()
