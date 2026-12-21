Eres el director de un short 3D de bloques. Escribe `storyboard.json` en la carpeta actual para la historia de `script.txt`.
No pidas confirmación de nada.

Lee antes: `{{REFERENCIA}}` (formato y biblioteca). Tienes un ejemplo ya aprobado por el dueño del canal en
`{{EJEMPLO}}` (historia en `{{EJEMPLO_TEXTO}}`): imita su ritmo y su forma de mostrar la regla.

Reglas del canal (mandan sobre la referencia):
- El reparto usa como `look` el mismo nombre del personaje: "milo": {"look": "milo"}, "zoe": {"look": "zoe"}, etc.
- Siempre de día: `mood` solo "day" o "golden". Nunca "night".
- Cada plano tiene `"fg": false`. En planos de dos: `"frame": "two"`, `"angle": 0`, `"height": "eye"`, y los dos cerca
  (por ejemplo "at": [-0.65, 0.4] y [0.75, 0.2]).
- `cast` sigue valiendo hasta que cambia: en cada plano que necesite a alguien, decláralo.
- El efecto de la regla tiene que verse (con `wear`, `teleport`, `hold`, carteles…).
- Los carteles van en inglés. `end_pad`: 0.8.

Palabras (índice:palabra@segundo); `w` es el índice donde cae cada corte:
{{PALABRAS}}

Comprueba con estos dos comandos y corrige hasta ver `CHECK PASSED` (los WARN no importan):
`{{PYTHON}} {{MOTOR}} plan .`
`{{PYTHON}} {{MOTOR}} check .`
Si ya puedes ver imágenes, haz `{{PYTHON}} {{MOTOR}} stills . --draft`, mira `stills/sheet.jpg` y arregla caras
tapadas, personajes que faltan o planos que no se entienden sin sonido.
