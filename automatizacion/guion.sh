#!/usr/bin/env bash
# Paso 1 del vídeo de Círculo Cerrado: Claude escribe escenas.json y resumen.json.
#
#   cd CARPETA_DEL_VIDEO && bash .../automatizacion/guion.sh
#
# Claude SOLO escribe (no monta nada): así el vídeo de 12 min gasta del plan Pro más o
# menos lo mismo que un short. Necesita CLAUDE_CODE_OAUTH_TOKEN (claude setup-token).
# Opcional: IDEA="..." para mandar la historia del día; HISTORIAL=ruta al historial.
set -euo pipefail
export LC_ALL=C.UTF-8

AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BRIEF="$AQUI/canales/circulo-cerrado.md"
HISTORIAL="${HISTORIAL:-$AQUI/canales/circulo-cerrado-historial.md}"
FECHA="$(TZ=Europe/Madrid date +%Y-%m-%d)"
MODELO="${CLAUDE_MODEL:-claude-sonnet-5-5}"   # Sonnet: con Opus se acaba el límite del Pro
IDEA="${IDEA:-}"

aviso() { printf '\n==> %s\n' "$1"; }
morir() { printf '\nERROR: %s\n' "$1" >&2; exit 1; }

command -v claude >/dev/null || morir "No encuentro el comando 'claude'."
command -v python3 >/dev/null || morir "No encuentro python3."
[ -f "$BRIEF" ] || morir "No existe el brief: $BRIEF"
if [ -n "${MODAL_TASK_ID:-}" ] && [ -z "${CLAUDE_CODE_OAUTH_TOKEN:-}${ANTHROPIC_API_KEY:-}" ]; then
  morir "Falta CLAUDE_CODE_OAUTH_TOKEN en el secreto de Modal (sale de: claude setup-token)."
fi

# --- El encargo: prompt.md + brief + historial (+ idea) ----------------------
{
  sed -e "s|{{FECHA}}|$FECHA|g" -e "s|{{COMPROBAR}}|$AQUI/comprobar_guion.py|g" "$AQUI/prompt.md"
  printf '\n---\n\n## El brief del canal\n\n'
  cat "$BRIEF"
  printf '\n---\n\n## Lo que ya has contado en este canal (no lo repitas)\n\n'
  # Solo los últimos 90 días (28/11): el historial crece cada día y se lee entero en cada vídeo.
  if [ -s "$HISTORIAL" ]; then tail -n 90 "$HISTORIAL"; else echo "Todavía nada: este es el primero."; fi
  if [ -n "$IDEA" ]; then
    printf '\n---\n\n## La idea de hoy (manda sobre la elección de historia)\n\n%s\n' "$IDEA"
  else
    # 01/12: banco de semillas. Al azar, 1 entorno + 1 fallo crítico, sin repetir el entorno de ayer.
    printf '\n---\n\n## La semilla de hoy (obligatoria)\n\n'
    python3 - "$AQUI/canales/circulo-cerrado-semillas.json" "$HISTORIAL" <<'PY'
import json, random, sys
from pathlib import Path
banco = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))["entornos"]
h = Path(sys.argv[2])
lineas = [l for l in (h.read_text(encoding="utf-8").splitlines() if h.exists() else []) if l.startswith("- ")]
ayer = (lineas[-1].split(" · ")[1].strip() if lineas and len(lineas[-1].split(" · ")) > 1 else "")
opciones = [e for e in banco if e != ayer] or list(banco)
entorno = random.choice(opciones)
fallo = random.choice(banco[entorno])
print(f"- **Entorno:** {entorno}\n- **Fallo crítico:** {fallo}\n")
print(f"Pon `\"mundo\": \"{entorno}\"` en resumen.json, tal cual. El lugar concreto, el país, la época y "
      "el resto de lo que sale mal los eliges tú; que no se parezca a ningún vídeo del historial.")
PY
  fi
} > encargo.md

# --- Claude escribe ----------------------------------------------------------
# Sin nadie delante, cualquier herramienta que pida permiso se queda bloqueada
# (fallo 1 de Curiosidades). Le dejamos solo escribir en esta carpeta y lanzar
# el comprobador.
aviso "Claude escribe el guion (modelo $MODELO)"
set +e
claude -p "$(cat encargo.md)" \
  --model "$MODELO" \
  --max-turns "${MAX_TURNS:-40}" \
  --permission-mode acceptEdits \
  --allowedTools "Read" "Write" "Edit" "Bash(python3:*)" \
  --verbose > claude.log 2>&1
SALIO=$?
# Lo que escribe Claude va SOLO a claude.log: el repo es público y el registro de
# GitHub Actions lo puede leer cualquiera. claude.log viaja en el paquete cifrado.
set -e
[ "$SALIO" -eq 0 ] || morir "Claude ha terminado mal (código $SALIO). Mira claude.log."

# --- ¿Vale lo que ha escrito? -------------------------------------------------
python3 "$AQUI/comprobar_guion.py" . || morir "El guion no pasa la comprobación. Mira claude.log."
aviso "Guion listo."
