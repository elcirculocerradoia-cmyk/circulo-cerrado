# Shorts «In this town» — estado (21/12/2026)

Proyecto aparte de Círculo Cerrado. Shorts en INGLÉS, personajes de bloques (cabeza cubo) en 3D con código (three.js + HyperFrames). Sin IA de imagen, sin Kaggle.

## Cómo se hace un short
`python automatizacion/hacer_short.py --carpeta salida/hoy [--idea "..."] [--desde guion|voz|plano|render|mezcla]`
1. `guion` — `claude -p` (Sonnet) escribe `guion.json` siguiendo `automatizacion/canales/in-this-town.md`; `comprobar_guion.py` lo valida.
2. `voz` — Gemini TTS (voz Puck, rápida) + whisper → `palabras.json` / `tiempos.json`.
3. `plano` — `director.py` reparte un plano nuevo cada 1,5-3 s → `render/plan.js`.
4. `render` — HyperFrames renderiza `render/index.html` (motor propio en `render/motor/bloques.js`): 1080x1920, 30 fps, subtítulos palabra a palabra.
5. `mezcla` — `sonido.py` sintetiza música suave + whoosh en cada corte, ducking y -14 LUFS; se une en `video.mp4`.
Subida: `node automatizacion/subir.mjs --dir salida/hoy` (privado + programado). Workflow: `.github/workflows/short.yml` (solo manual, sin `schedule`).

## Hecho / probado
- Prueba local `salida/prueba/video.mp4`: 75 s, 33 planos, voz en inglés, subtítulos, 6 personajes. Render ≈ 70 s en el PC.
- Guion de la prueba escrito a mano: el `claude` local no tiene sesión iniciada (en GitHub usa CLAUDE_CODE_OAUTH_TOKEN).

## Pendiente
- Rubén: cuántos shorts al día y si renombra el canal. Para activar: descomentar `schedule:` en short.yml y ajustar `horario.json`.
- Probar el workflow en GitHub (hace falta `git push` al repo público, con su sí) y ver que Chrome renderiza WebGL sin GPU en Actions.
- Mejoras visuales: planos «hombro» (el pelo tapa), más decorados, más poses.
