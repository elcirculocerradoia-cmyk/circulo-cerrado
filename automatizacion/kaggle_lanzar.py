"""
Manda a Kaggle una lista de imágenes para que las pinte con su GPU, espera y se las trae.

    python kaggle_lanzar.py --prueba                 # las 20 imágenes de prueba + portadas
    python kaggle_lanzar.py --prueba --portadas      # solo los 4 diseños de portada
    python kaggle_lanzar.py --trabajos t.json --salida carpeta/

Necesita (secretos de GitHub): KAGGLE_USERNAME, KAGGLE_KEY y HF_TOKEN.
  - El cuaderno de Kaggle es PRIVADO (is_private) y se llama <usuario>/circulo-pintor.
  - HF_TOKEN va dentro del cuaderno privado (Kaggle no deja poner sus secretos por la API);
    basta un token de Hugging Face de solo lectura.
"""

import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
NOMBRE = "circulo-pintor"


def morir(m):
    print(f"\nERROR: {m}", file=sys.stderr)
    sys.exit(1)


def kaggle(*args, capturar=True):
    p = subprocess.run(["kaggle", *args], capture_output=capturar, text=True)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def lanzar(trabajos, salida: Path, semilla=1234, espera_max=110 * 60):
    """trabajos: [(nombre.jpg, prompt, ancho, alto), ...]. Deja las imágenes en salida/."""
    usuario = os.environ.get("KAGGLE_USERNAME")
    for v in ("KAGGLE_USERNAME", "KAGGLE_KEY", "HF_TOKEN"):
        if not os.environ.get(v):
            morir(f"Falta {v}.")
    dir_k = Path(tempfile.mkdtemp())
    cabecera = (f"TRABAJOS = {json.dumps(trabajos, ensure_ascii=False)}\n"
                f"SEMILLA = {int(semilla)}\n"
                f"HF_TOKEN = {json.dumps(os.environ['HF_TOKEN'])}\n")
    cuerpo = (AQUI / "kaggle_pintor.py").read_text(encoding="utf-8")
    (dir_k / "pintor.py").write_text(cabecera + cuerpo, encoding="utf-8")
    (dir_k / "kernel-metadata.json").write_text(json.dumps({
        "id": f"{usuario}/{NOMBRE}", "title": NOMBRE, "code_file": "pintor.py",
        "language": "python", "kernel_type": "script", "is_private": "true",
        "enable_gpu": "true", "enable_internet": "true", "machine_shape": "NvidiaTeslaT4",
        "dataset_sources": [], "competition_sources": [], "kernel_sources": [],
    }, indent=1), encoding="utf-8")

    print(f"==> Mandando {len(trabajos)} imágenes a Kaggle ({usuario}/{NOMBRE})", flush=True)
    c, txt = kaggle("kernels", "push", "-p", str(dir_k))
    print("   ", txt.strip().replace(os.environ["HF_TOKEN"], "[token]")[-1500:], flush=True)
    if c != 0:
        morir("Kaggle no ha aceptado el cuaderno.")

    t0 = time.time()
    estado = ""
    time.sleep(30)
    while time.time() - t0 < espera_max:
        c, txt = kaggle("kernels", "status", f"{usuario}/{NOMBRE}")
        estado = txt.strip().lower()
        if "complete" in estado or "error" in estado or "cancel" in estado:
            break
        print(f"    {int(time.time() - t0) // 60} min: {txt.strip()[-60:]}", flush=True)
        time.sleep(60)
    print(f"==> Kaggle ha terminado: {estado[-80:]} ({(time.time() - t0) / 60:.0f} min)", flush=True)

    salida.mkdir(parents=True, exist_ok=True)
    c, txt = kaggle("kernels", "output", f"{usuario}/{NOMBRE}", "-p", str(salida), "-o")
    if c != 0:
        morir(f"No he podido traer lo pintado: {txt[-400:]}")
    inf = salida / "informe.json"
    informe = json.loads(inf.read_text(encoding="utf-8")) if inf.exists() else {}
    if "complete" not in estado:
        morir(f"El cuaderno de Kaggle ha fallado. Informe: {json.dumps(informe, ensure_ascii=False)[:1500]}")
    return informe


