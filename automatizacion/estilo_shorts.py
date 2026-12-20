"""
Estilo de los SHORTS «In this town» (20/12/2026, Rubén): personajes de bloques como los de esos
canales: cabeza cuadrada, cuerpo de piezas rectangulares, aspecto de juguete de plástico, cara
plana 2D muy expresiva, y un pueblo de colores low-poly. Vertical 9:16.

Los personajes son de DISEÑO PROPIO (ropa, pelo y caras nuestras). No se escribe el nombre de
ningún juego ni marca en los prompts.
"""

ANCHO_V, ALTO_V = 576, 1024      # 9:16, múltiplos de 64

AVISO = "3D render of blocky toy-like characters in a colorful low-poly town"

# El muñeco: igual en todos los shorts. Cada personaje solo cambia de pelo y ropa.
PERSONAS = (
    "every character is a blocky toy avatar with a perfectly square cube head, a rectangular block "
    "torso and stiff rectangular block arms and legs, glossy smooth plastic look, a simple flat "
    "cartoon face with big round expressive eyes and a small mouth, bright flat clothes"
)

SIN_PERSONAS = "no people, empty toy town scene made of smooth plastic blocks"

BASE = (
    "bright saturated colors, clean simple low-poly 3D shapes, soft studio lighting, slight depth of "
    "field, vertical 9:16 composition, the subject large in the center, no text, no letters, "
    "no watermark"
)


def prompt_short(descripcion, personajes=None, quienes=None):
    quienes = [q for q in (quienes or []) if (personajes or {}).get(q)]
    partes = [AVISO, descripcion.strip()] + [personajes[q] for q in quienes] + \
             [PERSONAS if quienes else SIN_PERSONAS, BASE]
    return ". ".join(p.rstrip(". ") for p in partes) + "."
