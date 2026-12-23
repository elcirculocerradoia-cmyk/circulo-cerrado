# storyboard.json: el formato y la biblioteca

Claude escribe un `storyboard.json` por Short. `python <SKILL>/blocky.py plan PROYECTO` lo revisa y lista cada
problema (un nombre que no existe, un índice de palabra fuera de rango, un lugar que no existe). Los índices de las
palabras salen de `words.json` (muéstralos).

Las claves y los valores que lee el programa van en inglés, como en los ejemplos (`"frame": "close"`,
`"act": "cheer"`). Entre paréntesis está lo que significa cada uno. Los textos que se ven (carteles, neones,
camisetas, `"hold": "sign:..."`) van en el idioma del guion.

## Nivel superior
```json
{
  "title": "La mochila de ladrillos",
  "set": "street", "mood": "day", "set_args": {"sign": "PERRO PERDIDO"},
  "cast": {
    "max": {"look": "teen", "at": "left", "face": "cam", "over": {"bag": 0.3}},
    "mia": {"look": "girl", "at": [1.2, 0.3], "face": "max"}
  },
  "props": [{"prop": "bench", "at": [2.0, -1.0], "yaw": 0.4}],
  "shots": [ ... ],
  "end_pad": 0.6
}
```
* `cast`: el reparto. Cada nombre (`max`, `mia`) es el que usas después en los planos.
* `at`: el nombre de un lugar del primer escenario, o `[x, z]` en metros (el centro del escenario es 0,0; el lado de la
  cámara es +z).
* `face`: `"cam"` (el lado del público, +z; es fijo, así que los planos desde atrás muestran la espalda), el nombre de
  otro del reparto, o grados (0 = hacia +z).
* `over`: cambia cualquier clave del aspecto, por ejemplo `{"shirt": "#7a2e2e", "bag": 0.5, "print": "EQUIPO"}`.
* `end_pad`: segundos de imagen después de la última palabra (`silent` muestra el valor para una duración exacta).

## Planos (`shots`)
```json
{"w": 7, "frame": "close", "on": "max", "angle": -20, "height": "eye",
 "set": "shop", "mood": "golden", "cast": ["max", "clerk"],
 "do": [ ... ]}
```
* `w`: la palabra en la que cae el corte (los cortes siempre caen justo cuando empieza una palabra). Los planos de más
  de ~1,6 s se dividen en subplanos (~1,4 s) con otro ángulo y un encuadre más cerrado; dentro de cada subplano la
  cámara se acerca ~9 % por segundo.
* `frame` (la altura que se ve a la distancia del sujeto, y dónde queda la cabeza):

| frame | altura visible | cabeza |
|---|---|---|
| `wide` (general) | 3,80 m | - |
| `full` (cuerpo entero) | 2,35 m | - |
| `medium` (plano medio) | 1,90 m | a 30 % del borde de arriba |
| `close` (primer plano) | 1,45 m | a 36 % del borde de arriba |
| `face` (cara) | 1,00 m | a 42 % del borde de arriba |
| `two` (dos o más personas) | 2,30 m | - |
| `ots` (por encima del hombro) | 1,80 m | a 35 % del borde de arriba |
| `insert` (detalle) | 0,80 m | - |

  `two` y cualquier plano con `"on": [a, b]` encuadran al grupo según su ancho en pantalla. `ots` (con
  `"on": [a, b]`) mira por encima del hombro de a hacia b. `insert` necesita `"at": [x, y, z]` (el primer plano de un
  objeto).
* `angle`: grados alrededor del sujeto. Con un sujeto, se cuenta desde hacia dónde mira (0 = de frente, 90 = de
  perfil, 140 = tres cuartos de espaldas, para mostrar algo que lleva en la espalda). Con grupos (`"on": [a, b]`) y en
  planos con `"world_angle": true`, se cuenta alrededor del escenario (0 = desde +z). Si alguien queda en la línea del
  lente o los del grupo se tapan, el ángulo gira solo, en pasos de 20 grados. En interiores, la cámara se queda dentro
  de la habitación.