# Una portada de ejemplo de cada diseño (28/11), como las escribiría Claude en resumen.json.
PORTADAS_PRUEBA = {     # 01/12: supervivencia extrema, personas reales y destrozadas
    "retrato": {"diseno": "retrato", "texto": "Sin Aire|Sin Salida",
                "imagen": "a terrified cave diver in his thirties, wet black hood pulled back, diving mask "
                          "pushed up on his forehead, soaked exhausted face, holding a cut white guide line"},
    "dos": {"diseno": "dos", "personajes": [
        {"etiqueta": "HORA 1", "imagen": "a mountaineer in his forties with a red down jacket and a short "
                                         "brown beard, focused face"},
        {"etiqueta": "HORA 30", "imagen": "the same mountaineer in a red down jacket, beard full of ice, "
                                          "frostbitten pale face, hollow exhausted eyes"}]},
    "tres": {"diseno": "tres", "personajes": [
        {"etiqueta": "DÍA 1", "imagen": "a sailor in his thirties in a yellow rain jacket, wet hair, worried"},
        {"etiqueta": "DÍA 4", "imagen": "the same sailor in a torn yellow rain jacket, sunburnt cracked lips, "
                                        "staring blankly"},
        {"etiqueta": "DÍA 9", "imagen": "the same sailor very thin, in a torn yellow rain jacket, skeletal "
                                        "exhausted face, salt crusted skin"}]},
    "dato": {"diseno": "dato", "texto": "02:14", "pie": "de aire",
             "imagen": "wide shot, the tiny stickman diver in the lower half of the picture floating in a huge dark flooded cave, empty dark water above, spotlight cone of his torch"},
    "escena": {"diseno": "escena", "texto": "Diez Por Ciento",
               "imagen": "Extreme close-up, a dirty hand holding a flickering headlamp in a flooded abandoned "
                         "mine tunnel, rotten wooden beams, black water up to the chest"},
}


# Escenas de prueba con el estilo del 01/12 (tarde): supervivencia con muñecos stickman en 2D.
PERSONAJES_PRUEBA = {
    "tu": "wearing a black diving mask and one grey air tank",
}
ESCENAS_PRUEBA = [     # 03/12: las mismas reglas que el guion (sin ropa, sin números, escenas sencillas)
    ("tu", "close-up, terrified, staring at a cut white guide line in his black hand, narrow underwater cave with jagged rocks and brown silt, spotlight cone of his torch"),
    ("tu", "medium shot, exhausted, sitting on a rock in a dark cave, head down, dim moody interior with soft shadows"),
    ("", "wide shot, a tiny orange life raft alone on huge dark waves at night, storm clouds, cold night light"),
    ("tu", "wide shot, tiny and focused, climbing a blue ice wall inside a glacier crevasse, cold night light"),
    ("tu", "medium shot, terrified, standing at the edge of a huge dark canyon in a sand storm, dim orange haze"),
    ("tu", "wide shot, walking alone in a flooded abandoned mine tunnel with rusted rails and wooden beams, spotlight cone"),
    ("", "wide shot, a lonely lighthouse in a violent storm at night, giant waves on black rocks, dim red light in a window"),
    ("tu", "medium shot, exhausted and scared, lighting a red flare on a tiny rocky ledge at night, dim moody light with soft shadows"),
]


