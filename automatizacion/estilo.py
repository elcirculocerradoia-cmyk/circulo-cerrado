"""
El estilo de las imágenes de Círculo Cerrado, en un solo sitio.

Lo usan la prueba de imágenes (pintor_cf.py --prueba) y el vídeo del día (dia.py).
Si cambias el estilo aquí, cambia en los dos.

Para que el personaje salga parecido en todas las imágenes:
  - el mismo texto de estilo delante de cada imagen,
  - la misma descripción del personaje, palabra por palabra, cada vez que sale,
  - y la misma semilla en todo el vídeo (si Cloudflare la acepta).
Con IA no queda perfecto, pero así se nota poco.

Cloudflare no deja elegir el tamaño: la imagen se recorta a 16:9 por el centro, así
que se pide una composición ancha con lo importante en la franja del medio.

FLUX entiende mejor el inglés, así que las descripciones van en inglés.
"""

# 01/12: el canal pasa a SUPERVIVENCIA EXTREMA en POV (buceo en cuevas, alta montaña, alta mar…)
# y las imágenes a FOTOGRAMA DE CINE realista, con la plantilla que pasó Rubén: tipo de plano,
# sujeto y acción con manos o equipo, entorno hostil con texturas, luz dramática + este final.
# (Hasta el 30/11 eran muñecos 2D de cabeza redonda: está en el historial de git.)
BASE = (
    "photorealistic, cinematic still, 35mm film grain, dark moody atmosphere, high contrast, "
    "desaturated cold colors, hyper-detailed, no text, no watermark"
)

# Con personaje: el protagonista es «tú» (POV): manos, equipo, como mucho la cara sucia o mojada.
PERSONAS = "realistic human, real skin texture, wet dirty gear"

# Sin nadie: el sitio o el objeto.
SIN_PERSONAS = "realistic environment detail"

# Lo primero que lee FLUX en cada imagen (CLIP solo mira el principio).
AVISO = "Photorealistic cinematic film still"

ESTILO = f"{BASE}"      # se mantiene por compatibilidad

# Las portadas (28/11, Rubén con miniaturas de referencia): personajes MUY bien dibujados, pero
# que se note que están MAL: ojeras hondas, piel pálida, sudor, barba de días, mirada rota.
# Nada de mejillas sonrosadas ni medias sonrisas: un jefe de cártel tampoco sonríe.
# (FLUX schnell no tiene «prompt negativo»: se describe lo que SÍ queremos, sin nombrar lo que no.)
# Ojo: con «purple circles» pintaba los OJOS morados (28/11): ojos marrones y ojeras grises.
# 29/11, Rubén: «que no pongas a los personajes monos, que parezcan personas normales o personas
# destrozadas»: fuera el dibujo animado, ahora pintura digital semirrealista de true crime.
CARA_PORTADA = (
    "gritty semi-realistic digital painting of a real ordinary man like a dark true crime documentary "
    "YouTube thumbnail, realistic human face and proportions, realistic skin texture and pores, "
    "dramatic hard side light, muted desaturated colors, "
    "very detailed realistic face: dark brown eyes, heavy dark grey bags and shadows under the tired eyes, "
    "pale sallow greyish skin, sweat on the forehead, unshaven stubble, messy hair, grim haunted "
    "exhausted stare, mouth tightly closed in a worried frown, he looks broken, scared and in deep "
    "trouble, serious, not cartoon, not cute, not childish, no text, no letters, no words, no watermark"
)

# Retrato grande (diseño «retrato»): del pecho para arriba, puede llevar UN objeto en la mano.
ESTILO_PORTADA = (
    f"{CARA_PORTADA}, chest-up portrait facing slightly to the side, "
    "plain pure white background, nothing else in the image, centered"
)

# Caras para poner dos o tres en fila (diseños «dos» y «tres»).
ESTILO_CARA = (
    f"{CARA_PORTADA}, head and shoulders portrait, the whole head and hair visible with white space "
    "above the head, the face big and centered, "
    "plain pure white background, nothing else in the image"
)

# Escena a toda pantalla (diseño «escena»): manos y objetos, luz de una lámpara.
ESTILO_ESCENA_PORTADA = (
    "gritty semi-realistic digital painting like a dark true crime documentary YouTube thumbnail, "
    "realistic people, muted dark desaturated colors, a single dramatic warm "
    "lamp light from above, deep shadows, cinematic close-up, tense atmosphere, not cartoon, not cute, "
    "not childish, no text, no letters, no words, no watermark"
)


def trabajos_portada(port: dict) -> list:
    """Las imágenes que hay que pintar para la portada, según su diseño (resumen.json → portada).
    Devuelve [nombre, prompt, ancho, alto]; portada.py las monta."""
    # En la portada van personas de verdad: si el guion copia «a round-headed stickman» de los
    # muñecos del vídeo, se quita (29/11).
    import re
    limpia = lambda t: re.sub(r"(?i)(a\s+)?round[- ]headed\s+stickman[:,]?\s*|stickman", "a man ",
                                re.sub(r"(?i)\s*helmet(?= hair)", "", t or "")).strip() or None
    port = {**port, "imagen": limpia(port.get("imagen")),
            "personajes": [{**x, "imagen": limpia(x.get("imagen"))} for x in (port.get("personajes") or [])]}
    diseno = port.get("diseno") or "retrato"
    if diseno in ("dos", "tres"):
        return [[f"portada-{i}.jpg", prompt_de(p.get("imagen", "a scared tired man"), estilo=ESTILO_CARA), 768, 768]
                for i, p in enumerate(port.get("personajes") or [], 1)]
    if diseno == "escena":
        return [["portada.jpg", prompt_de(port.get("imagen", "hands on a table under a lamp"),
                                          estilo=ESTILO_ESCENA_PORTADA), 1280, 720]]
    return [["portada.jpg", prompt_de(port.get("imagen", "a terrified young man, chest-up"),
                                      estilo=ESTILO_PORTADA), 768, 768]]


def prompt_de(descripcion: str, personajes: dict | None = None, quienes=None,
              estilo: str | None = None) -> str:
    """El texto completo de una imagen, en este ORDEN (28/11): aviso corto de dibujo, la ESCENA,
    los personajes y al final el estilo largo. FLUX.1-schnell solo lee ~256 piezas de texto: si
    el estilo va delante, lo que se corta es la escena, que es lo más importante."""
    quienes = [q for q in (quienes or []) if (personajes or {}).get(q)]
    aviso = [AVISO] if estilo is None else []      # la portada (fondo blanco) va sin él
    if estilo is None:
        # El muñeco va antes que el fondo: si FLUX corta el texto por largo, que corte el fondo.
        estilo = f"{PERSONAS}, {BASE}" if quienes else f"{SIN_PERSONAS}, {BASE}"
    partes = (aviso + [descripcion.strip()] + [personajes[q] for q in quienes] + [estilo])
    return ". ".join(p.rstrip(". ") for p in partes) + "."