* `height`: `eye` (a la altura de los ojos), `low` (desde abajo: poder, sorpresa), `high` (desde arriba: pequeño,
  triste), `top` (desde arriba del todo).
* `set`, `set_args`, `mood` y `cast` siguen valiendo en los planos siguientes hasta que cambien. Una escena cambia
  solo cuando cambia el escenario o la luz. `cast` lista quién está en la escena (a los demás no se los dibuja). Para
  llevar a alguien a un escenario nuevo, usa `"act": "teleport"` en la primera palabra del plano.
* `fov` (50 por defecto), `dist` (multiplica la distancia del lente), `fg: false` (sin objeto en primer plano),
  `lock: true` (sin subplanos extra).

## do: qué pasa y en qué palabra
Cada elemento: `{"w": palabra, "who": nombre_del_reparto, ...}` con cualquiera de estos:
* `"act"`: `cheer` (celebrar), `clap` (aplaudir), `confess` (confesar), `cry` (llorar), `dance` (bailar), `facepalm`
  (mano a la cara), `jump` (saltar), `nod` (asentir), `point` (señalar), `point_fwd` (señalar al frente), `pop` (un
  saltito en el lugar, para revelaciones), `recoil` (retroceder del susto), `shake` (negar con la cabeza), `shrug`
  (encogerse de hombros), `sit` (sentarse), `stagger` (tambalearse), `talk` (hablar con las manos), `think` (pensar,
  mano al mentón), `wave` (saludar con la mano), `walk`/`run` (caminar/correr, con `"to"`: un lugar o [x, z], y
  `"from"` opcional), `teleport` (aparecer en otro lugar, con `"to"`), `turn` (girar, con `"face"`), `look` (mirar, con
  `"at"`), `idle`/`stand` (quedarse quieto; termina `sit`, `talk` y `dance`), `drop` (se le caen las cosas:
  `"n": 12`).
  Opciones de los gestos: `wave`/`point`/`point_fwd` aceptan `"side": "L"|"R"` (señala hacia un costado del cuadro, no
  hacia el lente); `sit` acepta `"h"` (altura del asiento, en m); cualquier gesto acepta `"dur"` (en s). `confess` =
  mano en el pecho y después abierta hacia quien escucha; `stagger` = cargar con un peso que cuesta. Un `teleport`
  termina `sit`, `talk` y `dance`.
* `"expr"`: `angry` (enojo), `cry` (llanto), `grin` (sonrisa grande), `joy` (alegría), `love` (amor), `neutral`
  (neutral), `o` (boca en "o", asombro), `sad` (tristeza), `shock` (susto), `scream` (grito, boca enorme), `laugh` (carcajada), `sleepy` (sueño), `closed` (ojos bien cerrados), `peek` (un ojo abierto), `sly` (pícaro), `smile`
  (sonrisa), `talk` (hablando), `worried` (preocupación).
* `"look"`: el nombre de alguien del reparto, `"cam"`, un lugar, `[x, z]` o `[x, y, z]` (la cabeza y los ojos lo
  siguen, con suavidad).
* `"face"`: gira el cuerpo (un nombre del reparto, `"cam"`, grados).
* `"say": [primera, última]`: la boca se mueve en esas palabras; mueve las manos al hablar, salvo con
  `"hands": false`.
* `"hold"`: lo que lleva en la mano: `phone` (teléfono), `cup` (taza), `box` (caja), `book` (libro), `icecream`
  (helado), `planet` (planeta), `wrench` (llave inglesa), `letter` (carta), `money` (dinero), `sign:TU TEXTO` (un
  cartel con texto), o `null` (nada).
* `"wear"`: claves del aspecto que cambian desde esa palabra; los números cambian con un pequeño rebote.
  `{"bricks": 3}` define cuántos ladrillos lleva el personaje en la mochila: los nuevos caen de a uno desde arriba con
  una sacudida y el personaje se inclina más con cada uno (dale a ese personaje
  `"over": {"acc": ["backpack"], "bricks": 0}`). `"act": "drop"` los hace saltar, primero el de arriba, y quedan en el
  piso de ese escenario.

