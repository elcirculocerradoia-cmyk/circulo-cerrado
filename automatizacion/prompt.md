# Encargo: el guion de hoy de Círculo Cerrado ({{FECHA}})

Actúa como **guionista experto en thrillers de supervivencia realista y director de fotografía**
del canal de YouTube **Círculo Cerrado**. Hoy escribes **un vídeo inmersivo en segunda persona
(«POV: …») de máximo 15 minutos**: entre **2.000 y 2.200 palabras de locución**, ritmo tenso,
frases cortas y sensoriales. El entorno y el fallo crítico de hoy van en «La semilla de hoy», al
final. Sigue el brief del canal que va al final de este encargo (el gancho, los cinco bloques,
las reglas anti-relleno y lo que no se puede contar).

**Tú solo escribes.** La voz, las imágenes, el montaje y la subida los hacen programas después,
a partir de los dos archivos que vas a dejar en esta carpeta. No hagas nada más: ni instales
nada, ni busques en internet, ni toques archivos fuera de esta carpeta.

## Lo que tienes que dejar en esta carpeta

### 1. `escenas.json`: el guion partido en frases, con 110-130 imágenes

Cada escena es **un trozo de narración de 4-5 segundos**. Para 2.000-2.200 palabras salen
**unas 170-200 escenas**. **Toca una imagen cada ~7 segundos: entre 110 y 130 en total**,
repartidas según lo que dura cada bloque (gancho ~9, trampa ~30, error ~38, límite ~38, final
~12). En la práctica: **2 de cada 3 escenas llevan `imagen`**; la que va sin `imagen` sigue con
la de la escena anterior (nunca más de 3 escenas seguidas con la misma imagen).

```json
{
  "titulo_historia": "POV: Se rompe tu hilo guía a cuarenta metros",
  "personajes": {
    "tu": "wearing a black diving mask and one grey air tank"
  },
  "escenas": [
    {
      "parrafo": 1,
      "bloque": "gancho",
      "texto": "El hilo guía se queda flojo en tu mano. Lo recoges. No hay nada al otro lado.",
      "imagen": "close-up, the stickman diver staring in fear at a cut white guide line in his black hand, narrow underwater cave with jagged rocks and brown silt, spotlight cone of his torch",
      "quien": ["tu"],
      "camara": "acercar"
    },
    {
      "parrafo": 1,
      "bloque": "gancho",
      "texto": "Tu linterna apunta a una nube marrón. Ni ves tus propios dedos."
    }
  ]
}
```

- **`texto`** (español): lo que dice el narrador en esa escena. **Entre 10 y 14 palabras** (4-5
  segundos de voz; alguna frase de impacto puede ser más corta). Las escenas, leídas una detrás
  de otra, son el guion entero, **limpio para la voz: sin acotaciones**, sin títulos de bloque,
  sin nada entre paréntesis. No repitas ni te saltes nada entre una y la siguiente.
- **`bloque`**: `gancho`, `trampa`, `error`, `limite` o `final` (los cinco bloques del brief, en
  ese orden). Respeta sus palabras: gancho ~150, trampa ~500, error ~650, límite ~650, final ~200.
- **`parrafo`**: número de párrafo (1, 2, 3…), que solo sube. Un párrafo = un momento de la
  historia, de **8 a 25 escenas**. La voz se graba por párrafos, así que un párrafo no debe
  cortarse a mitad de frase.
- **`imagen`** (**en inglés**, concisa pero visualmente clara, máximo 40 palabras), en orden
  cronológico con el guion. Sigue **ESTRICTAMENTE** esta estructura:
  «**[Tipo de plano: wide shot / medium shot / close-up / POV shot]**, **[el muñeco con una
  expresión clara de tensión, miedo o concentración, y lo que hace; o unas manos negras o un
  objeto clave sin letras]**, **[el escenario de supervivencia hostil con detalles claros]**,
  **[iluminación dramática: spotlight cone / cold night light / dim moody interior with soft
  shadows]**». El estilo (dibujo 2D, contornos negros gruesos, cuerpo negro…) lo añade el
  programa: **no lo escribas**, y no pidas fotos ni realismo. Nada de texto, letreros, pantallas
  con números, logos ni marcas en la imagen. Ni sangre, ni heridas, ni cadáveres. La imagen es
  apaisada: lo importante, en el centro.
