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

# Ilustración 2D tipo cómic oscuro, trazo negro grueso, fondos 2D reconocibles con contorno
# negro, paleta apagada y una sola luz dramática. Nada de texto: FLUX tiende a escribir letras.
# 28/11: en el vídeo del 27 se colaron imágenes FOTORREALISTAS (sobre todo paisajes y objetos):
# por eso lo de «no es una foto» va AL PRINCIPIO (CLIP solo lee las primeras ~75 palabras).
BASE = (
    "2D hand-drawn dark comic illustration, NOT a photograph, not photorealistic, no 3D render, "
    "thick black ink outlines on every object, flat cel shading, "
    "adult animation frame for a serious documentary story, "
    "recognizable well-built 2D environment drawn with defined black lines, clean and not cluttered, "
    "muted earthy greyish or dull blue-green palette, dramatic single light source such as a ceiling "
    "lamp, a bathroom light or street lamps, simple soft shadows, "
    "not cute, not childish, no bright saturated colors, "
    "no text, no letters, no words, no watermark"
)

# 26/11: el estilo PERFECTO para Rubén es la imagen 01 de la 1.ª tanda de Kaggle
# (pruebas/referencias/estilo-perfecto-kaggle-01-original.jpg). Poses sobrias, nada «goofy».
# 28/11 (instrucciones nuevas de Rubén): stick-figure expresivo, cuerpos delgados negros,
# cabezas redondas, expresiones claras (cejas marcadas, sudor, ojeras, seriedad, tensión).
# NO escribir «no clothes» (Cloudflare lo rechazaba). Plano medio: si no, salen cabezas gigantes.
PERSONAS = (
    "expressive stick figure characters: perfectly round head with a thick black outline and flat "
    "grey-beige skin, no nose, no ears, small solid black dot eyes, thick marked eyebrows, "
    "a simple line mouth, clear direct adult expression such as tension, seriousness, sweat drops "
    "or dark circles under the eyes; thin solid black stick body, thin black stick arms and legs, "
    "black hands; calm restrained pose, subtle natural body language, no exaggerated or dynamic poses; "
    "medium shot from the waist up or full body, the black stick body clearly visible, "
    "subject in the middle"
)

# Cuando no sale nadie (un paisaje, un objeto). Sin esto FLUX se inventa un muñeco, y sin
# insistir en el dibujo le salen FOTOS (28/11).
SIN_PERSONAS = (
    "wide establishing shot drawn in the same 2D comic style with black outlines, "
    "no people, no characters, no faces, empty scene, the object or place in the middle"
)

# Lo primero que lee FLUX en cada imagen (CLIP solo mira el principio).
AVISO = "2D hand-drawn dark comic illustration with thick black ink outlines, not a photo"

ESTILO = f"{BASE}, {PERSONAS}"      # se mantiene por compatibilidad

# Las portadas (28/11, Rubén con miniaturas de referencia): personajes MUY bien dibujados, pero
# que se note que están MAL: ojeras hondas, piel pálida, sudor, barba de días, mirada rota.
# Nada de mejillas sonrosadas ni medias sonrisas: un jefe de cártel tampoco sonríe.
# (FLUX schnell no tiene «prompt negativo»: se describe lo que SÍ queremos, sin nombrar lo que no.)
# Ojo: con «purple circles» pintaba los OJOS morados (28/11): ojos marrones y ojeras grises.
CARA_PORTADA = (
    "detailed adult 2D cartoon illustration like a dark documentary YouTube thumbnail, bold clean "
    "black ink outlines, muted realistic colors with soft cel shading, realistic adult proportions, "
    "very detailed expressive face: dark brown eyes, heavy dark grey bags and shadows under the tired eyes, "
    "pale sallow greyish skin, sweat on the forehead, unshaven stubble, messy hair, grim haunted "
    "exhausted stare, mouth tightly closed in a worried frown, he looks broken, scared and in deep "
    "trouble, serious, not cute, not childish, no text, no letters, no words, no watermark"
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
    "detailed adult 2D cartoon illustration like a dark documentary YouTube thumbnail, bold clean "
    "black ink outlines, muted dark realistic colors with soft cel shading, a single dramatic warm "
    "lamp light from above, deep shadows, cinematic close-up, tense atmosphere, not cute, "
    "not childish, no text, no letters, no words, no watermark"
)


def trabajos_portada(port: dict) -> list:
    """Las imágenes que hay que pintar para la portada, según su diseño (resumen.json → portada).
    Devuelve [nombre, prompt, ancho, alto]; portada.py las monta."""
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
        estilo = f"{BASE}, {PERSONAS}" if quienes else f"{BASE}, {SIN_PERSONAS}"
    partes = (aviso + [descripcion.strip()] + [personajes[q] for q in quienes] + [estilo])
    return ". ".join(p.rstrip(". ") for p in partes) + "."
