"""
Hace UN short «In this town» de principio a fin (sin subirlo; subir.mjs lo sube aparte).

    python3 automatizacion/hacer_short.py [--carpeta salida/prueba] [--idea "..."] [--desde guion|voz|plano|render|mezcla]

Pasos: historia (claude -p, con una segunda lectura que busca fallos de lógica) → voz (Gemini + whisper) → storyboard (claude -p) → render 3D (motor3d)
       → montaje final → resumen.json y portada.jpg.
Deja CARPETA/video.mp4 (1080x1920, con sonido), resumen.json y portada.jpg.
"""
import argparse
import json
import os
import random
import shutil
import subprocess
import sys
import time
from datetime import date
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
MOTOR = RAIZ / "motor3d" / "blocky.py"
PASOS = ["guion", "voz", "plano", "render", "mezcla"]
HISTORIAL = AQUI / "canales" / "in-this-town-historial.md"
MODELO = os.environ.get("CLAUDE_MODEL", "claude-opus-5-6")
CLAUDE = shutil.which("claude") or "claude"


def morir(m):
    print(f"\nERROR: {m}", file=sys.stderr)
    sys.exit(1)


def aviso(m):
    print(f"\n==> {m}", flush=True)


def correr(cmd, **kw):
    p = subprocess.run(cmd, **kw)
    if p.returncode:
        morir(f"falló: {' '.join(map(str, cmd))[:200]} (código {p.returncode})")


def pedir(carpeta: Path, texto: str, registro: str):
    with open(carpeta / registro, "w", encoding="utf-8") as log:
        return subprocess.run([CLAUDE, "-p", texto, "--model", os.environ.get("MODELO_HISTORIA", "claude-opus-5-6"), "--max-turns", "30", "--permission-mode", "acceptEdits",
                               "--allowedTools", "Read", "Write", "Edit", "Bash(python3:*)", "Bash(python:*)", "--verbose"],
                              cwd=carpeta, stdout=log, stderr=subprocess.STDOUT, encoding="utf-8").returncode


def criticar(carpeta: Path, brief: str):
    """Segunda lectura: otro Claude busca fallos de lógica y los arregla. Si algo sale mal, se queda el guion de antes."""
    aviso("Segunda lectura: ¿la historia tiene lógica?")
    copia = {n: (carpeta / n).read_bytes() for n in ("guion.json", "script.txt")}
    texto = (AQUI / "prompt-critica.md").read_text(encoding="utf-8")
    texto = texto.replace("{{COMPROBAR}}", (AQUI / "comprobar_guion.py").as_posix()).replace("{{PYTHON}}", "python")
    codigo = pedir(carpeta, texto + "\n---\n\n## El brief del canal\n\n" + brief, "claude-critica.log")
    if codigo or subprocess.run([sys.executable, str(AQUI / "comprobar_guion.py"), str(carpeta)]).returncode:
        print("  la segunda lectura no terminó bien: se usa el guion de antes", flush=True)
        for n, b in copia.items():
            (carpeta / n).write_bytes(b)