- **Varía los planos:** **wide shot** (lo pequeño que eres en ese sitio: la balsa sola en el
  mar, el frontal en una galería enorme), **medium shot** (el muñeco y lo que hace),
  **close-up** (la cara con miedo, unas manos con la brújula, el manómetro) y **POV shot** (lo
  que ves con tus ojos: tus manos negras, tu equipo, la cuerda). Que no salgan tres iguales
  seguidos.
- **`camara`** (solo en las escenas con `imagen`): el movimiento lento durante esa imagen, uno
  de: `acercar` (tensión, un detalle), `alejar` (revelar el sitio o la soledad), `izquierda` o
  `derecha` (recorrer un lugar), `arriba` (acercarse a la parte de arriba: caras). Varíalo.
- **`quien`** (solo en las escenas con `imagen`): `["tu"]` si sale el muñeco protagonista (o sus
  manos); vacío si es solo el sitio o un objeto. Casi siempre uno o ninguno; dos solo si es
  imprescindible.
- **`personajes`**: `tu` (**máximo 12 palabras**, en inglés): **solo UN accesorio** que no cambia
  en todo el vídeo («wearing a black diving mask and one grey air tank», «wearing an orange life
  vest», «wearing a helmet with a headlamp»). **El muñeco lo pone el programa y siempre es el
  mismo**: cabeza redonda gris, cuerpo negro liso, sin pelo, sin barba y **sin ropa**. **Nunca**
  describas chaquetas, parkas, abrigos, sudaderas, gorros, pelo ni colores de ropa: es lo que
  hace que cada imagen salga con un personaje distinto, y el comprobador lo rechaza. Si sale
  otra persona (un compañero), otra clave con **otro** accesorio que se distinga.
- **Para que las imágenes salgan bien y parecidas entre sí:**
  - **Escenas sencillas:** un solo personaje (el protagonista) o ninguno; poses calmadas
    (de pie, sentado, agachado, mirando); pocos objetos, solo los que cuentan algo.
  - **Nada con números ni letras** (manómetros, relojes, pantallas, mapas, brújulas, radios,
    carteles): la IA los escribe mal. Cuéntalo en la voz y enseña otra cosa (la cara con miedo,
    las manos, el lugar). El comprobador lo rechaza.
  - **La expresión** del muñeco va en la imagen («terrified», «exhausted», «focused»); el estilo
    del dibujo lo pone el programa.

**Largo total: entre 2.000 y 2.200 palabras** sumando todos los `texto` (la voz va a unas 2,3
palabras por segundo, medido: eso son unos 15 minutos). **No recortes ni resumas.**

### 2. `resumen.json`: los datos para YouTube

```json
{
  "titulo": "POV: Se rompe tu hilo guía a cuarenta metros bajo tierra",
  "descripcion": "Tres o cuatro líneas...\n\n¿Tú habrías seguido nadando?\n\nHistoria de ficción basada en técnicas y datos reales de supervivencia.",
  "hashtags": ["#circulocerrado", "#pov", "#supervivencia", "#buceo"],
  "etiquetas": ["buceo en cuevas", "supervivencia", "pov", "cenote", "historia de supervivencia"],
  "portada": {
    "diseno": "retrato",
    "texto": "Sin Aire|Sin Salida",
    "imagen": "a terrified cave diver in his thirties, wet black hood pulled back, diving mask pushed up on his forehead, soaked exhausted face, holding a cut white guide line"
  },
  "tema": "Buceo en cenote: el sedimento borra la visibilidad y el hilo guía se rompe",
  "mundo": "Buceo en cuevas / cenotes"
}
```