## Biblioteca

### Escenarios y lugares
| escenario | lugares |
|---|---|
| `street` (calle) | `center` (0, 0), `left` (-1.8, 0.4), `right` (1.8, 0.4), `bench` (banco: 4.2, -1.0), `sidewalk` (acera: 0, -3.1), `road` (calzada: 0, -7.0), `hydrant` (hidrante: 2.0, -2.2), `mailbox` (buzón: -2.9, -2.0), `far` (lejos: 0, -12.2) |
| `shop` (tienda) | `center` (0, 0), `counter` (mostrador: 3.6, -0.6), `behind_counter` (detrás del mostrador: 3.6, -2.3), `aisle` (pasillo: -1.6, -0.6), `left` (-2.4, 0.3), `right` (2.0, 0.6), `fridge` (refrigerador: 5.7, -2.6), `door` (puerta: -5.5, 1.5) |
| `room` (habitación) | `center` (0, 0), `bed` (cama: -2.2, -0.6), `desk` (escritorio: 2.4, -1.6), `window` (ventana: 0.6, -2.4), `door` (puerta: 3.5, 1.2), `left` (-1.4, 0.3), `right` (1.4, 0.3) |
| `space` (espacio) | `center` (0, 0), `rocket` (cohete: -3.2, -3.6), `dome` (cúpula: 5.0, -4.8), `rover` (vehículo explorador: 2.2, -1.4), `crater` (cráter: -3.5, -1.4), `left` (-1.8, 0.4), `right` (1.8, 0.4) |

`center` es el centro, `left` la izquierda y `right` la derecha.

* `street`: césped (donde se actúa), acera, calzada con un vehículo junto a la acera, cercas de madera, casas de
  ladrillo y de tablas, árboles, banco, hidrante, buzón, faroles (encendidos de noche) y ventanas iluminadas de noche.
  `set_args`: `sign` (un cartel junto a la acera).
* `shop`: tienda con piso de baldosas, estantes con dos filas de productos, mostrador + caja registradora,
  refrigeradores iluminados, cartel de neón, etiquetas de precio, cajones de fruta y luces de techo. `set_args`: `sign`
  (texto del neón), `tag` (precio), `wall` (color de la pared).
* `room`: dormitorio con cama, escritorio + monitor + lámpara de escritorio, estantería, armario, alfombra, planta,
  ventana y póster. `set_args`: `poster` (texto), `wall`, `blanket` (colores de la pared y de la manta).
* `space`: planeta polvoriento, cráteres, rocas, cristales y plantas que brillan, cohete, base con cúpula, vehículo
  explorador y dos planetas en el cielo.
* En cualquier escenario, `set_args` acepta `"floor"`: `lava`, `water`, `ice`, `candy`, `gold`, `snow`, `slime` o un color "#rrggbb": todo el
  suelo se convierte en eso. Para que pase a mitad de la historia, repite `set` con el nuevo `set_args` en ese plano.
Cada plano lleva solo un objeto en primer plano, cerca del lente (flores, una caja, una planta, rocas).

* `square` (plaza): ayuntamiento de ladrillo con torre del reloj, fuente, tablón de avisos, farolas. Lugares: `center`, `left`,
  `right`, `board` (tablón: 3.0, -2.5), `fountain` (-3.0, -3.0), `steps` (escalera: 0, -12.6), `door`, `bench`. `set_args`: `notice`
  (texto del tablón), `sign` (rótulo del edificio).
* `park` (parque): césped, camino, columpios, colina con árbol, estanque, banco. Lugares: `center`, `left`, `right`, `path` (0, -2.8),
  `swings` (columpios: -4.1, -4.2), `bench` (1.6, -3.8), `pond` (orilla del estanque: 3.4, -5.0), `far` (0, -9.0).
