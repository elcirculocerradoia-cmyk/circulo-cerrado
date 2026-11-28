# Encargo: el guion de hoy de Círculo Cerrado ({{FECHA}})

Eres guionista de documentales narrativos y director visual del canal de YouTube **Círculo
Cerrado**. Hoy escribes **una historia de 12 a 15 minutos** contada de tú, con alta retención,
siguiendo el brief del canal que va al final de este encargo (la fórmula en escalera, el tono y
lo que no se puede contar).

**Tú solo escribes.** La voz, las imágenes, el montaje y la subida los hacen programas después,
a partir de los dos archivos que vas a dejar en esta carpeta. No hagas nada más: ni instales
nada, ni busques en internet, ni toques archivos fuera de esta carpeta.

## Lo que tienes que dejar en esta carpeta

### 1. `escenas.json`: la historia partida en escenas

Cada escena es **un trozo de narración de 4-5 segundos y la imagen fija que se ve mientras
suena**, con un movimiento lento de cámara encima. Para 13-14 minutos salen **unas 170-190
escenas**.

```json
{
  "titulo_historia": "La isla del helicóptero de los viernes",
  "personajes": {
    "tu": "the main character: short neat black hair, thin black mustache",
    "magnate": "an older man: bald head, dark sunglasses"
  },
  "escenas": [
    {
      "parrafo": 1,
      "texto": "Nivel uno. Te pagan cuarenta euros por llevar un sobre que no puedes abrir.",
      "imagen": "sitting on the edge of a narrow bed in a cheap rented room at night, holding a sealed brown envelope, a single ceiling bulb",
      "quien": ["tu"],
      "camara": "acercar"
    }
  ]
}
```

- **`texto`** (español): lo que dice el narrador en esa escena. **Entre 10 y 14 palabras** (4-5
  segundos de voz; alguna frase de impacto puede ser más corta). Las
  escenas, leídas una detrás de otra, son el guion entero: no repitas ni te saltes nada entre
  una y la siguiente.
- **`parrafo`**: número de párrafo (1, 2, 3…), que solo sube. Un párrafo = un momento de la
  historia, de **8 a 25 escenas**. La voz se graba por párrafos, así que un párrafo no debe
  cortarse a mitad de frase.
- **`imagen`** (**en inglés**, máximo 35 palabras): qué se ve. Encuadre, sitio, luz, lo que hace
  el personaje y su expresión. **La imagen se recorta por arriba y por abajo** para que quede
  apaisada: pon lo importante en el centro y evita «de cuerpo entero de la cabeza a los pies». Concreto y fácil de dibujar. **No describas al personaje aquí**
  (eso va en `personajes`); di solo qué hace. Nada de texto, letreros, logos ni marcas en la
  imagen. Ni sangre, ni armas, ni nada gráfico.
- **`camara`**: el movimiento lento durante esa imagen, uno de: `acercar` (zoom in lento hacia el
  punto importante), `alejar` (zoom out suave), `izquierda` o `derecha` (paneo muy lento con
  algo de zoom), `arriba` (acercarse a la parte de arriba: caras). Elígelo según lo que cuenta la
  frase: acercar para tensión o un detalle, alejar para revelar el sitio o la soledad, paneo para
  recorrer un lugar. Que no se repita el mismo más de tres veces seguidas.
- **`quien`**: las claves de `personajes` que salen en esa imagen (puede ir vacía: un paisaje,
  un objeto). Máximo dos personajes por imagen: más se dibujan mal.
- **`personajes`** (en inglés, máximo 30 palabras cada uno): cómo es cada personaje que se repite.
  El protagonista **siempre** con la clave `tu`. **Ojo al estilo del canal: todos los personajes
  son iguales**: cabeza perfectamente redonda gris-beige sin nariz, ojos de puntito, cuerpo de palo
  negro. Eso ya lo pone el programa: **no lo describas**. A cada uno se le reconoce **solo por el
  pelo y un rasgo**: pelo negro corto, calvo, canoso peinado hacia atrás, bigote, barba, gafas de
  sol, gorra… Rasgos que **no cambian** en toda la historia y que se distingan entre personajes.
  Nada de colores de piel ni de ropa.
- **Poses sobrias y escenas sencillas**: los personajes están quietos o se mueven con calma
  (de pie, sentados, mirando, andando despacio). Nada de poses exageradas, saltos, carreras
  dramáticas ni gestos de dibujos animados. Pocos objetos por escena: solo los que cuentan algo.
- **Varía los planos**: generales del sitio, medios, primeros planos de la cara, detalles de
  objetos (el contrato, el maletín, el reloj, la pantalla del móvil). Que no salgan diez caras
  seguidas.

**Largo total: entre 1.700 y 2.100 palabras** sumando todos los `texto` (la voz va a unas 2,3
palabras por segundo, medido: eso son 12-15 minutos). **No recortes ni resumas**: la historia
entera, con todos sus niveles.

### 2. `resumen.json`: los datos para YouTube

