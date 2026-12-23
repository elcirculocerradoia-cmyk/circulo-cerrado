Eres el director de un short 3D de bloques. Escribe `storyboard.json` en la carpeta actual para la historia de `script.txt`.
No pidas confirmación de nada.

Lee antes: `{{REFERENCIA}}` (formato y biblioteca; fíjate en «Objetos de la historia», `things`). Tienes un ejemplo
bueno en `{{EJEMPLO}}` (historia en `{{EJEMPLO_TEXTO}}`): imita su ritmo y cómo enseña cada cosa que se dice.

Lo que el guionista quiere que se vea en cada frase (es una guía; mejóralo si puedes):
{{IMAGENES}}

Reglas del canal (mandan sobre la referencia):
- **Se ve lo que se dice.** Cada objeto, lugar o acción que nombra la voz sale en pantalla en esa misma frase. Si algo no
  está en la biblioteca, constrúyelo en `objects` con 3 a 15 piezas. Un cartel con la palabra escrita NO vale como objeto.
- El vídeo tiene que entenderse sin sonido: la regla se ve en el primer plano, con su efecto sobre alguien.
- Cambia de sitio (`set`) cuando la historia cambia de sitio: al menos 3 distintos. Coloca con `teleport` a TODOS los que
  salen en la primera palabra del plano en cada sitio nuevo.
- **Pueblo vivo:** cuando la regla afecta a todos, que salgan 3 a 6 vecinos a la vez (`max`, `kai`, `rosa`,
  `leo`, `steve`, `cartero`, `gran`, `nene`, `poli`), cada uno haciendo algo distinto. Caras exageradas: `scream` y `laugh` en los momentos fuertes.
- **La regla a lo grande:** usa `"set_args": {"floor": "lava"}` o `"wear": {"lift": 2.5}` (volar) si la historia lo pide.
- Un plano por frase o por idea (45 a 60 planos para minuto y medio). Nunca más de dos planos seguidos con el mismo encuadre y la misma persona.
  Mezcla `two`, `close`, `full`, `insert` (objetos) y algún `wide`. Lo importante (reloj, foto, llave) lleva su `insert`.
- Los personajes hacen algo: andan, corren, entran, señalan, se giran para mirarse. Nadie se queda de pie sin hacer nada.
  La cara cambia con lo que pasa. Quien habla en la historia usa `say`.
- El reparto usa como `look` el mismo nombre del personaje: "milo": {"look": "milo"}, "zoe": {"look": "zoe"}, etc. No les cambies la ropa ni vistas a nadie como a Milo (su traje es solo suyo),
  salvo que la historia lo pida.
- Comprueba que lo que se descubre al final NO se ve antes sin querer (y que la pista sí se ve).
- Siempre de día: `mood` solo "day" o "golden". Nunca "night".
- Cada plano tiene `"fg": false`. En planos de dos: `"frame": "two"`, `"angle": 0`, `"height": "eye"`, y los dos cerca
  (por ejemplo [-0.65, 0.4] y [0.75, 0.2]), nunca uno delante de otro.
- `cast` sigue valiendo hasta que cambia: en cada plano que cambie quién sale, decláralo.
- Los textos (carteles, pizarra) van en inglés y son cortos (máx. 12 letras). `end_pad`: 0.8.

Palabras (índice:palabra@segundo); `w` es el índice donde cae cada corte:
{{PALABRAS}}

Comprueba con estos dos comandos y corrige hasta ver `CHECK PASSED` (los WARN no importan):
`{{PYTHON}} {{MOTOR}} plan .`
`{{PYTHON}} {{MOTOR}} check .`
Después haz `{{PYTHON}} {{MOTOR}} stills . --draft`, mira `stills/sheet.jpg` y, frase por frase, arregla lo que no se vea o no
se entienda: caras tapadas, personajes u objetos que faltan o salen cortados, objetos flotando o metidos en una pared, dos
planos casi iguales. Repite las imágenes después de arreglarlo, como mucho dos veces.
