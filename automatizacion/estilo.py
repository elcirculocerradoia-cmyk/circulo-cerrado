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

# 28/11 (noche): Rubén pasó 10 capturas de referencia (pruebas/referencias/estilo-28-11/) y
# quiere que las imágenes se parezcan MUCHÍSIMO a ellas: dibujo animado 2D de serie para adultos,
# líneas negras limpias, colores planos con sombreado suave, mucha luz de ambiente (noche azul
# marino, atardecer naranja-rosa, ventanas y lámparas amarillas que brillan) y el fondo un poco
# desenfocado. Nada de texto: FLUX tiende a escribir letras.
BASE = (
    "2D adult animated TV series frame, clean bold black outlines, flat colors with soft cel shading "
    "and smooth gradient lighting, cinematic mood: deep navy blue night or orange pink dusk sky, warm "
    "yellow glowing windows and lamps, soft light glow, slightly blurred background for depth, "
    "not a photograph, not 3D, "
    "no text, no letters, no words, no watermark"
)

# Los muñecos de las referencias: cabeza redonda GRANDE (tan ancha como los hombros) con borde
# negro grueso, cara lisa gris-beige con sombra suave, el pelo como una sola mancha negra
# brillante encima, sin nariz ni orejas, ojos de puntito, cejas negras gruesas inclinadas
# (serio, enfadado), boca de una raya corta. El cuerpo: una silueta negra lisa y estrecha, brazos
# largos finos y manos negras como manoplas. Planos medios cerrados: la cabeza grande en el cuadro.
# NO escribir «no clothes» (Cloudflare lo rechazaba). Poses sobrias, nada «goofy».
# 29/11 (1.ª prueba): salían caras NARANJAS y el pelo como un mechón (de espaldas, una bola lisa):
# cara «pale light grey» y pelo «casco negro que tapa arriba y atrás». «every character is the same»
# para que, con dos personajes, el segundo no salga como un dibujo normal.
PERSONAS = (
    "every character is the same minimalist stickman: a big perfectly round head as wide as the "
    "shoulders with a thick black outline, smooth pale light grey face with soft shading, hair is a "
    "thick solid glossy black helmet shape covering the top and the back of the head with a short "
    "fringe, no nose, no ears, two small solid black dot eyes, thick angled black eyebrows, short "
    "straight line mouth, serious stern expression; the body and arms are a narrow flat solid black "
    "silhouette with black mitten hands; calm still pose; close medium shot, the big head large in "
    "the frame"
)

# Cuando no sale nadie (un sitio, un objeto): plano del lugar, como la casa de noche o la mesa
# con la lámpara de las referencias. Sin esto FLUX se inventa un muñeco o hace FOTOS.
SIN_PERSONAS = (
    "establishing shot of the place drawn in the same 2D animated style, no people, no characters, "
    "the object or place in the middle"
)

# Lo primero que lee FLUX en cada imagen (CLIP solo mira el principio).
AVISO = "2D adult animated cartoon frame with clean black outlines, not a photo"

ESTILO = f"{BASE}, {PERSONAS}"      # se mantiene por compatibilidad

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