# 20/12: personajes y escenas de prueba para los SHORTS «In this town» (bloques, vertical).
PERSONAJES_SHORTS = {
    "yo": "the narrator boy: short orange block hair, a green hoodie, blue shorts, red shoes",
    "amiga": "his friend, a girl: long purple block hair, a yellow jacket, white trousers",
    "alcalde": "the mayor, an old man: white block mustache, a grey suit, a tall black top hat",
}
ESCENAS_SHORTS = [
    ("yo", "close-up of the boy with a shocked face looking at the camera, night street with warm glowing windows behind him"),
    ("yo,amiga", "the boy and his friend standing in the middle of a town square at night, both looking scared at something off screen, big full moon"),
    ("", "wide view of a colorful toy town of cube houses at night under a huge full moon, glowing yellow windows"),
    ("alcalde", "the mayor holding a golden hot tub sign with a proud smile, bright sunny street behind"),
    ("yo", "the boy running down a street with an exhausted face, a small grey mouse running next to his feet, smoke puff on the ground"),
    ("amiga", "close-up of the girl laughing with tears in her eyes in a school hallway"),
    ("yo,alcalde", "the boy shaking hands with the mayor in front of a pink shopping mall, coins flying in the air"),
    ("yo", "the boy sitting alone on a basketball court at sunset, sad face, a basketball at his feet"),
]


def prueba_shorts():
    sys.path.insert(0, str(AQUI))
    from estilo_shorts import ALTO_V, ANCHO_V, prompt_short
    trabajos = [[f"{i:02d}.jpg", prompt_short(d, PERSONAJES_SHORTS, [q for q in quien.split(",") if q]), ANCHO_V, ALTO_V]
                for i, (quien, d) in enumerate(ESCENAS_SHORTS, 1)]
    salida = AQUI.parent / "pruebas" / "imagenes-kaggle"
    informe = lanzar(trabajos, salida, espera_max=280 * 60)
    print(json.dumps(informe, indent=1, ensure_ascii=False))

def prueba(solo_portadas=False):
    sys.path.insert(0, str(AQUI))
    from estilo import prompt_de, trabajos_portada
    trabajos = [] if solo_portadas else [
        [f"{i:02d}.jpg", prompt_de(d, PERSONAJES_PRUEBA, [q for q in quien.split(",") if q]), 1024, 576]
        for i, (quien, d) in enumerate(ESCENAS_PRUEBA, 1)]
    for nombre, port in PORTADAS_PRUEBA.items():
        trabajos += [[f"{nombre}__{t[0]}", *t[1:]] for t in trabajos_portada(port)]
    salida = AQUI.parent / "pruebas" / "imagenes-kaggle"
    informe = lanzar(trabajos, salida, espera_max=280 * 60)
    print(json.dumps(informe, indent=1, ensure_ascii=False))
    media = informe.get("s_por_imagen_efectivo")
    if media:
        print(f"==> {media:.1f} s por imagen (con {informe.get('gpus')} GPU) → 150 imágenes ≈ "
              f"{150 * media / 60:.0f} min pintando.")
    montar_portadas(salida)


def montar_portadas(salida):
    """Monta cada portada de ejemplo con portada.py: salida/portadas/<diseño>.jpg."""
    hechas = salida / "portadas"
    hechas.mkdir(parents=True, exist_ok=True)
    for nombre, port in PORTADAS_PRUEBA.items():
        tmp = salida / "portada" / nombre
        (tmp / "imagenes").mkdir(parents=True, exist_ok=True)
        for f in (salida / "imagenes").glob(f"{nombre}__*.jpg"):
            (tmp / "imagenes" / f.name.split("__", 1)[1]).write_bytes(f.read_bytes())
        (tmp / "resumen.json").write_text(json.dumps({"portada": port}, ensure_ascii=False), encoding="utf-8")
        subprocess.run([sys.executable, str(AQUI / "portada.py")], cwd=tmp, check=False)
        if (tmp / "portada.jpg").exists():
            (hechas / f"{nombre}.jpg").write_bytes((tmp / "portada.jpg").read_bytes())


if __name__ == "__main__":
    if "--shorts" in sys.argv:
        prueba_shorts()
    elif "--prueba" in sys.argv:
        prueba(solo_portadas="--portadas" in sys.argv)
    else:
        print(__doc__)