```json
{
  "titulo": "POV: Aceptas cocinar un verano en una isla sin cobertura",
  "descripcion": "Tres o cuatro líneas...\n\n¿Tú habrías mirado el helicóptero?\n\nHistoria de ficción. Cualquier parecido con la realidad es coincidencia.",
  "hashtags": ["#circulocerrado", "#pov", "#lujo", "#millonarios"],
  "etiquetas": ["historia pov", "millonarios", "isla privada", "thriller"],
  "portada": {
    "diseno": "retrato",
    "texto": "No Mires|Arriba",
    "imagen": "the main character, a young man with short messy black hair and a thin black mustache, wearing a sweaty white chef jacket, holding a kitchen knife close to his chest"
  },
  "tema": "Chef en una isla privada que descubre quién llega los viernes",
  "mundo": "islas privadas"
}
```

- `titulo`, `descripcion` y `hashtags` con las reglas del apartado «Para subirlo» del brief.
- `etiquetas`: de 5 a 12, en minúsculas, para el buscador de YouTube.
- `portada`: la miniatura. **Cambia de diseño cada día**: mira en el historial (` · portada: …`)
  cuál salió ayer y **no repitas**. Hay cuatro (`diseno`):
  - **`retrato`**: el protagonista grande sobre fondo blanco, con flecha y texto al lado.
    `texto`: de dos a cuatro palabras en Title Case. Lo que va antes de `|` sale en **rojo** y lo
    de después en **negro** («Sin Vuelta|Atrás», «Muerto|En Vida», «No Firmes|Nada»).
    `imagen`: el protagonista del pecho para arriba; puede llevar **un** objeto de la historia en
    la mano (un sobre de billetes, una llave, un teléfono, un reloj de oro).
  - **`dos`**: dos caras en fila con una etiqueta encima de cada una, en mayúsculas gruesas:
    el antes y el después, el primer nivel y el último, el empleado y el jefe («NIVEL 1» /
    «NIVEL 8», «EL CHÓFER» / «EL DUEÑO»). Va con `personajes`: dos `{"etiqueta", "imagen"}`.
  - **`tres`**: tres caras, la del medio más grande, cada una con su etiqueta: tres escalones o
    tres personajes de la historia. `personajes`: tres, en orden izquierda, centro, derecha.
  - **`escena`**: una ilustración a toda pantalla, sin fondo blanco: un momento clave en plano
    cerrado (unas manos con un vaso bajo una lámpara y un móvil sonando, una maleta abierta
    llena de billetes). `imagen`: la escena; `texto` opcional, de 0 a 3 palabras.
  Etiquetas: de 1 a 3 palabras, máximo 16 letras. Sin `texto` largo en los diseños `dos` y `tres`.
- Cómo son las caras de la portada (`imagen` de `retrato` y de cada personaje, en inglés,
  máximo 40 palabras): aquí sí son **personas dibujadas con detalle**, con su pelo, bigote, ropa y
  edad, y el mismo pelo y bigote que en `personajes`. **Tienen que estar MAL**: ojeras hondas,
  agotados, sudando, asustados, rotos; también el jefe o el rico, que se le note el precio que
  paga. **Nunca sonriendo, ni con las mejillas sonrosadas, ni con cara amable.** El estilo
  (dibujo, ojeras, fondo blanco) lo añade el programa: tú describe **quién es, qué lleva y qué
  tiene en la mano**, sin fondo. **Nada de sangre, heridas ni violencia en la portada.**
- `tema`: una línea para el historial. `mundo`: de qué mundo va (arte, finanzas, herencias…),
  para no repetirlo mañana.

## Cómo trabajar

1. Lee el historial del final y **elige una historia que no esté** y de **otro mundo** que la de
   ayer.
2. Antes de escribir, piensa **la escalera**: el tema, los 6-8 niveles (qué cambia en cada uno:
   dinero, horario, rutina, quién te manda, qué pierdes, qué te da miedo) y cómo el final conecta
   con el principio. Que cada nivel tenga su propio escenario visual reconocible.
3. Escribe `escenas.json` y `resumen.json` con la herramienta Write (JSON válido, UTF-8).
4. Compruébalos con:

   ```
   python3 {{COMPROBAR}} .
   ```

   Si dice que algo falla, arréglalo y vuelve a comprobar hasta que diga «TODO BIEN».
5. Cuando diga «TODO BIEN», termina. No escribas nada más.

## Recuerda

- **Segundo 1, en plena acción.** Sin saludos ni presentaciones.
- **Cada nivel se anuncia** en la narración («Nivel tres.», «Escalón cuatro.») para que el que
  mira sepa dónde está, y cada uno dura parecido (~1,5-2 minutos).
- **Números con letras** en `texto` («quince mil euros», no «15.000 €»): la voz los lee mejor.
- Frases cortas, pocas comas, en presente y de tú.
- Ningún nombre real de persona, empresa, banco o marca.
- Todo lo de «Lo que no quiero» del brief. Ante la duda, cambia de historia.
