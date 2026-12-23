"""
Prepara la carpeta para el motor y le pide a Claude el storyboard.   python planos.py CARPETA
Necesita guion.json, palabras.json y assets/voz.wav (los deja voz.py).
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
MOTOR = AQUI.parent / "motor3d" / "blocky.py"
MODELO = os.environ.get("CLAUDE_MODEL", "claude-opus-5-6")
CLAUDE = shutil.which("claude") or "claude"


def motor(carpeta, orden, *extra):
    return subprocess.run([sys.executable, str(MOTOR), orden, ".", *extra], cwd=carpeta, capture_output=True,
                          text=True, encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"})


def main():
    carpeta = Path(sys.argv[1]).resolve()
    palabras = json.loads((carpeta / "palabras.json").read_text(encoding="utf-8"))
    (carpeta / "timings.json").write_text(json.dumps([{"w": p["w"], "s": p["t0"], "e": p["t1"]} for p in palabras]), encoding="utf-8")
    shutil.copyfile(carpeta / "assets" / "voz.wav", carpeta / "voice.wav")
    for f in ("words.json", "plan.json", "storyboard.json"):
        (carpeta / f).unlink(missing_ok=True)
    p = motor(carpeta, "words", "--from", "timings.json", "--force")
    if p.returncode:
        sys.exit("el motor no acepta los tiempos:\n" + p.stdout[-800:] + p.stderr[-800:])

    base = (AQUI / "prompt-planos.md").read_text(encoding="utf-8")
    beats = json.loads((carpeta / "guion.json").read_text(encoding="utf-8"))["beats"]
    imagenes = "\n".join(f"- «{b['texto']}» → {b.get('imagen') or '(decide tú)'}" for b in beats)
    lista = " ".join(f"{i}:{w['w']}@{w['t0']:.1f}" for i, w in enumerate(palabras))
    for clave, valor in (("REFERENCIA", AQUI.parent / "motor3d" / "references" / "storyboard.md"),
                         ("EJEMPLO", AQUI / "ejemplo-storyboard.json"), ("EJEMPLO_TEXTO", AQUI / "ejemplo-script.txt"),
                         ("PYTHON", "python"), ("MOTOR", MOTOR), ("PALABRAS", lista), ("IMAGENES", imagenes)):
        base = base.replace("{{%s}}" % clave, str(valor).replace("\\", "/") if clave != "IMAGENES" else valor)

    fallo = ""
    for intento in (1, 2, 3):
        with open(carpeta / f"claude-planos-{intento}.log", "w", encoding="utf-8") as log:
            subprocess.run([CLAUDE, "-p", base + fallo, "--model", MODELO, "--max-turns", "110", "--permission-mode",
                            "acceptEdits", "--add-dir", str(AQUI.parent), "--allowedTools", "Read", "Write", "Edit",
                            "Bash(python:*)", "--verbose"], cwd=carpeta, stdout=log, stderr=subprocess.STDOUT)
        plan = motor(carpeta, "plan")
        check = motor(carpeta, "check") if not plan.returncode else plan
        if not plan.returncode and "CHECK PASSED" in check.stdout:
            print(plan.stdout[-300:].strip())
            return
        fallo = "\n\nEl intento anterior de storyboard.json falló así; arréglalo:\n" + (check.stdout + check.stderr)[-2000:]
        print(f"  storyboard: intento {intento} no pasa las revisiones", flush=True)
    # si el motor lo acepta, se sigue aunque quede algún aviso de encuadre
    if motor(carpeta, "plan").returncode:
        sys.exit("el motor no acepta el storyboard:" + fallo[-1500:])


if __name__ == "__main__":
    main()
