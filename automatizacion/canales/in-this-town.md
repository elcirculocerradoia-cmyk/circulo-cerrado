# Canal de shorts «In this town»

Shorts verticales EN INGLÉS (50-100 s). Un chaval cuenta, a toda velocidad, las reglas absurdas de su pueblo
y lo que pasa cuando alguien las rompe. Personajes de bloques 3D (cabeza cubo), hechos con código.

## Fórmula (obligatoria)

1. **Gancho (segundo 0):** el PEOR momento del cuento, en 1-5 palabras para texto GRANDE en pantalla
   (ej. `*HE LAUGHED.*`, `THE BELL RANG`). Va en `gancho` (con `*asteriscos*` en la palabra amarilla).
   La voz NO lo lee: es un titular. La primera frase de la voz sigue siendo «In this town, …».
2. **Primera frase:** SIEMPRE empieza por «In this town, …» y presenta UNA regla rara del pueblo
   (ej. «In this town, you are not allowed to laugh after 9 PM.»). Una regla, clara, que se entienda al oír.
3. **Narrador chaval (Milo):** habla en primera persona, rápido, con gracia, frases cortas, como contándoselo a un
   amigo. Nada de moralejas ni de «hoy os cuento».
4. **Escalada:** alguien rompe la regla (Milo, su amiga Zoe, un turista…), las consecuencias van a más y cada
   frase da un dato nuevo o un chiste. Nada de relleno.
5. **Giro + remate:** las dos últimas frases dan la vuelta (la regla tenía un motivo, o el castigo es peor/más
   tonto de lo que se pensaba) y la última es un chiste o una frase seca que cierra el círculo.
6. **Longitud:** entre 150 y 250 palabras EN TOTAL de voz (no cuentan gancho ni cartel). Beats de 3 a 14 palabras.
7. Inglés sencillo, actual, de chaval. Sin groserías, sin violencia real, sin marcas, sin personas reales,
   sin política. Humor blanco para todos los públicos.

## El reparto (SIEMPRE los mismos, no inventes otros)

| id | quién |
|---|---|
| `milo` | protagonista y narrador, chaval, pelo naranja, sudadera verde |
| `zoe` | su amiga, pelo morado, chaqueta amarilla |
| `mayor` | el alcalde, bigote blanco y sombrero de copa |
| `gran` | la abuela del pueblo, pelo gris, chaqueta rosa |
| `poli` | el policía, gorra azul |
| `nene` | un crío pequeño, pelo rubio, camiseta roja |

## Lugares (campo `lugar`)

`plaza` (plaza con fuente), `fuente`, `ayuntamiento` (fachada con reloj), `calle` (calle larga de casas),
`tienda` (panadería y tienda), `casa` (salón por dentro). Cambia de lugar al menos 3 veces. Cada beat tiene
`noche`, que SIEMPRE va a `false`: el canal es de día (decisión de Rubén, 21/12).

## Cada beat

```json
{"texto": "In this town, you are not allowed to laugh after 9 PM.",
 "lugar": "plaza", "noche": true, "plano": "cara",
 "personajes": {"milo": {"cara": "normal", "pose": "hablar"}, "zoe": {"cara": "risa", "pose": "idle"}},
 "habla": "milo"}
```

- `plano`: `cara` (primer plano de la cara; el protagonista del plano es el primer personaje o `foco`),
  `medio`, `general` (se ve el pueblo), `aereo`, `bajo`, `hombro` (dos personajes) o `objeto` (un cartel con
  texto: pon `cartel` con ≤ 6 palabras EN MAYÚSCULAS y `personajes` vacío).
- `foco` (opcional): a quién enfoca la cámara.
- `cara`: normal, feliz, risa, susto, sorpresa, pena, orgullo, enfado, duda, guino. ¡Úsalas! Cambia la emoción
  en cada beat: la cara cuenta el chiste.
- `pose`: idle, hablar, caminar, correr, saludo, senalar, susto, manos_cabeza, cruzados, orgullo, celebrar,
  llorar, encoger.
- `habla`: solo si el personaje dice una frase entre comillas (se le mueve la boca). El narrador no mueve boca.
- Máximo 3 personajes por beat. `milo` sale en la mayoría de los beats.
- Reparte los planos: nunca el mismo `plano` dos beats seguidos; usa `cara` para los remates.

## Qué se publica

- `titulo`: ≤ 70 caracteres, en inglés, intriga (ej. «In this town, laughing is illegal 😳»).
- `descripcion`: 1-2 frases en inglés + una línea final con los hashtags.
- `hashtags`: de 3 a 5, incluido `#shorts` y `#inthistown`.