def guion(carpeta: Path, idea: str):
    brief = (AQUI / "canales" / "in-this-town.md").read_text(encoding="utf-8")
    hist = HISTORIAL.read_text(encoding="utf-8").splitlines()[-60:] if HISTORIAL.exists() else []
    plantilla = (AQUI / "prompt.md").read_text(encoding="utf-8")
    texto = plantilla.replace("{{FECHA}}", str(date.today())).replace("{{COMPROBAR}}", (AQUI / "comprobar_guion.py").as_posix()).replace("{{PYTHON}}", "python")
    texto += "\n---\n\n## El brief del canal\n\n" + brief
    texto += "\n---\n\n## Reglas que ya has contado (no las repitas)\n\n" + ("\n".join(hist) if hist else "Todavía ninguna: este es el primero.")
    texto += "\n---\n\n## Ejemplo de historia con buena lógica (copia cómo encaja, nunca la idea)\n\n" + (AQUI / "ejemplo-script.txt").read_text(encoding="utf-8")
    if idea:
        texto += f"\n---\n\n## La idea de hoy (manda)\n\n{idea}\n"
    else:
        temas = ["comida", "colegio", "tiempo", "ruido", "animales", "deporte", "dinero", "transporte", "fiestas", "tecnología", "música", "dormir"]
        texto += f"\n---\n\n## Pista de hoy\n\nLa regla tiene que ir de: {random.choice(temas)}.\n"
    (carpeta / "encargo.md").write_text(texto, encoding="utf-8")
    aviso(f"Claude escribe el guion (modelo {MODELO})")
    codigo = pedir(carpeta, texto, "claude.log")
    if codigo:
        morir(f"Claude terminó mal (código {codigo}). Mira {carpeta / 'claude.log'}")
    py = sys.executable
    correr([py, str(AQUI / "comprobar_guion.py"), str(carpeta)])
    criticar(carpeta, brief)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--carpeta", default=str(RAIZ / "salida" / date.today().isoformat()))
    ap.add_argument("--idea", default="")
    ap.add_argument("--desde", default="guion", choices=PASOS)
    a = ap.parse_args()
    carpeta = Path(a.carpeta).resolve()
    carpeta.mkdir(parents=True, exist_ok=True)
    desde = PASOS.index(a.desde)
    py = sys.executable
    t0 = time.time()

    if desde <= 0:
        guion(carpeta, a.idea)
    if desde <= 1:
        aviso("Voz y tiempos")
        correr([py, str(AQUI / "voz.py")], cwd=carpeta)
    def motor(*args):
        return subprocess.run([py, str(MOTOR), args[0], ".", *args[1:]], cwd=carpeta).returncode

    if desde <= 2:
        aviso("Planos: Claude dirige el storyboard 3D")
        correr([py, str(AQUI / "planos.py"), str(carpeta)])
    dur = json.loads((carpeta / "tiempos.json").read_text(encoding="utf-8"))["duracion"]
    mudo = carpeta / "mudo.mp4"
    if desde <= 3:
        aviso(f"Render 3D vertical ({dur:.0f} s)")
        for _ in range(45):                       # el render se reanuda por trozos hasta terminar
            p = subprocess.run([py, str(MOTOR), "render", ".", "--budget", "400", "--workers", str(min(4, os.cpu_count() or 2))], cwd=carpeta, capture_output=True, text=True)
            print(p.stdout[-300:], flush=True)
            if "DONE" in p.stdout:
                break
        else:
            morir("el render no terminó")
        fondo = AQUI / "musica-fondo.mp3"          # la canción elegida por Rubén; si falta, música hecha con código
        (carpeta / "music.wav").unlink(missing_ok=True)
        if fondo.exists():
            shutil.copyfile(fondo, carpeta / "music.mp3")
        else:
            correr([py, str(AQUI / "musica.py"), str(carpeta)])
        if motor("final"):
            morir("falló el montaje del motor")
        v = carpeta / "final.mp4"
        if not v.exists():
            morir("no salió final.mp4")
        shutil.copyfile(v, mudo)
    if desde <= 4:
        aviso("Montaje final")
        correr(["ffmpeg", "-v", "error", "-y", "-i", str(mudo), "-c", "copy", "-movflags", "+faststart", str(carpeta / "video.mp4")])
        g = json.loads((carpeta / "guion.json").read_text(encoding="utf-8"))
        (carpeta / "resumen.json").write_text(json.dumps(
            {"titulo": g["titulo"], "descripcion": g["descripcion"], "hashtags": g["hashtags"], "regla": g.get("regla", "")},
            ensure_ascii=False, indent=1), encoding="utf-8")
        # portada: un fotograma con el gancho
        correr(["ffmpeg", "-v", "error", "-y", "-ss", "0.9", "-i", str(carpeta / "video.mp4"), "-frames:v", "1", "-q:v", "3", str(carpeta / "portada.jpg")])
        if os.environ.get("GUARDAR_HISTORIAL"):
            with open(HISTORIAL, "a", encoding="utf-8") as h:
                h.write(f"- {date.today()} · {g.get('regla', g['titulo'])}\n")
    aviso(f"Listo en {time.time() - t0:.0f} s: {carpeta / 'video.mp4'}")


if __name__ == "__main__":
    main()