- `titulo`, `descripcion` y `hashtags` con las reglas del apartado «Para subirlo» del brief.
- `etiquetas`: de 5 a 12, en minúsculas, para el buscador de YouTube.
- `portada`: la miniatura, de **máximo contraste**. **Cambia de diseño cada día**: mira en el
  historial (` · portada: …`) cuál salió ayer y **no repitas**. Hay cinco (`diseno`):
  - **`retrato`**: el protagonista grande sobre fondo blanco, con flecha y texto al lado.
    `texto`: de dos a cuatro palabras en Title Case. Lo que va antes de `|` sale en **rojo** y lo
    de después en **negro** («Sin Aire|Sin Salida», «Diez Por Ciento|De Batería»).
    `imagen`: el protagonista del pecho para arriba; puede llevar **un** objeto de la historia en
    la mano (una brújula, una bengala, un frontal, una cuerda cortada).
  - **`dos`**: dos caras en fila con una etiqueta encima de cada una, en mayúsculas gruesas:
    el antes y el después («HORA 1» / «HORA 30», «BAJANDO» / «ATRAPADO»). Va con `personajes`:
    dos `{"etiqueta", "imagen"}`.
  - **`tres`**: tres caras, la del medio más grande, cada una con su etiqueta: tres momentos
    («DÍA 1» / «DÍA 3» / «DÍA 6»). `personajes`: tres, en orden izquierda, centro, derecha.
  - **`escena`**: una foto a toda pantalla, sin fondo blanco: el momento clave en plano cerrado
    (una mano con un frontal que parpadea en una galería inundada, una balsa naranja sola en
    olas negras). `imagen`: la escena; `texto` opcional, de 0 a 3 palabras.
  - **`dato`**: un **número gigante** en rojo sobre una escena oscura con el muñeco muy pequeño
    al fondo. `texto`: el dato, de 1 a 9 caracteres, el que más miedo da de ESE vídeo
    («02:14», «10 %», «−38 °C», «40 m»). `pie` opcional, de 0 a 3 palabras en blanco debajo
    («DE AIRE», «PARA LA TORMENTA»). `imagen`: un **wide shot** del sitio con el muñeco diminuto
    en peligro, **en la mitad de abajo del cuadro** (arriba va el número), sin texto ni números
    dibujados (el número lo pone el programa).
  Etiquetas: de 1 a 3 palabras, máximo 16 letras. Sin `texto` largo en los diseños `dos` y `tres`.
- Cómo son las caras de la portada (`imagen` de `retrato` y de cada personaje, en inglés,
  máximo 40 palabras): **personas reales y destrozadas**: mojadas, heladas, sucias, agotadas,
  aterradas, con el mismo equipo que en `personajes`. **Nunca sonriendo.** El estilo (realista,
  ojeras, fondo blanco) lo añade el programa: tú describe **quién es, qué lleva y qué tiene en la
  mano**, sin fondo. **Nada de sangre ni heridas en la portada.**
- `tema`: una línea para el historial (el entorno concreto y lo que sale mal). `mundo`: el
  entorno de «La semilla de hoy», tal cual.

## Cómo trabajar

1. Lee «La semilla de hoy» y el historial del final. Con ese entorno y ese fallo, elige un lugar
   y una situación concretos que **no se parezcan a nada del historial**. Elige lo que **sepas
   de verdad**: si no conoces bien la técnica de ese entorno, cambia el lugar, no te inventes
   datos.
2. Antes de escribir, piensa: el **gancho** (el momento exacto en que todo sale mal), qué
   recursos tienes y cuáles faltan, **el primer error**, **la decisión desesperada** del acto
   tres, el **final seco**, y los **datos técnicos reales** de cada bloque. Después, las
   **110-130 imágenes**, agrupadas por bloque: qué se ve cada ~7 segundos.
3. Escribe `escenas.json` y `resumen.json` con la herramienta Write (JSON válido, UTF-8).
4. Compruébalos con:

   ```
   python3 {{COMPROBAR}} .
   ```

   Si dice que algo falla, arréglalo y vuelve a comprobar hasta que diga «TODO BIEN».
5. Cuando diga «TODO BIEN», termina. No escribas nada más.

## Recuerda

- **El segundo uno ya es peligro.** Sin «¿Alguna vez te has preguntado…?», sin saludos, sin
  presentaciones, sin «en este vídeo».
- **Segunda persona y presente:** «Sientes», «Miras», «Tu respiración…».
- **Detalles técnicos y físicos reales** en cada bloque (presión, narcosis de nitrógeno,
  hipotermia, brújula, bengalas, racionamiento…). Nada inventado.
- **Números con letras** en `texto` («ochenta bares», no «80 bar»): la voz los lee mejor.
- Frases cortas, sensoriales, pocas comas.
- Ningún accidente real ni nombre real de persona, empresa o marca.
- Todo lo de «Lo que no quiero» del brief.