* `school` (clase): pizarra, mesas a los lados, ventanas. Lugares: `center`, `left`, `right`, `board` (pizarra: 0, -3.6), `desk` (mesa del
  profesor: -3.6, -2.0), `door` (5.6, 1.6), `window` (3.9, -3.4). `set_args`: `board` (texto de la pizarra), `wall`.
* `kitchen` (cocina): encimera con ventana (superficie a y = 0,98, z = -3,1), horno, nevera, mesa. Lugares: `center`, `left`, `right`, `table`
  (1.5, -0.8), `stove` (-2.9, -2.4), `fridge` (3.2, -2.2), `window` (0, -2.5), `door` (-4.2, 1.2). `set_args`: `wall`.

### Luces (`mood`)
`day` (día: sol de la tarde desde adelante y a la izquierda del lente), `golden` (dorada: sol bajo y cálido, sombras
largas; para el drama y los finales), `night` (noche: luz de luna, estrellas, las lámparas cálidas del lugar sostienen
la escena, ventanas iluminadas), `space` (espacio: cielo negro con estrellas, sol duro).
Regla práctica: día para el planteo, noche para el peor momento, dorada para el giro y el final.

### Personajes (`look`)
| look | parte de arriba | pelo | accesorios |
|---|---|---|---|
| `teen` (adolescente) | sudadera con capucha | peinado de lado | - |
| `friend` (amigo) | chaqueta | corto | auriculares |
| `girl` (chica) | camiseta | dos moños | mochila |
| `dad` (papá) | camiseta | corto | gafas |
| `mom` (mamá) | cárdigan | melena corta | - |
| `clerk` (vendedor) | delantal | corto | gorra |
| `kid` (niño) | camiseta | corto | gorra |
| `grandpa` (abuelo) | chaleco | solo a los costados | gafas |
| `astronaut` (astronauta) | traje | corto | casco, mochila |
| `alien` (extraterrestre) | traje | sin pelo | antenas |

Reparto de «In this town» (cuerpo cuadrado; úsalos tal cual, con su nombre):

| look | cómo es |
|---|---|
| `milo` | pelo naranja, sudadera verde con cordones, vaqueros, zapatillas rojas |
| `zoe` | coleta morada, chaqueta amarilla de mangas claras con rayas |
| `max` | pelo castaño alborotado, sudadera roja, pantalón blanco |
| `kai` | tupé negro, chaqueta gris con botones, mangas y pantalón a rayas |
| `ben` | gorro azul con una B, sudadera azul con estrellas y BEN |
| `steve` | pelo de punta castaño, camiseta azul con estrella, cinturón |
| `rosa` | pelo largo oscuro, sudadera rosa con corazón |
| `leo` | pelo corto oscuro, camiseta naranja con rayo, cinturón blanco |
| `mayor` | alcalde: chistera, bigote blanco, traje y corbata roja |
| `gran` | abuela: pelo blanco, gafas, rebeca rosa |
| `poli` | policía: gorra, camiseta azul POLICE |
| `cartero` | gorra azul, polo azul, mochila |
| `nene` | crío rubio, camiseta de rayas rojas |

Cambia colores y partes de cada personaje con `over`: `skin` (piel), `shirt` (camiseta), `pants` (pantalón), `shoes`
(zapatos), `sole` (suela), `hair` (color de pelo), `hair_style` (`swept short ponytail buns bob sides none`: de lado,
corto, cola de caballo, dos moños, melena corta, a los costados, sin pelo; `fluffy spiky quiff long`: alborotado, de punta,
tupé, largo), `top` (`tee hoodie jacket cardigan vest apron suit`: camiseta, sudadera, chaqueta, cárdigan, chaleco,
delantal, traje espacial; `varsity`: chaqueta cerrada con botones; `formal`: traje con corbata), `acc` (lista: `cap beanie glasses
headphones backpack helmet antennae`: gorra, gorro de lana, gafas, auriculares, mochila, casco, antenas), `print`
(texto en la camiseta), `face` (`classic cute alien`: clásica, tierna, extraterrestre), `scale` (0.8 un niño .. 1.1),
`graphic` (`star circle emblem heart bolt`: dibujo en el pecho), `belt` (color del cinturón), `sleeves` (color de las mangas), `arm_stripes` y `leg_stripes`
(color de las rayas), `dots` (estrellitas por la ropa), `beanie_text` (letra del gorro), `bricks` (ladrillos en la mochila).

