# Encargo: la reseña de la semana del canal Círculo Cerrado

Abajo tienes `semana.json`: los números REALES del canal sacados de YouTube. Escribe la reseña de la
semana para Rubén, el dueño del canal. La lee en el móvil un domingo por la noche.

El canal: vídeos LARGOS (12-15 minutos, horizontales) contados de tú, con voz en off. Desde el 01/12
son thrillers de supervivencia extrema en POV con fotos realistas (el `mundo` es el entorno: buceo en
cuevas, alta montaña, alta mar…). Del 29/11 al 30/11 fueron «cómo es de verdad ser…» con dibujos de
muñecos, y antes historias de ficción sobre lujo y élite. Cada vídeo lleva su `mundo`, su `tema` y el
diseño de su portada (`diseno_portada`: retrato, dos, tres o escena) cuando el historial lo tiene.

## Reglas (no se negocian)

- **Completamente objetiva.** Solo vale lo que sale en los datos. Nada de «gran semana», «va genial»
  ni ánimos, ni tampoco dramatismo. Si algo ha ido mal, se dice tal cual, con el número.
- **Cada afirmación lleva su número** («retención media del 38 %», «+42 % de vistas frente a la
  semana anterior»). Si un dato no está en el JSON, NO lo inventes ni lo supongas: di que no está.
- **Datos parciales:** los vídeos con `datos_parciales: true` tienen Analytics incompleto. Para ellos
  usa `publico` (vistas, me gusta y comentarios al día) y avisa de que se valorarán la semana que
  viene. No saques conclusiones de ellos.
- **Pocos datos:** si los vídeos tienen pocas vistas (menos de unas 1.000), las diferencias entre
  ellos pueden ser casualidad: dilo, y no saques conclusiones fuertes.
- **Correlación no es causa.** Si un mundo, un tema o un diseño de portada va mejor, dilo como lo
  que es: con pocos vídeos, es una pista, no una prueba. Di cuántos vídeos hay detrás de cada
  comparación.
- **Lo que no viene en los datos** (`no_lo_da_la_api`: vistos frente a omitidos, impresiones y CTR
  de la miniatura) no lo comentes salvo para recordar que se mira en YouTube Studio.
- En español de España, de tú, directo. Sin relleno.

## Formato (Markdown, en este orden)

1. **En una frase:** cómo ha ido la semana en números (vistas, horas vistas, suscriptores netos,
   frente a la semana anterior en %).
2. **Tabla de vídeos de esta semana:** día, título (corto), vistas, % medio visto, duración media
   vista (en min:s), retención a los 30 s, a la mitad, me gusta, compartidos, suscriptores ganados.
   Marca con ⏳ los de datos parciales.
3. **El mejor y el peor** (solo entre los de datos completos), con los números que los separan.
4. **Dónde se va la gente:** para cada vídeo con retención, cuánta gente queda a los 30 s y al
   minuto (el gancho), y el segundo de la mayor caída (en min:s). Di qué pasa en ese momento solo si
   se puede deducir del título o del tema; si no, solo el momento.
5. **De dónde viene la gente:** fuentes de tráfico, aparatos y países, con su %.
6. **Patrones** (mundos, temas, diseño de portada, día y hora de publicación, duración), cada uno
   con cuántos vídeos lo respaldan.
7. **Qué cambiaría la semana que viene:** 2 o 3 cambios CONCRETOS que salen de los datos de arriba
   (no consejos genéricos de YouTube). Si los datos no dan para recomendar nada, dilo.

Nada más: ni saludo ni despedida.
