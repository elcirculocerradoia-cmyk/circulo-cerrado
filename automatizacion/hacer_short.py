"""
Hace UN short «In this town» de principio a fin (sin subirlo; subir.mjs lo sube aparte).

    python3 automatizacion/hacer_short.py [--carpeta salida/prueba] [--idea "..."] [--desde guion|voz|plano|render|mezcla]

Pasos: guion (claude -p) → comprobar → voz (Gemini + whisper) → director → render 3D (HyperFrames)
       → sonido → montaje final → resumen.json y portada.jpg.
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
MODELO = os.environ.get("CLAUDE_MODEL", "claude-sonnet-5-5")
NPX = "npx.cmd" if os.name == "nt" else "npx"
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


def guion(carpeta: Path, idea: str):
    brief = (AQUI / "canales" / "in-this-town.md").read_text(encoding="utf-8")
    hist = HISTORIAL.read_text(encoding="utf-8").splitlines()[-60:] if HISTORIAL.exists() else []
    plantilla = (AQUI / "prompt.md").read_text(encoding="utf-8")
    texto = plantilla.replace("{{FECHA}}", str(date.today())).replace("{{COMPROBAR}}", str(AQUI / "comprobar_guion.py"))
    texto += "\n---\n\n## El brief del canal\n\n" + brief
    texto += "\n---\n\n## Reglas que ya has contado (no las repitas)\n\n" + ("\n".join(hist) if hist else "Todavía ninguna: este es el primero.")
    if idea:
        texto += f"\n---\n\n## La idea de hoy (manda)\n\n{idea}\n"
    else:
        temas = ["comida", "colegio", "tiempo", "ruido", "animales", "deporte", "dinero", "transporte", "fiestas", "tecnología", "música", "dormir"]
        texto += f"\n---\n\n## Pista de hoy\n\nLa regla tiene que ir de: {random.choice(temas)}.\n"
    (carpeta / "encargo.md").write_text(texto, encoding="utf-8")
    aviso(f"Claude escribe el guion (modelo {MODELO})")
    with open(carpeta / "claude.log", "w", encoding="utf-8") as log:
        p = subprocess.run([CLAUDE, "-p", texto, "--model", MODELO, "--max-turns", "30", "--permission-mode", "acceptEdits",
                            "--allowedTools", "Read", "Write", "Edit", "Bash(python3:*)", "Bash(python:*)", "--verbose"],
                           cwd=carpeta, stdout=log, stderr=subprocess.STDOUT, encoding="utf-8")
    if p.returncode:
        morir(f"Claude terminó mal (código {p.returncode}). Mira {carpeta / 'claude.log'}")
    py = sys.executable
    correr([py, str(AQUI / "comprobar_guion.py"), str(carpeta)])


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
        aviso("Planos: guion a storyboard 3D")
        correr([py, str(AQUI / "convertir.py"), str(carpeta)])
        for f in ("words.json", "plan.json"):
            (carpeta / f).unlink(missing_ok=True)
        if motor("words", "--from", "timings.json", "--force") or motor("plan"):
            morir("el motor no acepta el storyboard (mira arriba)")
        pl = json.loads((carpeta / "plan.json").read_text(encoding="utf-8"))
        cortes = [{"t": round(b["t"], 2), "tipo": "whoosh"} for sh in pl["shots"] for b in sh["beats"][1:]]
        cortes += [{"t": round(sh["t0"], 2), "tipo": "whoosh"} for sh in pl["shots"][1:]]
        cortes.sort(key=lambda c: c["t"])
        (carpeta / "cortes.json").write_text(json.dumps(cortes), encoding="utf-8")
    dur = json.loads((carpeta / "tiempos.json").read_text(encoding="utf-8"))["duracion"]
    mudo = carpeta / "mudo.mp4"
    if desde <= 3:
        aviso(f"Render 3D vertical ({dur:.0f} s)")
        for _ in range(40):                       # el render se reanuda por trozos hasta terminar
            p = subprocess.run([py, str(MOTOR), "render", ".", "--budget", "400"], cwd=carpeta, capture_output=True, text=True)
            print(p.stdout[-300:], flush=True)
            if "DONE" in p.stdout:
                break
        else:
            morir("el render no terminó")
        if motor("final"):
            morir("falló el montaje del motor")
        v = carpeta / "final.mp4"
        if not v.exists():
            morir("no salió final.mp4")
        shutil.copyfile(v, mudo)
    if desde <= 4:
        aviso("Sonido y montaje final")
        correr([py, str(AQUI / "sonido.py")], cwd=carpeta)
        correr(["ffmpeg", "-v", "error", "-y", "-i", str(mudo), "-i", str(carpeta / "assets" / "mezcla.wav"),
                "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                str(carpeta / "video.mp4")])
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