### Objetos que puedes poner (`props`)
`alien_plant` (planta extraterrestre), `bed` (cama), `bench` (banco), `bookshelf` (estantería), `bush` (arbusto),
`car` (vehículo), `chair` (silla), `counter` (mostrador), `crate` (cajón), `crystal` (cristal), `desk` (escritorio),
`dome` (cúpula), `flowers` (flores), `fridge` (refrigerador), `hydrant` (hidrante), `mailbox` (buzón), `plant`
(planta), `register` (caja registradora), `rock` (roca), `rocket` (cohete), `rover` (vehículo explorador), `shelf`
(estante), `sign` (cartel), `street_lamp` (farol), `trash_bin` (cesto de basura), `tree` (árbol), `wardrobe`
(armario). Ejemplos: `{"prop": "sign", "at": [1.5, -2.5], "words": "PERRO PERDIDO"}`,
`{"prop": "car", "at": [0, -8], "yaw": 1.57, "col": "#2f5fa0"}`.

Un prop con `"set": "school"` solo sale en ese escenario; sin `set`, sale en todos.

## Objetos de la historia (`things`)
Los `props` son decorado fijo. Lo que la historia nombra (una cometa, un reloj, unas ruedas) va en `things`: aparece, se mueve,
crece, se lleva encima y se puede enfocar.
```json
"objects": {"robot": {"parts": [
   {"shape": "box", "size": [0.4, 0.5, 0.3], "at": [0, 0.4, 0], "col": "#8a93a5", "mat": "metal"},
   {"shape": "ball", "size": [0.06], "at": [0.1, 0.55, 0.16], "col": "#7fffb0", "mat": "glow"}]}},
"things": [
   {"id": "cometa", "obj": "kite", "set": "park", "keys": [{"w": 12, "at": [1, 0.8, 0]}, {"w": 18, "at": [2.4, 3.2, -2]}]},
   {"id": "reloj", "obj": "clock", "set": "kitchen", "at": [-0.6, 0.98, -3.1], "s": 0.8},
   {"id": "ruedas", "obj": "skateboard", "on": "milo", "part": "feet", "w": 20, "until": 41}]
```
* `id`: su nombre, único. `obj`: uno ya hecho o uno de `objects`. `set`: el escenario donde está (ponlo siempre).
* `w` / `until`: palabra en la que aparece y en la que desaparece (con un saltito si no cae en un corte).
* `at`: `[x, y, z]`, con y = altura de su base sobre el suelo. `s`: escala. `yaw`: grados. `spin`: grados por segundo. `bob`: flota
  arriba y abajo (metros). `swing`: grados que se balancea colgado de su parte de arriba (una campana que suena: 16).
* `keys`: está en `at` justo en la palabra `w` y se mueve con suavidad hasta la siguiente; cada una acepta `s` y `yaw` (así crece,
  se cae o gira). `"cut": true` = salta sin moverse.
* `on` + `part`: pegado a un personaje: `feet` (lo levanta; si anda, rueda), `hand`, `chest`, `back`, `head`, `above` (flotando sobre
  la cabeza). Ahí `at` es un ajuste pequeño.
* Se puede enfocar: `"frame": "insert", "on": "reloj", "angle": 0` llena el cuadro con él (en `insert`, su tamaño da igual);
  `"on": ["milo", "cometa"]` encuadra a los dos. También vale en `look`, `face`: `"look": "cometa"`.

Ya hechos (alto aproximado en m): `alert` (exclamación), `arrow` (flecha hacia abajo), `balloon` (globo, 1,4), `bike` (bici, 1),
`book` (0,7), `bubble` (nube de pensamiento, 0,9), `cage` (jaula, 2), `cake` (tarta, 0,7), `cat` (0,8), `chicken` (gallina, 0,8), `clock` (reloj
redondo, 1), `digital_clock` (marca 11:59, 0,5), `dog` (0,9), `door` (puerta, 2,3), `ghost` (1,2), `gift` (regalo, 0,6), `heart` (0,6), `hourglass`
(reloj de arena, 1), `key` (llave, 0,8), `kite` (cometa, 1), `lantern` (farol, 0,5), `letter` (sobre, 0,4), `mirror` (espejo, 1,8), `notice` (hoja NEW
RULE, 1,2), `phone` (0,7), `photo` (foto de Milo y Zoe, 0,6), `photo_milo` y `photo_zoe` (solo uno), `question` (interrogación, 0,9),
`skateboard` (0,2), `star` (0,5), `suitcase` (maleta, 0,7), `throne` (1,8), `umbrella` (1,8), `fan` (ventilador tumbado, 2,3 de ancho;
ponle `spin`), `plug` (enchufe, 0,6), `bell` (campana, 1), `siren` (2,4), `brick_shoes` (para `part: feet`), `sandwich` (0,3), `trampoline` (0,5),
`bucket` (cubo de pintura, 0,5), `weight` (pesa de 100 KG, 0,6; en `chest` con `"at": [0, -0.04, 0.12], "s": 0.85`). En la mano o el pecho usa `s` 0,4 a 0,7.

`objects`: hasta 30 piezas. `shape` y `size`: `box` [ancho, alto, fondo], `ball` [radio], `cyl` y `cone` [radio, alto], `wedge` [ancho, alto,
fondo] (tejado). `at`: centro de la pieza (en `cone` y `wedge`, su base), con el suelo en y = 0 y el frente hacia +z. `rot`: grados [x, y, z].
`col`: "#rrggbb". `mat`: `plastic paint matte metal wood glow glass brick`. Una `box` acepta `text`, `ink`, `text_size`. Un personaje mide 1,4 m.

### Efectos en personajes (`wear`)
`{"lift": 2.5}` lo hace volar a 2,5 m agitando brazos y piernas; `{"lift": 0}` lo deja caer. La cámara los sigue; en un plano de varios
que vuelan a distinta altura caben todos. Si al empezar el plano ya debe estar arriba (o en el suelo), pon `lift` en la misma entrada
que `"act": "teleport"`: cambia de golpe. Sin eso, al cortar se le ve caer o subir desde la altura del plano anterior.
`{"alpha": 0.4}` lo vuelve transparente poco a poco (0 = desaparece, 1 = vuelve); `{"scale": 0.5}` lo encoge; los colores cambian
suavemente, por ejemplo de piedra: `{"skin": "#9a9a9a", "shirt": "#8a8a8a", "pants": "#7a7a7a", "hair": "#6f6f6f", "shoes": "#6f6f6f"}`.
`"statue": 1` (en `wear` u `over`) lo deja quieto como una estatua: ni respira ni parpadea.

## Lista antes de renderizar
* La regla se ve en el primer plano, con la cara del protagonista (un efecto que se vea: un cartel, una mochila, un
  brillo, un objeto).
* Una acción clara por plano, hacia el costado del cuadro (no hacia el lente).
* `check` pasa: cortes en las palabras, cabezas dentro del cuadro, subtítulos dentro del ancho seguro.
* Quien saluda o señala no lleva nada en esa mano (la maleta tapa la cara): déjala en el suelo con otro `thing`.
* Lo que la frase nombra se ve: si alguien «agarra algo pesado», lo tiene en brazos; si «miran abajo», `look` a un punto bajo delante de él.
* Los rótulos cortos con `text` (GRAVITY BELL, GIANT FAN) ayudan mucho a entender el chiste.
* La hoja de imágenes se entiende sin sonido.
